#!/usr/bin/env python3
"""Inspect, install and roll back verified project copies. No network calls."""
import argparse
import json
from pathlib import Path
import sys

from managed_skill_set import deploy


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--mode", choices=("copy", "auto", "symlink"), default="auto")
    parser.add_argument("--destination", type=Path, help="Explicit global installer destination (copies only)")
    group = parser.add_mutually_exclusive_group()
    for op in ("check", "apply", "update-preview", "update-managed", "rollback"):
        group.add_argument("--" + op, dest="operation", action="store_const", const=op)
    args = parser.parse_args()
    root = args.root.resolve()
    global_install = args.destination is not None
    dest = args.destination if global_install else root / ".agents/skills"
    operation = args.operation or "preview"
    try:
        out = deploy(root, dest, operation, "copy" if global_install else args.mode, global_install)
        print(json.dumps(out, indent=2))
        if out.get("blocked") or (operation in {"check", "apply", "update-managed"} and not out["complete"]):
            return 1
        return 0
    except (OSError, RuntimeError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"error": str(exc), "complete": False}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
