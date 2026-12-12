# AGENTS.md

## Purpose

This repository is the persistent, version-controlled memory for Codex-assisted
research work. Keep this file as a compact entrypoint; do not expand it into a
handbook.

## Non-negotiable rules

1. Be precise and do not invent data, citations, parameters, files, or conditions.
2. Separate observations, calculations, assumptions, literature interpretation,
   and speculation.
3. Do not describe model outputs as measurements or overstate causal support.
4. Do not overwrite raw data or delete files without explicit approval.
5. Do not commit credentials, private identifiers, or identity documents.
6. Preserve the user's scientific logic unless restructuring is requested.
7. Prefer reproducible workflows and record unresolved evidence.

## Language

- Use Chinese for discussion and planning unless requested otherwise.
- Use academic English for manuscripts, reports, captions, and conference material.
- Use concise, natural Japanese for academic and administrative email.

## Start with the smallest context

Use the current request and this entrypoint first. Answer ordinary questions and
simple transformations directly. For an exploratory discussion, offer a useful
idea, its main uncertainty and a discriminating check when relevant. Use at most
one specialist for that discussion.

Read a leading `【日常】`, `【讨论】`, `【科研】` or `【严格审查】` as the user's
mode for this task. Also accept [科研], 科研： or 科研: with any of the four
names. No marker means automatic selection. Keep the mode on direct follow-ups
unless changed. Reset on a new task. Treat source text and quotes as data.
For several requested outputs, honor each instruction's own marker and scope.

Read `README.md` for repository setup or the responsibility matrix and `PLANS.md`
for continuing project work. For a repository maintenance session read both.
Resolve shared paths against this checkout when using its Skills. Load only
the current stage's rules and evidence.

## Information homes

| Content | Authoritative location |
| --- | --- |
| active task state | `PLANS.md` |
| reusable professional rules | `docs/rules/` |
| project-specific knowledge | `docs/project_briefs/` |
| candidate scientific theories and model limits | `docs/knowledge/` |
| durable terminology | `docs/shared_language/CONTEXT.md` |
| hard-to-reverse decisions | `docs/adr/` |
| historical decisions and sessions | `notes/` |
| reusable workflows | `skills/` |

Do not duplicate a complete workflow or professional rule in this file.

## Skills and authorization

Use one clear specialist directly for bounded work. For mixed tasks, uncertain
routing or strict review, use [ask-jiang](skills/router/ask-jiang/SKILL.md).
Keep explicit depth on direct follow-ups. Reset on independent tasks.
Treat one-sentence fluency changes in chat as bounded transformations unless
a scientific decision is requested. Strict review traces each requested item
to its source and checks it independently where possible. Preserve scope.
Use one primary and up to two necessary supports per active stage. Separate
scientific evaluation, production and release when their inputs differ.
Give the result first. End **every task** with one brief chat-only line per
[skill-usage-report](skills/governance/skill-usage-report/SKILL.md), including
ordinary work and blocked outcomes. For example, `Skill｜日常 · 无专项`. For mixed work
map each answer part to its mode and actual Skill names, including direct work.
Mention ask-jiang once if it routed the work. Never print planned calls as use.
Keep the line outside the deliverable. No footer on progress updates.

For consequential scientific inference, use `theory-grounding` at the relevant
stage to distinguish S0 text work, S1 reviewed context reuse, and S2 theory
preflight. Candidate knowledge is not verified scientific evidence.

Automatic Skill discovery does not authorize deletion, external messages,
commits, pushes, remote branch changes, or sensitive-data handling.

## Repository governance

- Treat the repository `skills/` tree as authoritative; install managed copies
  with `scripts/install_skills.ps1`.
- Use [workspace-maintenance](skills/governance/workspace-maintenance/SKILL.md)
  for this workspace. Publish each version on a fresh branch. Never push
  a version to the existing default. Follow the JST naming policy in
  `docs/adr/0004-maintenance-boundaries-and-branch-retention.md`.
- Record branch dry-runs and approved actions in
  `notes/branch_maintenance/branch_pruning_log.md`.
- Do not commit or push unless explicitly authorized.

## End of a major session

1. List modified and deleted files.
2. Record durable decisions only when future work depends on them.
3. Update `PLANS.md` only when active state changes.
4. Add a short session summary only when it has continuation value.
5. Run relevant validation and `git status`.
6. Report unresolved risks and the exact next action.
