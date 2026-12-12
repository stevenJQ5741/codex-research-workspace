"""Resolve the configured research repository without changing the environment."""
import argparse
import json
import os
from pathlib import Path
import sys

ENVIRONMENT = "CODEX_RESEARCH_WORKSPACE_ROOT"
RESOURCES = {
    "writing_rules": "docs/rules/manuscript_writing_rules.md",
    "log_summary": "scripts/utils/summarize_run_output.py",
}


def resolve_workspace(explicit=None, environment=None, script=None):
    environment = os.environ if environment is None else environment
    configured = explicit or environment.get(ENVIRONMENT)
    candidates = [Path(configured).expanduser()] if configured else list(
        (Path(script or __file__).resolve()).parents
    )
    for candidate in candidates:
        root = candidate.resolve()
        if (root / "AGENTS.md").is_file() and (root / "skills/router/ask-jiang/SKILL.md").is_file():
            missing = [name for name, relative in RESOURCES.items() if not (root / relative).is_file()]
            if missing:
                raise ValueError("Workspace resources missing: " + ", ".join(missing))
            return {
                "status": "resolved",
                "root": str(root),
                "source": "argument" if explicit else ("environment" if configured else "script_ancestor"),
                "resources": {name: str(root / relative) for name, relative in RESOURCES.items()},
            }
    raise ValueError("Research repository unavailable; supply --root or " + ENVIRONMENT)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", help="Explicit repository location, takes precedence over environment")
    args = parser.parse_args()
    try:
        print(json.dumps(resolve_workspace(args.root), ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError) as error:
        print(json.dumps({"status": "workspace_unavailable", "error": str(error)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    sys.exit(main())
