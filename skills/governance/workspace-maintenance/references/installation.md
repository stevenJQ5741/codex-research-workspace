# Installation, synchronization and recovery

Compare the canonical inventory in the checkout's skill-usage-report with
the installed user and project entries. Inspect the resolved source paths
and whole-file hashes. In the checkout consult docs/rules/skill_discovery.md.

- Preview user deployment with scripts/install_skills.ps1 -UpdatePreview.
  Supply -PythonExe and -DestinationRoot explicitly when needed. Check old
  copies and user rules before migration. Back up and verify them. Run the
  same command without -UpdatePreview only for an authorized install.
- Use scripts/sync_project_skills.py --check for project entries, --apply for
  missing entries and --update-preview before --update-managed. Keep local
  changes. Never convert an unmarked conflicting copy into a managed one.
- On another computer verify the remote default and checkout first. Keep
  local paths local. Merge global preferences without replacing personal rules.
- For rollback verify live and previous snapshots and the requested scope.
  Use -Rollback for user Skills or --rollback for project copies. Global
  AGENTS.md is separate. Recover it only after checking later local edits.
- Compare all registered names, contents, and untouched system Skills.
  Check discovery from outside the repository using a fresh host where
  available. A matching file count alone cannot demonstrate model selection.
