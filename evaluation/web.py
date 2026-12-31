"""Run matched live opens against a host-provided, unedited web ranking. No gold input."""

import argparse
import hashlib
import json
import re
import time
from datetime import UTC, datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import HTTPRedirectHandler, Request, build_opener

from evaluation.live import HERE, MODEL, OPTIONS, ROOT, SEED, Reader, api

# isort: split
# evaluation.live adds the standalone skill to the import path.
from deepsearch.abstracts import pair_result, passages
from deepsearch.contracts import Diagnostic, render, require
from deepsearch.hosted import Hosted
from deepsearch.ledger import digest
from deepsearch.locations import COUNTRY, REVIEW, country, locations, terms
from deepsearch.reader import read, result
from deepsearch.runner import choose, prepare

from evaluation.compare import assign

SCOPE = "web:pubmed"
LIMITS = {"queries": 1, "opens": 2}
DOMAIN = "pubmed.ncbi.nlm.nih.gov"
DIMENSION = "study country"
QUESTIONS = [
    question
    for filename in (
        "web_questions.json",
        "web_extension.json",
        "web_validation.json",
        "web_transfer.json",
        "web_generalization.json",
        "web_release.json",
        "web_binding.json",
        "web_passages.json",
        "web_roles.json",
        "web_linked.json",
        "web_observation.json",
    )
    for question in json.loads((HERE / filename).read_text(encoding="utf8"))
]


class PreviousReader(Reader):
    """The pre-change 1.0.2 title ordering, isolated from the shipped skill."""

    preserve_search_order = False

    def ranking(self, first):
        known = {country(name) for name in locations(first)}
        topic = terms(self.question)

        def rank(title):
            named = {country(m[0]) for m in COUNTRY.finditer(title)}
            overlap = len(terms(title) & topic)
            return (
                bool(REVIEW.search(title)),
                not overlap,
                bool(named and named <= known),
                not named,
                -overlap,
            )

        return rank


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class AbstractText(HTMLParser):
    """Strip markup without consuming comparisons such as '<5' through the next '>'."""

    def __init__(self):
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data):
        self.parts.append(data)

    def handle_starttag(self, tag, attrs):
        self.parts.append(" ")

    def handle_endtag(self, tag):
        self.parts.append(" ")


def abstract_text(markup: str) -> str:
    if "<" not in markup and "&" not in markup:
        return " ".join(markup.split())
    parser = AbstractText()
    parser.feed(markup)
    parser.close()
    return " ".join("".join(parser.parts).split())


def fetch(pmid):
    """An exact metadata lookup for a single selected document, never a second discovery query."""
    require(re.fullmatch(r"[1-9][0-9]{0,8}", pmid), "invalid PMID")
    url = (
        "https://www.ebi.ac.uk/europepmc/webservices/rest/search?"
        f"query=EXT_ID:{pmid}%20AND%20SRC:MED&resultType=core&format=json"
    )
    req = Request(url, headers={"User-Agent": "DeepSearchResearch/1.0"})
    with build_opener(NoRedirect).open(req, timeout=18) as response:
        data = json.load(response)
    records = data["resultList"]["result"]
    require(len(records) == 1, "ambiguous record")
    doc = records[0]
    require(doc["id"] == pmid and doc["source"] == "MED", "wrong PMID")
    return abstract_text(doc.get("abstractText", ""))


def lookup(pmid, cache, replay):
    require(re.fullmatch(r"[1-9][0-9]{0,8}", pmid), "invalid PMID")
    target = cache / (pmid + ".json")
    if replay and target.exists():
        doc = json.loads(target.read_text(encoding="utf8"))
        require(doc["sha256"] == digest(doc["text"]), "modified capture")
        return doc
    stamp = datetime.now(UTC).isoformat()
    try:
        text = fetch(pmid)
        status = "ok" if text else "metadata"
    except (OSError, ValueError, KeyError, Diagnostic) as exc:
        text, status = "", type(exc).__name__
    doc = {"text": text, "accessed_at": stamp, "sha256": digest(text), "status": status}
    if target.exists():
        previous = json.loads(target.read_text(encoding="utf8"))
        if previous["text"] and text:
            require(previous["sha256"] == doc["sha256"], "changed abstract")
    if text or not target.exists():
        target.write_text(json.dumps(doc), encoding="utf8")
    return doc


def cases(rankings, start, end):
    expected = QUESTIONS[start:end]
    require(
        [r["id"] for r in rankings] == [q["id"] for q in expected], "incomplete search"
    )
    for q, page in zip(expected, rankings, strict=True):
        query = {"q": q["topic"], "domains": [DOMAIN]}
        require(page["request"]["search_query"] == [query], "query changed")
        hits = page["records"]
        require(len({d["id"] for d in hits}) == len(hits) <= 6, "invalid ranking")
        require(
            all(re.fullmatch(r"[1-9][0-9]{0,8}", d["id"]) for d in hits), "invalid hit"
        )
        question = (
            f"Do two primary research abstracts on {q['topic']} explicitly name different "
            "study countries? Use the study locations only."
        )
        data = {"question": question, "query": q["topic"], "corpus": {"sources": hits}}
        yield {"id": q["id"], "family": q["family"], "input": data}


