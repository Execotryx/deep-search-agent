"""Exercise a real Codex CLI with an isolated profile and a scripted local provider."""

import json
import os
import subprocess
import sys
import threading
import tomllib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from deepsearch.contracts import validate

from tools.controls import codex
from tools.package_plugin import NAMES, ROOT, SKILLS, build


def invoke(entry, cwd, *args, success=True):
    cmd = [sys.executable, "-B", str(entry / "scripts/search.py"), "run", "--timing", *args]
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=30)
    assert proc.returncode == (0 if success else 2), proc.stderr
    return json.loads(proc.stdout)


def test_method_resolution(tmp_path):
    loader = tomllib.loads((ROOT / ".codex/agents/deep_search.toml").read_text())
    assert (
        loader["name"] == "deep_search"
        and ".agents/skills/deep-search/SKILL.md" in loader["developer_instructions"]
    )
    plugin = build(tmp_path / "market")
    entry = plugin / "skills/deep-search"
    decoy = tmp_path / ".agents/skills/deep-search-replication"
    decoy.mkdir(parents=True)
    (decoy / "SKILL.md").write_text("name: deep-search-replication\nDecoy")
    (plugin / "skills/deep-search-replication/SKILL.md").unlink()
    packet = invoke(entry, tmp_path, "--question", "Did caching alone halve runtime?")["packet"]
    assert packet["stop"] == "limited" and packet["methods"] == ["deep-search-origin"]
    assert "deep-search-replication" in packet["answer"] and packet["claims"][0]["state"] == "supported"


def test_codex_plugin(tmp_path):
    profile = tmp_path / "profile"
    profile.mkdir()
    sentinel = profile / "untouched.txt"
    sentinel.write_text("keep")
    market = tmp_path / "market"
    build(market)
    work = tmp_path / "work"
    work.mkdir()
    env = {
        k: os.environ[k]
        for k in ("PATH", "SYSTEMROOT", "TEMP", "TMP", "WINDIR", "COMSPEC")
        if k in os.environ
    }
    env.update(
        HOME=str(profile),
        USERPROFILE=str(profile),
        CODEX_HOME=str(profile),
        NO_PROXY="127.0.0.1,localhost",
        HTTPS_PROXY="http://127.0.0.1:1",
        HTTP_PROXY="http://127.0.0.1:1",
    )

    def cli(*args):
        p = subprocess.run(
            [codex(), *args],
            env=env,
            cwd=work,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=60,
            encoding="utf8",
        )
        assert p.returncode == 0, p.stderr[-800:]
        return p.stdout

    cli("plugin", "marketplace", "add", str(market), "--json")
    selector = "deep-search@deep-search-local"
    from pathlib import Path

    installed = Path(json.loads(cli("plugin", "add", selector, "--json"))["installedPath"])
    for name in NAMES:
        source = SKILLS / name
        for path in source.rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts:
                assert (
                    installed / "skills" / name / path.relative_to(source)
                ).read_bytes() == path.read_bytes()
    entry = installed / "skills/deep-search"
    result = invoke(entry, work, "--request", str(entry / "references/request.json"))
    packet = result["packet"]
    validate(packet)
    assert packet["stop"] == "scope_exhausted" and "8 s to 4 s" in result["answer"]
    negative = work / "bad.json"
    negative.write_text(json.dumps(dict(version=1, question="hidden", callback="denied")))
    rejected = invoke(entry, work, "--request", str(negative), success=False)
    assert rejected["status"] == "invalid" and "hidden" not in str(rejected)
    # Run crash/recovery against the installed modules, with no checkout on the search path.
    check = """
import sys, sqlite3, getpass
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from deepsearch.frozen import Frozen,timing
from deepsearch.runner import investigate
q="Did caching alone halve runtime?"
original=Frozen.open
def interrupt(self,name):
    raise SystemExit
Frozen.open=interrupt
try:
    investigate(q,*timing(q),Path("interrupted"),getpass.getuser())
except SystemExit:
    pass
Frozen.open=original
db=sqlite3.connect("interrupted/runs.sqlite")
run=db.execute("SELECT run FROM runs").fetchone()[0]
packet=investigate(q,*timing(q),Path("interrupted"),getpass.getuser(),resume=run)["packet"]
assert packet["status"]=="partial" and packet["spent"]["opens"]==2 and len(packet["sources"])==1
"""
    subprocess.run(
        [sys.executable, "-I", "-B", "-c", check, str(entry / "scripts")], cwd=work, check=True
    )
    observed = []

    class Stub(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            pass

        def do_POST(self):
            req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            incoming = json.dumps(req).replace("\\\\", "/")

            observed.append(
                (
                    all(name + "/SKILL.md" in incoming for name in NAMES),
                    "Own the investigation through delivery" in incoming,
                )
            )
            message = dict(
                id="m1",
                type="message",
                role="assistant",
                status="completed",
                content=[dict(type="output_text", text=json.dumps(packet), annotations=[])],
            )
            events = [
                dict(type="response.created", response=dict(id="r1", status="in_progress")),
                dict(
                    type="response.output_item.added",
                    output_index=0,
                    item=dict(message, content=[], status="in_progress"),
                ),
                dict(type="response.output_item.done", output_index=0, item=message),
                dict(type="response.completed", response=dict(id="r1", status="completed")),
            ]
            body = "".join(
                "event: " + e["type"] + "\ndata: " + json.dumps(e) + "\n\n" for e in events
            ).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    with ThreadingHTTPServer(("127.0.0.1", 0), Stub) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            cli(
                "exec",
                "--ephemeral",
                "--skip-git-repo-check",
                "--sandbox",
                "read-only",
                "--json",
                "-m",
                "fixture-local",
                "-c",
                'model_provider="fixture"',
                "-c",
                'model_providers.fixture.name="Fixture"',
                "-c",
                f'model_providers.fixture.base_url="http://127.0.0.1:{server.server_port}/v1"',
                "-c",
                'model_providers.fixture.wire_api="responses"',
                "-c",
                "features.shell_tool=false",
                "-c",
                "features.apps=false",
                "-c",
                "agents.enabled=false",
                "-c",
                "analytics.enabled=false",
                "--output-schema",
                str(entry / "references/packet.schema.json"),
                "-o",
                "answer.json",
                "Use $deep-search:deep-search for the supplied timing request. Return only the packet.",
            )
        finally:
            server.shutdown()
            thread.join()
    assert observed == [(True, True)]
    assert json.loads((work / "answer.json").read_text()) == packet
    cli("plugin", "remove", selector)
    cli("plugin", "marketplace", "remove", "deep-search-local")
    assert sentinel.read_text() == "keep" and not entry.exists()
