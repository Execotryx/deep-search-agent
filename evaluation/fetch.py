"""Build a local, untracked snapshot. Only public arXiv IDs are accepted."""

import hashlib
import html
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
CACHE = HERE.parent / ".deep-search" / "abstracts"
QUESTIONS = json.loads((HERE / "research.json").read_text(encoding="utf8"))
PINS = json.loads((HERE / "papers.json").read_text(encoding="utf8"))


def parse(page, paper):
    def match(pattern):
        m = re.search(pattern, page, re.S)
        if not m:
            raise ValueError("unexpected abstract format for " + paper)
        return " ".join(html.unescape(re.sub("<[^>]+>", "", m[1])).split())

    title = match(r'<meta name="citation_title" content="(.*?)"')
    abstract = (
        match(r'<blockquote class="abstract[^"]*">(.+?)</blockquote>').removeprefix("Abstract:").strip()
    )
    version = match(r"arXiv:(" + re.escape(paper) + r"v\d+)")
    return dict(
        title=title,
        abstract=abstract,
        version=version,
        url="https://arxiv.org/abs/" + version,
        sha256=hashlib.sha256((title + "\n" + abstract).encode()).hexdigest(),
    )


TRANSFER = json.loads((HERE / "transfer.json").read_text(encoding="utf8"))
FRESH = json.loads((HERE / "fresh.json").read_text(encoding="utf8"))


def fetch():
    CACHE.mkdir(exist_ok=True, parents=True)
    for paper in dict.fromkeys(p for *_, papers in QUESTIONS + TRANSFER + FRESH for p in papers):
        if not re.fullmatch(r"\d{4}\.\d{4,5}", paper):
            raise ValueError("invalid arXiv id")
        dest = CACHE / (paper + ".json")
        if dest.exists():
            continue
        version = PINS[paper]["version"]
        if not re.fullmatch(re.escape(paper) + r"v\d+", version):
            raise ValueError("invalid arXiv version")
        url = "https://arxiv.org/abs/" + version
        try:
            with urlopen(
                Request(url, headers={"User-Agent": "DeepSearchResearch/1.0"}), timeout=20
            ) as r:
                item = parse(r.read().decode(), paper)
            if item["sha256"] != PINS[paper]["sha256"]:
                raise ValueError("abstract changed")
            item["retrieved"] = datetime.now(timezone.utc).isoformat()
            dest.write_text(json.dumps(item), encoding="utf8")
            print(item["version"], len(item["abstract"]), flush=True)
        except (ValueError, OSError) as exc:
            print(paper, type(exc).__name__, flush=True)
        time.sleep(3.2)


if __name__ == "__main__":
    fetch()
