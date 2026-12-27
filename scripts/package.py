"""Build the portable Codex plugin from its single source of truth."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / ".agents"
ARCHIVE = ROOT / "dist/deep-search.zip"


def members():
    yield PLUGIN / ".codex-plugin/plugin.json"
    for p in sorted((PLUGIN / "skills").rglob("*")):
        if p.is_file() and p.suffix in {".md", ".json", ".py"} and "__pycache__" not in p.parts:
            if p.resolve() != p:
                raise ValueError("Refusing a linked plugin member")
            yield p


def build(path=ARCHIVE):
    path.parent.mkdir(exist_ok=True, parents=True)
    with ZipFile(path, "w") as archive:
        for p in members():
            entry = ZipInfo(p.relative_to(PLUGIN).as_posix())
            entry.external_attr = 0o100644 << 16
            entry.create_system = 3
            archive.writestr(entry, p.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)


if __name__ == "__main__":
    build()
    print(ARCHIVE.relative_to(ROOT))
