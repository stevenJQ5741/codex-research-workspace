# Workflow Governance Rules

## Purpose

Keep repository context, Skills, validation, and installation predictable without
duplicating active policy.

## Context loading

1. Start with `AGENTS.md`. Read the matrix for selection and the plan for
   continuation. Read both for repository maintenance.
2. Load only files required by the current task.
3. Prefer current sources and durable decisions over historical summaries.
4. Use targeted search before opening broad folders or large artifacts.
5. Do not repeat full rules in responses or session summaries.

For routine execution feedback, report the result, decisive issue, and artifact
location with enough detail for the requested decision. Preserve scientific
conditions, uncertainty, exceptions, and evidence locations. Follow requested
report depth. Reuse a verified script where it fits the current inputs.

Known-format run logs may be read through a deterministic summary with source
locations after the full output is saved. For unittest output, the repository
helper is `scripts/utils/summarize_run_output.py`. Check its status and coverage;
read the original when the summary is incomplete or diagnosis needs context.
For test acceptance, provide the required minimum via --min-tests. A zero-test
success is reported as insufficient_tests; skipped tests are reported separately
as passed_with_skips. Use the preview's versioned policy to check expected test
modules when validating a distributed version.
Keep the original user request for theory-intent binding, and use original
scientific data and source passages for evidence-dependent decisions.

Shared repository resources use an explicit repository argument, otherwise the
CODEX_RESEARCH_WORKSPACE_ROOT environment variable. The standalone resolver in
`skills/research/manuscript-review/scripts/resolve_workspace.py` also detects its
own repository ancestors when unconfigured. Installed manuscript Skills carry
that resolver. An invalid configured root is reported, with no silent fallback
to another checkout. Read the returned resource paths before using shared rules
or log tools from another project. Set environment values only within the scope
authorized by the current task.

## Content boundaries

- Keep root guidance compact and index-like.
- Keep repeatable procedures in Skills.
- Keep reusable professional rules in `docs/rules/`.
- Keep project facts, files, parameters, and event details in
  `docs/project_briefs/`.
- Keep canonical terms in `docs/shared_language/CONTEXT.md`.
- Keep hard-to-reverse decisions in `docs/adr/`.
- Keep historical evidence in `notes/`; do not treat it as active policy.

## Skill design

Each Skill must contain:

1. frontmatter with `name` and a precise trigger description
2. operational steps
3. explicit stop conditions
4. an observable `Completion criterion`
5. `agents/openai.yaml` with current interface metadata and
   `allow_implicit_invocation: true`

Follow ADR 0005 as amended by ADR 0006. Use at most one primary and two
supporting Skills per active stage. Ordinary questions need no specialist.
Finish every task with the short actual-use record. Reporting and routing occur
outside the specialist budget. Keep each part's evidence and edit permissions
separate. Discovery gives no authority for destructive, external, sensitive,
commit, push or remote branch actions.

## Validation and installation

After a material Skill change:

1. run the official validator on every Skill
2. parse every `agents/openai.yaml`
3. check completion criteria and TODO placeholders
4. parse bundled PowerShell and Python scripts
5. run relevant script smoke tests
6. install to an isolated directory and verify SHA-256 parity
7. run `git diff --check`

Repository Skills are not discoverable merely because they exist in Git. Install
managed copies with `scripts/install_skills.ps1`; never replace an unmarked
personal Skill.

## Branch maintenance

- Treat `docs/adr/0004-maintenance-boundaries-and-branch-retention.md` as the
  authoritative policy.
- Generate the half-year table with
  `scripts/branch_pruning_dry_run.ps1`; missing activity attestation is a
  protection condition, not evidence of inactivity.
- Keep dry-run generation, remote deletion approval, deletion, and post-delete
  verification as distinct steps.
- Validate before rolling-default publication, preserve the previous default,
  and update `origin/HEAD` after promotion.

## Stop conditions

Stop and resolve the issue before release when:

- an active document conflicts with an accepted ADR
- a universal Skill contains project-specific identifiers or parameters
- two active files claim authority for the same policy
- validation depends on a missing tool or unrecorded exception
- a destructive or remote action lacks explicit authorization
