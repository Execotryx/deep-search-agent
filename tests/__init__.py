import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents/skills"
CLI = SKILLS / "deep-search/scripts/search.py"
sys.path.insert(0, str(CLI.parent))
