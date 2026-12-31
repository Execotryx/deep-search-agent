"""Run the preserved navigation and protocol controls in a disposable directory."""

import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def codex():
    command = shutil.which("codex")
    if not command:
        raise RuntimeError("Codex CLI required")
    if command.lower().endswith(".cmd"):
        native = Path(command).parent / "node_modules/@openai/codex"
        return str(next(native.rglob("bin/codex.exe")))
    return command


def controls():
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(ROOT / "deep-search-checks.zip") as archive:
            archive.extractall(tmp)
        work = Path(tmp) / "deep-search-checks"

        def run(script):
            return json.loads(subprocess.check_output([sys.executable, "-B", script], cwd=work))

        graph = run("replay.py")
        for obj, name in [(graph, "replay"), (run("policies.py"), "policy")]:
            assert obj == json.loads((work / f"{name}-results.json").read_text())
        print(
            json.dumps(
                dict(
                    kind="graph simulation",
                    python=platform.python_version(),
                    environment=platform.system(),
                    corpus="archive graphs.jsonl",
                    orders=graph["orders_per_bundle"],
                    navigation={
                        k: dict(total=v["paired_orders"], **v["budgets"][2])
                        for k, v in graph["results"].items()
                    },
                )
            ),
            flush=True,
        )
        if os.name == "nt":
            # The archive's Linux-only environment omits Windows networking and temp paths.
            probe = work / "probe.py"
            source = probe.read_text().replace('exe = shutil.which("codex")', f"exe = {codex()!r}")
            source = source.replace(
                'env = {"PATH"',
                'env = {**{k:os.environ[k] for k in ("SYSTEMROOT","TEMP","TMP","WINDIR","COMSPEC")}, "USERPROFILE":str(here/"home"), "PATH"',
            )
            probe.write_text(source)
        trial = run("probe.py")
        baseline = json.loads((work / "probe-results.json").read_text())
        print(
            json.dumps(
                dict(
                    kind="scripted protocol test",
                    cli=trial["cli"],
                    reference=baseline["cli"],
                    environment=platform.system(),
                    same_except_version=dict(trial, cli=baseline["cli"]) == baseline,
                    trials={
                        k: dict(completed=v["checks"]["turn_completed"], accepted=v["local_shape_valid"])
                        for k, v in trial["trials"].items()
                    },
                )
            )
        )


if __name__ == "__main__":
    controls()
