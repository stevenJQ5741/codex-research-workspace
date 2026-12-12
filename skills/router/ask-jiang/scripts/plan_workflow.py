"""Plan assessed actions and Chinese instruction prefixes. No Skill execution or usage inference."""
import argparse
import json
import re
import sys

MODES = ("daily", "discussion", "research", "strict")
MARKERS = dict(zip(("日常", "讨论", "科研", "严格审查"), MODES))
_NAMES = "|".join(map(re.escape, MARKERS))
_PREFIX = re.compile(
    rf"[\s\ufeff]*(?:【({_NAMES})】|\[({_NAMES})\]|({_NAMES})[ \t　]*[:：])"
)


def opening_mode(text):
    """Read only the start of a user instruction. Never scan source lines."""
    if not isinstance(text, str):
        raise ValueError("Opening must be a string")
    match = _PREFIX.match(text)
    if match is None:
        return "auto"
    key = next(g for g in match.groups() if g)
    rest = text[match.end():].lstrip(" \t　:：")
    if _PREFIX.match(rest):
        raise ValueError("Use one marker per instruction, or label separate answer parts")
    return MARKERS[key]


LEVELS = {
    "daily": "chat transform email usage",
    "discussion": "idea challenge",
    "research": ("assumptions progress experiment theory uncertain model analysis calculate "
                 "dsc heat wording review paper terms slides brief qa handoff maintenance"),
    "strict": "mechanism claim novelty submission release publish",
}
DEPTH = {action: level for level, actions in LEVELS.items() for action in actions.split()}
THEORY = frozenset(
    "theory uncertain experiment model calculate heat mechanism claim novelty submission paper".split()
)
CLAIMS = frozenset("claim mechanism novelty submission paper".split())
WRITING = {
    "review": "manuscript-review",
    "wording": "manuscript-review",
    "submission": "manuscript-review",
    "slides": "presentation-review",
    "brief": "research-brief-editor",
}
OUTPUTS = {
    "email": "japanese-email",
    "handoff": "handoff",
    "usage": "skill-usage-report",
}


# These are proposed checks. The execution record is maintained separately.
STRICT_CHECKS = (
    ({"publish"}, ["check_authority_and_fresh_branch", "verify_server_push_time_and_jst_name",
                   "verify_previous_tip_default_and_tracking"]),
    ({"review", "paper", "submission", "wording", "terms"},
     ["trace_in_scope_items_to_source", "cross_check_group_unit_and_locks", "locate_discrepancies"]),
    ({"analysis", "calculate", "dsc", "heat"},
     ["recompute_decisive_result_or_check_independent_limit", "test_sensitive_assumptions"]),
    ({"claim", "mechanism", "novelty", "model", "theory", "experiment", "submission"},
     ["check_decisive_sources_and_applicability", "test_competing_interpretation"]),
    ({"slides", "brief", "qa", "release"},
     ["check_in_scope_invariants_against_baseline", "review_changed_output_at_final_size_if_visual"]),
    ({"transform", "email"}, ["compare_fidelity_and_protected_tokens"]),
)


def scope_checks(requested, chosen):
    checks = []
    if chosen in {"research", "strict"}:
        if requested & {"review", "wording", "submission", "paper", "terms"}:
            checks.append("compare_requested_passages_and_dependencies")
        if requested & {"analysis", "calculate", "dsc", "heat"}:
            checks.append("verify_inputs_units_and_calculation")
    if chosen == "strict":
        for actions, tasks in STRICT_CHECKS:
            if requested & actions:
                checks.extend(tasks)
        if checks:
            checks.append("distinguish_checked_unresolved_and_out_of_scope")
    return checks


