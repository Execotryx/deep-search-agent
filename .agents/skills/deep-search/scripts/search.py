"""Run a controlled local investigation or inspect a v1 packet or Codex trace."""

import argparse
import json
import os
import sqlite3
import sys
from pathlib import Path

from deep_search.contracts import (
    Policy,
    Problem,
    loads,
    read,
    render,
    require,
    validate,
)
from deep_search.engine import run
from deep_search.host import audit, prepare


class SafeParser(argparse.ArgumentParser):
    def error(self, message):
        raise Problem("invalid_arguments")


def parser():
    cli = SafeParser(description=__doc__)
    commands = cli.add_subparsers(dest="action", required=True)
    for name in ("run", "prepare"):
        p = commands.add_parser(name)
        group = p.add_mutually_exclusive_group(required=True)
        group.add_argument("--question")
        group.add_argument("--request", type=Path)
        p.add_argument(
            "--policy", type=Path, required=name == "prepare", help="trusted local allowlist"
        )
        if name == "run":
            p.add_argument("--corpus", type=Path, required=True)
            p.add_argument(
                "--db", type=Path, default=Path.home() / ".local/state/deep-search/runs.sqlite"
            )
            p.add_argument("--resume", help="host recovery of a previously interrupted process")
            p.add_argument(
                "--text", action="store_true", help="render the verified answer in place of JSON"
            )
    p = commands.add_parser("audit")
    p.add_argument("trace", type=Path)
    p.add_argument(
        "--complete-trace",
        action="store_true",
        help="attest that all native web events are present",
    )
    commands.add_parser("validate").add_argument("packet", type=Path)
    return cli


def main(args):
    if args.action == "validate":
        validate(read(args.packet))
        return {"structure": "valid", "source_review": "required"}
    if args.action == "audit":
        with args.trace.open(encoding="utf-8") as data:
            return audit(
                (loads(line) for line in data if line.strip()), complete_trace=args.complete_trace
            )
    request = args.question if args.request is None else read(args.request)
    if args.request is not None:
        require(isinstance(request, dict), "invalid_request")
    policy = Policy(**read(args.policy)) if args.policy else None
    if args.action == "prepare":
        return prepare(request, policy)
    require(str(args.db) != ":memory:", "durable_storage_required")
    owner = str(os.getuid()) if hasattr(os, "getuid") else str(Path.home())
    result = run(
        request, read(args.corpus), args.db, owner=owner, policy=policy, resume=args.resume
    )
    if args.text:
        return render(
            result, request.get("output", "brief") if isinstance(request, dict) else "brief"
        )
    return result


if __name__ == "__main__":
    os.umask(0o077)
    try:
        answer = main(parser().parse_args())
        print(
            answer if isinstance(answer, str) else json.dumps(answer, ensure_ascii=False, indent=2)
        )
    except (Exception, KeyboardInterrupt) as exc:
        # Never echo the question, filename, protected content, or a traceback.
        reason = "invalid_input"
        state = "invalid"
        if isinstance(exc, Problem):
            reason = str(exc)
            if reason in {
                "entry_unavailable",
                "enforcement_unavailable",
                "restricted_result",
                "resume_denied",
            }:
                state = "unavailable"
        elif isinstance(exc, KeyboardInterrupt):
            state, reason = "cancelled", "interrupted"
        elif isinstance(exc, (sqlite3.Error, OSError)):
            state, reason = "failed", "storage_or_input_unavailable"
        print(json.dumps({"outcome": state, "reason": reason}), file=sys.stderr)
        sys.exit(2)
