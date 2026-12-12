# Publishing a version

From the canonical checkout read ADR 0004 and verify the intended remote,
clean baseline and authorization. Create a fresh local branch from the
current remote default before committing reviewed paths. Use
`git switch --no-track -c agent/staging-<topic> origin/HEAD` only after
confirming that origin/HEAD and the remote default have the same commit.
Keep the topic lower-case, for example `research-workflow-v0.3.3`.
Run tests, check the staged paths for private data and obtain a clean,
validated commit before publication.

Run `python -B scripts/publish_default_branch.py` for read-only preflight.
For an authorized upload, run the same command with `--apply`. The helper
reserves a fresh staging ref at the previous tip, pushes the release there,
and matches GitHub's first push by ref, before and after hashes. An activity
record with type push provides server time when the Events feed is delayed.
Use JST (UTC+09:00) and `agent/YYYYMMDD-HHmm-topic`. Local clock,
commit dates and branch creation times are unsuitable.

If event evidence is delayed after the push, inspect the staging ref, parent
and tip. Use `--resume` to preview and `--resume --apply` to finish only that
same verified push. Never retry by pushing another commit. After a rename
inspect the actual refs and default before recovery. If promotion succeeded
but local tracking failed, repair only local tracking. Retain the previous
version and never overwrite a name collision. Do not mark a partial
publication complete.
