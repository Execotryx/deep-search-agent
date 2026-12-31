"""Build a local marketplace with exactly the six public skills."""

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents/skills"
NAMES = ["deep-search"] + [
    "deep-search-" + m for m in ("identity", "origin", "replication", "challenge", "coverage")
]


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf8")


def build(out):
    out.mkdir(parents=True, exist_ok=False)
    plugin = out / "plugins/deep-search"
    for name in NAMES:
        assert (SKILLS / name / "SKILL.md").is_file()
        shutil.copytree(
            SKILLS / name,
            plugin / "skills" / name,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
    write(
        plugin / ".codex-plugin/plugin.json",
        {
            "name": "deep-search",
            "version": "1.0.10",
            "skills": "./skills/",
            "description": "Trace claims to primary records and report independence, counterevidence and remaining gaps.",
        },
    )
    write(
        out / ".agents/plugins/marketplace.json",
        {
            "name": "deep-search-local",
            "interface": {"displayName": "Deep Search Local"},
            "plugins": [
                {
                    "name": "deep-search",
                    "source": {"source": "local", "path": "./plugins/deep-search"},
                    "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                    "category": "Productivity",
                }
            ],
        },
    )
    return plugin


if __name__ == "__main__":
    print(build(Path(sys.argv[1])))
