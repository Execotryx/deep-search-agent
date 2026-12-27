"""Install the release in a temporary Codex profile and exercise it against a local stub."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from zipfile import ZipFile

from package import ARCHIVE, PLUGIN, ROOT, members

SELECTOR = "deep-search@deep-search-tools"
NAMES = sorted(p.parent.name for p in members() if p.name == "SKILL.md")


def check(ok, reason):
    if not ok:
        raise RuntimeError(reason)


class Provider(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        if not self.path.endswith("/responses"):
            self.send_error(404)
            return
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        text = json.dumps(body)
        self.server.observed.append(
            dict(
                skills=[x for x in NAMES if x + "/SKILL.md" in text],
                named_agent="Independently investigate a question, trace sources" in text,
                entry_loaded="Own the investigation through the final answer" in text,
                schema_forwarded=body.get("text", {}).get("format", {}).get("schema")
                == self.server.schema,
            )
        )
        output = json.dumps(self.server.answer)
        msg = dict(
            id="msg_search",
            type="message",
            role="assistant",
            status="completed",
            content=[dict(type="output_text", text=output, annotations=[])],
        )
        events = [
            dict(type="response.created", response=dict(id="resp_search", status="in_progress")),
            dict(
                type="response.output_item.added",
                output_index=0,
                item=dict(msg, content=[], status="in_progress"),
            ),
            dict(
                type="response.output_text.delta",
                item_id="msg_search",
                output_index=0,
                content_index=0,
                delta=output,
            ),
            dict(type="response.output_item.done", output_index=0, item=msg),
            dict(type="response.completed", response=dict(id="resp_search", status="completed")),
        ]
        response = "".join(
            "event: " + row["type"] + "\ndata: " + json.dumps(row) + "\n\n" for row in events
        ).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)


def smoke(root):
    home = root / "home"
    profile = root / "codex"
    work = root / "work"
    market = root / "market"
    for folder in (home, profile, work, market):
        folder.mkdir()
    with ZipFile(ARCHIVE) as archive:
        files = {p.relative_to(PLUGIN).as_posix(): p for p in members()}
        check(set(archive.namelist()) == files.keys(), "archive contents")
        for entry, p in files.items():
            check(archive.read(entry) == p.read_bytes(), "archive drift")
        archive.extractall(market / ".agents")
    shutil.copytree(PLUGIN / "plugins", market / ".agents/plugins")
    sentinel = profile / "unrelated"
    sentinel.write_text("unchanged")
    env = dict(
        PATH=os.environ["PATH"],
        HOME=str(home),
        CODEX_HOME=str(profile),
        LANG="C.UTF-8",
        NO_PROXY="localhost,127.0.0.1",
        HTTP_PROXY="http://127.0.0.1:1",
        HTTPS_PROXY="http://127.0.0.1:1",
    )

    def cli(*args, code=0):
        proc = subprocess.run(
            args,
            cwd=work,
            env=env,
            stdin=subprocess.DEVNULL,
            text=True,
            capture_output=True,
            timeout=60,
        )
        check(proc.returncode == code, f"Exit {proc.returncode} in {args[0]}: {proc.stderr[-500:]}")
        return proc.stdout if not code else proc.stderr

    version = cli("codex", "--version").strip()
    cli("codex", "plugin", "marketplace", "add", market, "--json")
    cli("codex", "plugin", "add", SELECTOR, "--json")
    registry = json.loads(cli("codex", "plugin", "list", "--json"))["installed"]
    check(
        len(registry) == 1 and registry[0]["enabled"] and registry[0]["pluginId"] == SELECTOR,
        "not installed",
    )
    installed = profile / "plugins/cache/deep-search-tools/deep-search" / registry[0]["version"]
    check(
        all((installed / path).read_bytes() == p.read_bytes() for path, p in files.items()),
        "installed drift",
    )
    shutil.rmtree(market / ".agents/skills")
    entry = installed / "skills/deep-search"
    script = entry / "scripts/search.py"
    examples = entry / "references/examples"
    schema = entry / "references/contracts/packet.schema.json"

    def control(*args, code=0):
        return json.loads(cli(sys.executable, "-B", script, *args, code=code))

    params = ["run", "--corpus", examples / "timing-corpus.json", "--db", "local.sqlite"]
    p = control(*params, "--request", examples / "request.json")
    check(p["status"] == "partial" and p["claims"][0]["dependence"] == "shared", "joint contrast")
    q = "How did the recorded runtime change with both changes enabled?"
    plain = control(*params, "--question", q)
    check(plain["status"] == "complete" and "8 s to 4 s" in plain["answer"], "plain question")
    (work / "invalid").write_text(json.dumps({**p, "status": "complete"}))
    check(control("validate", "invalid", code=2)["outcome"] == "invalid", "negative fixture")
    (work / "trace").write_text(
        json.dumps({"type": "item.started", "item": {"type": "web_search", "id": "w1"}})
    )
    check(control("audit", "trace")["outcome"] == "interrupted", "interruption")
    # Run the installed resolver and ledger in a separate interpreter outside the source tree.
    cli(
        sys.executable,
        "-B",
        "-c",
        """