def check_spans(packet, records):
    for s, record in zip(packet["sources"], records, strict=True):
        require(
            s == dict(record[3]["source"], id=s["id"], accessed_at=record[4]),
            "citation changed",
        )
    for obs in packet["observations"]:
        i = int(obs["source"][1:]) - 1
        start, end = map(int, re.findall(r"\d+", obs["position"]))
        abstract = records[i][3]["facts"][0]["evidence"]
        require(abstract[start - 1 : end] == obs["evidence"], "wrong span")


def investigate_web(data, host, model, adaptive, opener, trace, *, title_first=False):
    """Use the shipped chooser and pair reader. The host supplies ranked cards and selected text only."""
    host.admit(
        SCOPE,
        "queries",
        [data["query"]],
        lambda q: q in {v["topic"] for v in QUESTIONS},
    )
    cards = {
        hit["id"]: dict(
            hit, listed=True, correction=False, version=None, primary=False, topic=None
        )
        for hit in data["corpus"]["sources"]
    }
    host.observe("queries", True)
    plan = {
        "kind": "replication",
        "methods": ["identity"],
        "topic": "report",
        "statement": data["question"],
        "dimension": DIMENSION,
        "next": "Check another primary study naming a different country.",
    }
    goals, methods, missing = prepare(host.req, [plan], cards, SCOPE)
    records = []
    while True:
        remaining = {k: n - host.used[k] for k, n in LIMITS.items()}
        claims = read(goals, records, missing)[2]
        action, reasons = choose(
            goals,
            claims,
            missing,
            records,
            cards,
            [],
            False,
            host.scope,
            remaining,
            adaptive,
            model.select,
            title_first=title_first,
        )
        if not action:
            break
        op, cid, purpose, pmid = action
        host.admit(SCOPE, op, [pmid], lambda v: v in cards)
        attempt = {"pmid": pmid, "claim": cid, "purpose": purpose}
        trace.append(attempt)
        doc = opener(pmid)
        stamp, text = doc["accessed_at"], doc["text"]
        attempt.update(status=doc["status"], sha256=doc["sha256"], accessed_at=stamp)
        host.observe(op, True, captured=bool(text), opaque=False)
        src = {
            "locator": f"https://{DOMAIN}/{pmid}/",
            "version": "sha256:" + doc["sha256"] if text else None,
            "access": "abstract" if text else "blocked",
            "capture": "permitted_excerpt" if text else "unavailable",
        }
        facts = (
            [
                {
                    "topic": "report",
                    "value": text,
                    "evidence": text,
                    "position": "abstract",
                    "conditions": "Reported in abstract",
                }
            ]
            if text
            else []
        )
        record = {
            "source": src,
            "facts": facts,
            "refs": [],
            "title": cards[pmid]["title"],
        }
        records.append((op, pmid, "ok" if text else "blocked", record, stamp, cid))
    texts = passages(records)
    if len(texts) == 2:
        verdict = model.read(texts)
        findings = pair_result(
            goals[0], records, verdict, reasons["C1"], wording=getattr(model, "wording", None)
        )
    else:
        # Never release a whole abstract or treat a lone result as replication.
        findings = result(
            goals,
            [(op, n, s, dict(d, facts=[]), t, c) for op, n, s, d, t, c in records],
            missing,
            reasons,
        )
    packet: dict = dict(
        version=1,
        question=data["question"],
        as_of=None,
        methods=methods,
        limits=LIMITS,
        **host.accounting(),
        **findings,
    )
    host.accept(packet, True, lambda p: check_spans(p, records))
    render(packet)
    return packet


