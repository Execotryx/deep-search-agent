"""Standalone command. Use within a host-authorized private working directory."""

import argparse
import getpass
import json
import sqlite3
from pathlib import Path

from deepsearch.contracts import Diagnostic, request, validate
from deepsearch.frozen import timing
from deepsearch.runner import investigate


def load(path):
    return json.loads(path.read_text(encoding="utf8"))


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(required=True, dest="command")
    check = commands.add_parser("check")
    check.add_argument("--packet", type=Path, required=True)
    run = commands.add_parser("run")
    source = run.add_mutually_exclusive_group(required=True)
    source.add_argument("--timing", action="store_true")
    source.add_argument("--fixture", type=Path)
    value = run.add_mutually_exclusive_group(required=True)
    value.add_argument("--request", type=Path)
    value.add_argument("--question")
    run.add_argument("--directory", type=Path, default=Path(".deep-search"))
    run.add_argument("--resume")
    args = parser.parse_args()
    if args.command == "check":
        validate(load(args.packet))
        return {"validation": "shape and references only"}
    value = args.question if args.question is not None else load(args.request)
    req = request(value)
    if args.timing:
        corpus, plans = timing(req["question"])
    else:
        fixture = load(args.fixture)
        corpus, plans = fixture["corpus"], fixture["goals"]
        if fixture["question"] != req["question"]:
            raise Diagnostic("question differs from fixture")
    return investigate(value, corpus, plans, args.directory, getpass.getuser(), resume=args.resume)


if __name__ == "__main__":
    try:
        print(json.dumps(main(), indent=2))
    except Diagnostic as error:
        print(json.dumps(dict(status=error.status, reason=str(error))))
        raise SystemExit(2)
    except (OSError, sqlite3.Error, KeyError, TypeError, ValueError):
        print(json.dumps(dict(status="failed", reason="input or storage unavailable")))
        raise SystemExit(2)