import sys
sys.path.insert(0,sys.argv[1])
from deep_search.ledger import Ledger
from deep_search.contracts import Problem
limits=dict(queries=0,opens=1)
a=Ledger("local.sqlite","owner")
rid=a.start("binding",limits)
a.reserve([("0"*32,"opens","D1","C1","direct")])
a.close()
b=Ledger("local.sqlite","owner")
b.start("binding",limits,rid)
assert b.spent()==limits and b.history()[0]["state"]=="interrupted"
try:
    b.reserve([("1"*32,"opens","D1","C1","direct")])
except Problem as exc:
    assert str(exc)=="budget_exhausted"
else:
    raise RuntimeError("debit lost")
b.close()
""",
        script.parent,
    )
    with ThreadingHTTPServer(("127.0.0.1", 0), Provider) as server:
        server.schema = json.loads(schema.read_text())
        server.answer = p
        server.observed = []
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f"http://127.0.0.1:{server.server_port}/v1"
            args = [
                "codex",
                "exec",
                "--ephemeral",
                "--skip-git-repo-check",
                "--sandbox",
                "read-only",
                "--json",
                "--output-schema",
                schema,
                "-o",
                "packet.json",
                "-m",
                "fixture-local",
            ]
            for setting in [
                'model_provider="fixture"',
                'model_providers.fixture.name="Fixture"',
                f'model_providers.fixture.base_url="{url}"',
                'model_providers.fixture.wire_api="responses"',
                "model_providers.fixture.request_max_retries=0",
                "model_providers.fixture.stream_max_retries=0",
                "analytics.enabled=false",
                "project_doc_max_bytes=0",
                "features.shell_tool=false",
                "features.apps=false",
                "agents.enabled=false",
            ]:
                args.extend(["-c", setting])
            prompt = (
                "$deep-search:deep-search Use the attached synthetic evidence only. "
                + (examples / "request.json").read_text()
                + (examples / "timing-corpus.json").read_text()
            )
            events = [json.loads(line) for line in cli(*args, prompt).splitlines() if line.strip()]
            check(
                len(server.observed) == 1
                and server.observed[0]["entry_loaded"]
                and server.observed[0]["skills"] == NAMES
                and server.observed[0]["schema_forwarded"],
                "plugin discovery",
            )
            check(json.loads((work / "packet.json").read_text()) == p, "scripted answer")
            check(control("validate", "packet.json")["structure"] == "valid", "structural check")
            agents = profile / "agents"
            agents.mkdir(exist_ok=True)
            shutil.copyfile(ROOT / ".codex/agents/deep_search.toml", agents / "deep_search.toml")
            args[args.index("agents.enabled=false")] = "agents.enabled=true"
            cli(
                *args,
                "List the available agents. This is a scripted discovery check. Do not delegate.",
            )
            check(
                len(server.observed) == 2
                and not server.observed[0]["named_agent"]
                and server.observed[1]["named_agent"],
                "named loader discovery",
            )

        finally:
            server.shutdown()
            thread.join()
    check(any(e["type"] == "turn.completed" for e in events), "turn completion")
    check(json.loads((work / "packet.json").read_text()) == p, "scripted answer")
    check(control("validate", "packet.json")["structure"] == "valid", "structural check")
    cli("codex", "plugin", "remove", SELECTOR, "--json")
    cli("codex", "plugin", "marketplace", "remove", "deep-search-tools", "--json")
    check(
        not installed.exists()
        and sentinel.read_text() == "unchanged"
        and (work / "local.sqlite").exists(),
        "removal",
    )
    return dict(
        client=version,
        plugin=registry[0]["version"],
        installed_files=len(files),
        isolated=True,
        controlled_examples=["partial", "complete"],
        negative_rejected=True,
        recovery=True,
        scripted_completion=True,
        provider=server.observed,
        removal=True,
    )


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as root:
        print(json.dumps(smoke(Path(root)), indent=2))
