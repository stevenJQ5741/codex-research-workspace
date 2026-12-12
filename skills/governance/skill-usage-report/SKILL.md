---
name: skill-usage-report
description: End every task with a short chat-only record of the effective mode and actual Skills, including direct answers, mixed work and incomplete outcomes. Give an expanded audit only when asked.
---

# Skill usage record

Apply the compact rule even on a simple answer. The project entrypoint carries
the short form. No extra script or specialist is needed for routine replies.

## Procedure

1. Use one final line after the result. Use the four mode names 日常, 讨论, 科研,
   严格审查. Name actual contributing Skills in order. Use 无专项 for direct
   work. The heading represents this reporting function. Do not recursively
   list the reporter. Name ask-jiang once at the end only if it routed work.
2. For several distinct answers, label each by subject or section number, even
   when two modes match. Preserve answer order. Include direct sections. Group
   only sections with the same effective mode and contributors when the mapping
   stays clear. Use the actual depth after any local escalation.
3. A Skill counts if its instructions affected a decision, execution or check.
   Exclude merely seen, planned, unavailable or unattempted calls. If a check
   was blocked, mark that part 未完成 and give the material gap in the answer.
   For unknown use say 未核实. Add details only on request.
4. Keep the line outside manuscript text, translations, email, code, files and
   copy-ready blocks. No per-step receipts. Honor an explicit user override or
   exact output contract. If chat must contain only machine-readable output,
   never inject a footer into that payload.

For direct work use `Skill｜日常 · 无专项`.

For mixed work use `Skill｜译文（日常）无专项｜核对（科研）manuscript-review｜路由 ask-jiang`.

For complex mappings, [format_receipt.py](scripts/format_receipt.py) optionally
formats a confirmed record from UTF-8 JSON on stdin. The following sample
covers two answer parts.

```json
{"status":"actual_use","routed":true,"parts":[
  {"label":"译文","mode":"daily","used":[]},
  {"label":"核对","mode":"research","used":["manuscript-review"]}
]}
```

Use null for unknown Skill use and `"incomplete": true` for an unfinished part.
A missing list is an error. The formatter rejects planner output. It cannot
observe the host or prove that the supplied facts are true.

## Verification level

Check actual names against [the inventory](references/inventory.json).
The formatter rejects unknown names by default. Use `--external NAME` only
for an additional verified external Skill in this invocation. Never register
a guessed name to silence a mismatch. Registration cannot establish execution.
Keep the usual one line. When a detailed audit is requested, distinguish
applied instructions from actually run checks, their contribution and outcome.
Do not infer script execution from a rule, plan, registry or exit code alone.

For `--detailed`, an optional `evidence` list inside each part can contain
entries of the following form.

```json
{"skill":"manuscript-review","kind":"program","contribution":"check_revision.py compared two texts and returned review_required","status":"done"}
```

Use kind `rule` for guidance actually applied and `program` for executed
code. Use `done`, `partial` or `failed` for the recorded operation. Include
`incomplete` on unresolved parts. Missing detail is unverified. An executed
comparison does not establish scientific equivalence.

## Stop conditions

Do not convert a plan to a receipt. Do not invent a Skill, omit a direct part,
or claim success when only a plan or an incomplete check exists.

## Completion criterion

One concise chat record identifies actual usage by answer part or clearly notes
missing evidence. No deliverable is altered by the receipt.
