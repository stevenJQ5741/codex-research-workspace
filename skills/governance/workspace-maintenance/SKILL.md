---
name: workspace-maintenance
description: Maintain the Codex research workspace. Use for checking installed research Skills, synchronizing or rolling them back, and publishing or auditing this workspace's GitHub versions. Exclude ordinary research requests, manuscript submission, unrelated repositories and Office export.
---

# Research workspace maintenance

Resolve the selected research checkout and its origin. For global copies use
the configured research workspace root. Keep private inputs and local
preferences out of the public tree. Check the applicable operation below.
An inventory question is read-only. User authorization for one operation does
not imply permission for other remote changes, deletion or external messages.

- For Skill discovery, update, backup or recovery, follow [installation](references/installation.md).
- For an authorized version upload, follow [publication](references/publication.md)
  and the checkout's ADR 0004. Each version needs its own branch even for
  small updates. Keep the former default at its original commit.
- For branch audits, inspect the current default, its predecessor, active
  branches, open PRs and snapshot coverage. Use the repository's half-year
  dry run only when requested. Never prune during publication.

Keep the user-confirmed publication policy, raw data protections and brief
chat receipts intact during maintenance. Changes to those decisions require
the user's explicit direction. Test code changes against those constraints.
Report install parity, actual discovery and behavioral evaluation separately.

## Stop conditions

Stop the affected mutation on ambiguous destination, unreviewed changes,
unverified event time, conflicting ref or missing authorization. Preserve the
current state and report any completed step before retrying. Do not force
push, silently reuse a published branch or assume an upload succeeded.

## Completion criterion

Give the requested result and evidence. For a release verify the new branch,
commit, prior tip, GitHub default and local origin/HEAD. For installation
verify files and report what the host actually enumerated when available.
Keep the short use record outside deliverables.