def plan(actions, mode="auto"):
    """Combine all actions. Depth is a floor for scrutiny, never permission to add work."""
    if not isinstance(actions, (tuple, list)) or not actions:
        raise ValueError("Supply a nonempty action list")
    if any(not isinstance(a, str) or a not in DEPTH for a in actions):
        raise ValueError("Unknown action. Inspect the request or use uncertain for scientific ambiguity")
    if mode != "auto" and mode not in MODES:
        raise ValueError("Unknown mode")
    items = list(dict.fromkeys(actions))
    requested = set(items)
    minimum = max((DEPTH[a] for a in items), key=MODES.index)
    # A discussion with another specialist deliverable is already mixed work.
    if minimum == "discussion" and requested.intersection(OUTPUTS):
        minimum = "research"
    chosen = minimum if mode == "auto" else max(minimum, mode, key=MODES.index)
    stages = []

    def add(step, owner, *supports):
        if len(supports) > 2 or len(set((owner,) + supports)) != len(supports) + 1:
            raise ValueError("Invalid stage membership")
        stages.append({"stage": step, "primary": owner, "supporting": list(supports)})

    design = "experiment" in requested
    if requested & {"challenge", "assumptions", "progress"} and not design:
        add("scope", "research-grill")
    if requested & THEORY:
        add("theory", "theory-grounding")
    if design:
        add("design", "research-grill")

    domains = [a for a in items if a in {"dsc", "heat"}]
    compute = bool(requested & {"analysis", "calculate"})
    for domain in domains:
        owner = "dsc-analysis" if domain == "dsc" else "heat-transfer-analysis"
        helpers = ["analysis-feedback-loop"] if compute and len(domains) == 1 else []
        add(domain, owner, *helpers)
    if compute and len(domains) != 1:
        add("analysis", "analysis-feedback-loop")
    if requested & CLAIMS:
        add("claims", "claim-evidence-audit")

    # Keep distinct deliverables. Attach terminology once, to its first consumer.
    terms = ["shared-language"] if "terms" in requested else []
    if "paper" in requested:
        add("draft", "manuscript-pipeline", *terms)
        terms = []
    owners = list(dict.fromkeys(WRITING[a] for a in items if a in WRITING))
    if "paper" in requested and "manuscript-review" not in owners:
        owners.insert(0, "manuscript-review")
    for owner in owners:
        add("content", owner, *terms)
        terms = []
    if terms:
        add("terminology", "shared-language")
    # 'qa' denotes a distinct general QA task. Pair QA belongs to native release.
    if "qa" in requested:
        add("qa", "artifact-qa")
    if "release" in requested:
        add("release", "office-native-release")
    if requested & {"maintenance", "publish"}:
        add("maintenance", "workspace-maintenance")
    for action, owner in OUTPUTS.items():
        if action in requested:
            add(action, owner)

    return {
        "status": "plan_only", "receipt_required": True,
        "actions": items, "requested_mode": mode,
        "mode": chosen, "minimum_mode": minimum,
        "raised": mode != "auto" and mode != chosen,
        "checks_in_scope": scope_checks(requested, chosen),
        "theory_actions": [a for a in items if a in THEORY],
        "theory_decision": "run_original_preflight" if requested & THEORY else "no_inference_declared",
        "review_boundary": "resolve_before_inference" if "uncertain" in requested else "as_requested",
        "direct_actions": [a for a in items if a in {"chat", "transform", "idea"}],
        "stages": stages,
    }


def plan_parts(data, continuing="auto"):
    """One plan per assessed instruction. Local markers and raised scrutiny never leak."""
    if continuing not in ("auto",) + MODES:
        raise ValueError("Invalid continuing mode")
    if not isinstance(data, dict) or set(data) != {"parts"}:
        raise ValueError("Expected an object containing only parts")
    parts = data["parts"]
    if not isinstance(parts, list) or not parts:
        raise ValueError("Expected at least one answer part")
    default = continuing
    seen, results = set(), []
    for index, part in enumerate(parts):
        if not isinstance(part, dict) or set(part) != {"label", "opening", "actions"}:
            raise ValueError("Each part requires label, opening and assessed actions")
        label = part["label"]
        if (not isinstance(label, str) or not label.strip() or not label.isprintable()
                or "｜" in label or label.strip() in seen):
            raise ValueError("Use distinct single-line labels")
        label = label.strip()
        seen.add(label)
        explicit = opening_mode(part["opening"])
        if index == 0 and explicit != "auto":
            default = explicit
        selected = default if explicit == "auto" else explicit
        result = plan(part["actions"], selected)
        results.append({"label": label, "explicit_mode": explicit, **result})
    return {"status": "plan_only", "receipt_required": True, "default_mode": default,
            "mixed_modes": len({r["mode"] for r in results}) > 1, "parts": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("actions", nargs="*", help="Assessed actions: " + ", ".join(sorted(DEPTH)))
    parser.add_argument("--mode", choices=("auto",) + MODES, default="auto")
    parser.add_argument("--opening", help="Leading instruction or marker for one task")
    parser.add_argument("--parts", action="store_true", help="Read assessed parts as JSON on stdin")
    args = parser.parse_args()
    try:
        if args.parts:
            if args.actions or args.opening is not None:
                raise ValueError("Specify all actions and markers inside parts")
            result = plan_parts(json.load(sys.stdin.buffer), args.mode)
        else:
            detected = opening_mode(args.opening or "")
            if detected != "auto" and args.mode not in ("auto", detected):
                raise ValueError("Conflicting marker and --mode")
            result = plan(args.actions, args.mode if detected == "auto" else detected)
    except (ValueError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
