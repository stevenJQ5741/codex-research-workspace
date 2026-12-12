"""Format operator-confirmed actual Skill use. No host introspection, persistence or planning."""
import argparse
import json
from pathlib import Path
import re
import sys

NAMES = {"daily": "日常", "discussion": "讨论", "research": "科研", "strict": "严格审查"}
SKILL_NAME = re.compile(r"[A-Za-z0-9_-]+(?::[A-Za-z0-9_-]+)?")


REGISTRY = Path(__file__).resolve().parents[1] / "references/inventory.json"


def registered_names(external=()):
    registry = json.loads(REGISTRY.read_bytes())
    names = registry["local"] + registry["external"] + list(external)
    if any(not isinstance(s, str) or not SKILL_NAME.fullmatch(s) for s in names):
        raise ValueError("Invalid registered Skill name")
    return set(names)


def format_receipt(record, *, external=(), detailed=False):
    """Unknown use is null. An empty list explicitly confirms direct work."""
    if (not isinstance(record, dict) or set(record) != {"status", "routed", "parts"}
            or record["status"] != "actual_use" or type(record["routed"]) is not bool):
        raise ValueError("Supply confirmed actual_use with routed and parts, never a plan")
    parts = record["parts"]
    if not isinstance(parts, list) or not parts:
        raise ValueError("At least one actual answer part is required")
    allowed = registered_names(external)
    fields, seen, rows = ["Skill"], set(), []
    for part in parts:
        if (not isinstance(part, dict) or not {"label", "mode", "used"} <= set(part)
                or set(part) - {"label", "mode", "used", "incomplete", "evidence"}
                or type(part.get("incomplete", False)) is not bool):
            raise ValueError("Supply label, effective mode, used and optional incomplete")
        label = part["label"]
        if (not isinstance(label, str) or not label.isprintable() or "｜" in label
                or label.strip() in seen or len(parts) > 1 and not label.strip()):
            raise ValueError("Each mixed answer part needs a distinct single-line label")
        label = label.strip()
        seen.add(label)
        if not isinstance(part["mode"], str) or part["mode"] not in NAMES:
            raise ValueError("Unknown effective mode")
        mode = NAMES[part["mode"]]
        used = part["used"]
        if used is None:
            use = "未核实"
        else:
            if not isinstance(used, list) or any(
                not isinstance(s, str) or not SKILL_NAME.fullmatch(s)
                or s in {"ask-jiang", "skill-usage-report"} for s in used
            ):
                raise ValueError("Use contributing Skill names only. Record routing separately")
            unknown = sorted(set(used) - allowed)
            if unknown:
                raise ValueError("Unregistered Skill: " + ", ".join(unknown))
            use = "、".join(dict.fromkeys(used)) or "无专项"
        evidence = part.get("evidence", [])
        if not isinstance(evidence, list):
            raise ValueError("Evidence must be a list")
        covered = set()
        for item in evidence:
            if (not isinstance(item, dict)
                    or set(item) != {"skill", "kind", "contribution", "status"}
                    or not all(isinstance(v, str) and v.strip() and v.isprintable()
                               for v in item.values())
                    or item["skill"] not in (used or [])
                    or item["kind"] not in {"rule", "program"}
                    or item["status"] not in {"done", "partial", "failed"}):
                raise ValueError("Each evidence row must describe actual use in this part")
            if item["status"] != "done" and not part.get("incomplete"):
                raise ValueError("Unfinished evidence requires incomplete=true")
            covered.add(item["skill"])
            rows.append({"part": label, **item})
        for skill in dict.fromkeys(used or []):
            if skill not in covered:
                rows.append({"part": label, "skill": skill, "kind": "unknown",
                             "contribution": "未提供执行明细", "status": "unverified"})
        text = f"{label}（{mode}）{use}" if len(parts) > 1 else f"{mode} · {use}"
        fields.append(text + ("（未完成）" if part.get("incomplete") else ""))
    if record["routed"]:
        fields.append("路由 ask-jiang")
    line = "｜".join(fields)
    return {"receipt": line, "basis": "operator_reported", "details": rows} if detailed else line


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--external", action="append", default=[], metavar="NAME",
                        help="Explicitly register one additional external Skill for this invocation")
    parser.add_argument("--detailed", action="store_true", help="Include supplied rule/program evidence")
    args = parser.parse_args()
    try:
        line = format_receipt(json.load(sys.stdin.buffer), external=args.external, detailed=args.detailed)
        if args.detailed:
            line = json.dumps(line, ensure_ascii=False, indent=2)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
    sys.stdout.buffer.write((line + "\n").encode("utf-8"))
