---
name: manuscript-review
description: Review an existing manuscript or section for evidence safety, argument structure, cross-artifact consistency, academic language, and submission readiness. Use for bounded draft review, revision, response preparation, or readiness checks; do not use to orchestrate full-paper production from raw sources.
---

# Manuscript Review

## Scope before procedure

For local wording or a requested consistency check, verify only the affected
passages and dependencies. Preserve locks and use the comparison step for
supported file edits. Do not require a whole-paper audit to improve one sentence.
For substantive scientific judgment apply the theory stage before inference,
then audit consequential claims. For submission readiness also check actual
journal requirements and the supplied files. Readiness grants no permission
to submit.

## Depth within the authorized scope

In research mode, compare the requested passages with the relevant supplied
evidence and check terminology, quantities and meaning. In strict review,
also trace each targeted statement or table item to an exact source location,
cross-check group, value, unit, sign and locks in both directions, and verify
any derived value by a second calculation where possible. For a disputed
inference check a competing explanation. State precisely which items could
not be verified. Never infer the authoritative value just from two conflicting
copies. If only one formula was requested, keep this work local to that formula.

## Procedure

1. Read `docs/rules/manuscript_writing_rules.md` and only the relevant scientific
   rule or project brief.
   Resolve shared paths with the bundled `scripts/resolve_workspace.py` using
   the supplied repository location or CODEX_RESEARCH_WORKSPACE_ROOT. Its output
   identifies missing dependencies explicitly; instructions are in the academic
   revision reference below.
2. Freeze the manuscript version, requested review scope, comparison artifacts,
   and whether replacement text is authorized.
   Record locked passages and the permitted depth of changes per editable part.
   Use existing authorization to proceed.
3. Check evidence classes, assumptions, uncertainty, sample size, causal
   strength, and separation of calculated from measured results.
4. Check the chain from research gap through method, result, interpretation,
   limitation, and contribution.
5. Compare text with figures, tables, captions, equations, symbols, units,
   citations, and supplements. Prioritize inconsistencies over style.
6. Check academic language, paragraph function, transitions, terminology,
   concision, placeholders, numbering, references, and required submission files.
   Apply the shared expression principles in the requested language. For wording
   changes, read [academic revision examples](references/academic_style_pass.md).
   After changing supported text, run the bundled comparison tool described
   there and review every changed block against the relevant evidence. Account
   for formats and objects outside its coverage in the normal artifact checks.
7. Report findings by severity with exact evidence. Supply directly usable
   replacement text only when requested. Keep evidence gaps for the author
   separate from reader-facing prose. A supported result can stand directly.

## Stop conditions

Pause affected edits when the authoritative draft is unclear, required
comparison artifacts are missing or rewriting would conceal unresolved
evidence. Route a consequential claim for audit and continue independent checks.

## Completion criterion

This skill is complete when:

1. requested checks are complete, with findings limited to the reviewed scope
2. material findings are prioritized and evidence-linked
3. cross-artifact discrepancies are resolved or listed
4. authorized replacement text preserves scientific meaning
5. remaining uncertainty and release blockers are explicit
