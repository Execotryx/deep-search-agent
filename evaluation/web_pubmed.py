"""Repeat a matched wave with direct PubMed opens if Europe PMC is unavailable."""

import argparse
import hashlib
import json
import re
import time
from datetime import UTC, datetime
from pathlib import Path
from urllib.request import Request, build_opener
from xml.etree import ElementTree

from evaluation import web


def parse_abstract(pmid: str, xml: bytes) -> str:
    citations = ElementTree.fromstring(xml).findall("./PubmedArticle/MedlineCitation")
    web.require(
        len(citations) == 1 and citations[0].findtext("PMID") == pmid, "wrong PMID"
    )
    parts = []
    for section in citations[0].findall("./Article/Abstract/AbstractText"):
        parts.append(section.get("Label", ""))
        parts.extend(section.itertext())
    return " ".join(" ".join(parts).split())


class PubMed:
    """Single-threaded and rate-limited. Cache failed opens as well as successful ones."""

    def __init__(self, cache: Path, *, replay=False):
        self.cache = cache
        self.cache.mkdir(exist_ok=replay)
        self.ready = 0.0

    def __call__(self, pmid: str):
        web.require(re.fullmatch(r"[1-9][0-9]{0,8}", pmid), "invalid PMID")
        path = self.cache / f"{pmid}.json"
        if path.exists():
            return web.lookup(pmid, self.cache, True)
        time.sleep(max(0.0, self.ready - time.monotonic()))
        self.ready = time.monotonic() + 0.5
        stamp = datetime.now(UTC).isoformat()
        url = (
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?"
            f"db=pubmed&id={pmid}&retmode=xml&tool=deepsearch"
        )
        request = Request(url, headers={"User-Agent": "DeepSearchResearch/1.0"})
        try:
            with build_opener(web.NoRedirect).open(request, timeout=18) as stream:
                text = parse_abstract(pmid, stream.read())
            status = "ok" if text else "metadata"
        except (OSError, ElementTree.ParseError, ValueError, web.Diagnostic) as exc:
            text, status = "", type(exc).__name__
        record = {
            "text": text,
            "status": status,
            "sha256": web.digest(text),
            "accessed_at": stamp,
        }
        path.write_text(json.dumps(record), encoding="utf8")
        return record


def repeat(source: Path, root: Path):
    """Use only the frozen manifest, never decisions, earlier texts or labels."""
    manifest = json.loads((source / "live/manifest.json").read_text(encoding="utf8"))
    pages = manifest["pages"]
    web.require(web.digest(pages) == manifest["ranking_digest"], "changed search")
    freeze = json.loads((source / "freeze.json").read_text(encoding="utf8"))
    for name, checksum in freeze["files"].items():
        web.require(
            hashlib.sha256(Path(name).read_bytes()).hexdigest() == checksum, name
        )
    web.require(
        manifest["model"] == web.MODEL and manifest["options"] == web.OPTIONS, "model"
    )
    model = next(m for m in web.api("tags")["models"] if m["name"] == web.MODEL)
    web.require(model["digest"] == manifest["model_digest"], "model version")
    inputs = {c["id"]: c["input"] for c in web.cases(pages, 360, 560)}
    root.mkdir()
    out = root / "live"
    (out / "packets").mkdir(parents=True)
    reader = PubMed(out / "captures")
    for job in manifest["manifest"]:
        job["settings"]["tools"] = "web.search + NCBI PubMed EFetch PMID"
    manifest["adapter"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    manifest["repeat_utc"] = datetime.now(UTC).isoformat()
    for name in ("validation.json", "freeze.json"):
        (root / name).write_bytes((source / name).read_bytes())
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf8")
    with (out / "outcomes.jsonl").open("x", encoding="utf8") as f:
        for job in manifest["manifest"]:
            row = web.trial(job, inputs[job["question"]], out, reader, False)
            print(json.dumps(row), file=f, flush=True)


def audit(root: Path):
    pages = json.loads((root / "validation.json").read_text(encoding="utf8"))
    cache = root / "live/captures"
    lines = (root / "live/outcomes.jsonl").read_text(encoding="utf8").splitlines()
    web.require(len(lines) == len(pages) * 3, "incomplete trial")
    reader = PubMed(root / "audit-captures")
    with (root / "validation-audit.jsonl").open("x", encoding="utf8") as f:
        for page in pages:
            if int(page["id"][1:]) % 4 == 0:
                continue
            for hit in page["records"]:
                n = hit["id"]
                if (cache / f"{n}.json").exists():
                    continue
                doc = reader(n)
                data = {k: doc[k] for k in ("status", "sha256", "accessed_at")}
                print(
                    json.dumps(dict(q=page["id"], pmid=n, **data)), file=f, flush=True
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    repeat(args.source, args.destination)
    audit(args.destination)