def trial(job, data, out, opener, replay) -> dict:
    require(digest(data) == job["settings"]["revision"], "changed inputs")
    host = Hosted(
        {"version": 1, "question": data["question"], "limits": LIMITS},
        [SCOPE],
        mode="mixed" if replay else "live",
    )
    reader = PreviousReader if job["arm"] == "D0" else Reader
    model = reader(data["question"], DIMENSION, job["settings"]["reader"])
    row: dict = dict(job, run_id=host.run_id, missing=True, trace=[])
    start = time.monotonic()
    try:
        p = investigate_web(
            data,
            host,
            model,
            job["arm"] != "C",
            opener,
            row["trace"],
            title_first=job["arm"] == "D"
            and job["settings"].get("adaptive_first", False),
        )
        (out / "packets" / (host.run_id + ".json")).write_text(json.dumps(p, indent=2))
        row.update(
            missing=False,
            dependence=p["claims"][0]["dependence"],
            evidence=[o["evidence"] for o in p["observations"]],
            stop=p["stop"],
        )
    except Exception as exc:  # noqa: BLE001 - retain every assigned failure without raw tool errors.
        row["error"] = str(exc) if isinstance(exc, Diagnostic) else type(exc).__name__
    return dict(
        row,
        operations=host.used,
        raw=model.verdict,
        wording=model.wording,
        suggestion=model.suggestion,
        tokens=model.tokens,
        calls=model.calls,
        seconds=round(time.monotonic() - start, 3),
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("ranking", type=Path)
    parser.add_argument("output", type=Path)
    wave = parser.add_mutually_exclusive_group()
    wave.add_argument("--reserve", action="store_true")
    wave.add_argument("--extension", action="store_true")
    wave.add_argument(
        "--validation",
        action="store_true",
        help="Compare fixed, previous and revised adaptive routing on new families",
    )
    wave.add_argument(
        "--transfer", action="store_true", help="Run the final transfer wave"
    )
    wave.add_argument(
        "--generalization",
        action="store_true",
        help="Run new families with adaptive first selection",
    )
    wave.add_argument(
        "--release", action="store_true", help="Compare policies with the stricter release check"
    )
    wave.add_argument(
        "--binding", action="store_true", help="Use 50 new families with direct study evidence"
    )
    wave.add_argument(
        "--passages", action="store_true", help="Use fresh families with direct PubMed opens"
    )
    wave.add_argument(
        "--roles", action="store_true", help="Run the study role evaluation on W801–1056"
    )
    wave.add_argument(
        "--linked", action="store_true", help="Evaluate study links on W1057–1328"
    )
    wave.add_argument(
        "--observation", action="store_true", help="Test new subjects on W1329–1648"
    )
    parser.add_argument(
        "--replay",
        type=Path,
        help="Reuse original captures, fetch newly chosen PMIDs live",
    )
    args = parser.parse_args()
    ranks = json.loads(args.ranking.read_text(encoding="utf8"))
    pubmed = args.passages or args.roles or args.linked or args.observation
    adaptive_first = args.generalization or args.release or args.binding or pubmed
    if args.observation:
        start, end = 1328, 1648
    elif args.linked:
        start, end = 1056, 1328
    elif args.roles:
        start, end = 800, 1056
    elif args.passages:
        start, end = 560, 800
    elif args.binding:
        start, end = 360, 560
    elif args.release:
        start, end = 264, 360
    elif args.generalization:
        start, end = 168, 264
    elif args.transfer:
        start, end = 128, 168
    elif args.validation:
        start, end = 80, 128
    elif args.extension:
        start, end = 60, 80
    else:
        start, end = (40, 60) if args.reserve else (0, 40)
    inputs = list(cases(ranks, start, end))
    index = {c["id"]: c["input"] for c in inputs}
    files = [
        Path(__file__),
        HERE / "live.py",
        HERE / "compare.py",
        *sorted((ROOT / "scripts/deepsearch").glob("*.py")),
    ]
    if pubmed:
        files.append(HERE / "web_pubmed.py")
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    if args.validation or args.transfer or adaptive_first:
        jobs = assign(inputs, SEED, 1, LIMITS, arms=("C", "D0", "D"))
    else:
        # Preserve the seed sequence across the three original waves.
        earlier = [
            dict(q, input={"corpus": {"sources": []}}) for q in QUESTIONS[:start]
        ]
        jobs = assign(earlier + inputs, SEED, 1, LIMITS)[start * 2 :]
    for job in jobs:
        job["settings"].update(
            model=MODEL,
            reader=digest(hashes),
            routing=hashes["locations.py"],
            tools="web.search + NCBI PubMed EFetch PMID" if pubmed else "web.search + Europe PMC PMID",
        )
        if adaptive_first:
            job["settings"]["adaptive_first"] = True
    meta = {
        "kind": "empirical model evaluation",
        "ollama": api("version")["version"],
        "model": MODEL,
        "model_digest": next(
            m["digest"] for m in api("tags")["models"] if m["name"] == MODEL
        ),
        "options": OPTIONS,
        "source_hashes": hashes,
        "ranking_digest": digest(ranks),
        "replay": bool(args.replay),
        "manifest": jobs,
    }
    if adaptive_first:
        meta["pages"] = ranks
    out = args.output
    out.mkdir(parents=True, exist_ok=False)
    (out / "packets").mkdir()
    cache = args.replay or out / "captures"
    if pubmed:
        from evaluation.web_pubmed import PubMed

        opener = PubMed(cache, replay=bool(args.replay))
    else:
        cache.mkdir(exist_ok=True)

        def opener(pmid):
            return lookup(pmid, cache, bool(args.replay or adaptive_first))
    (out / "manifest.json").write_text(json.dumps(meta, indent=2))
    # New waves share the same first live read of each requested PMID. Do not
    # prefetch. The trial accounts for each open even on a shared capture.
    with (out / "outcomes.jsonl").open("x", encoding="utf8") as f:
        for job in jobs:
            row = trial(
                job,
                index[job["question"]],
                out,
                opener,
                bool(args.replay),
            )
            f.write(json.dumps(row) + "\n")
            f.flush()
            print(
                job["question"],
                job["order"],
                row.get("error", "complete"),
                [t.get("status") for t in row["trace"]],
                flush=True,
            )


if __name__ == "__main__":
    main()
