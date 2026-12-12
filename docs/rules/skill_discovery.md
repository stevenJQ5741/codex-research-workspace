# Project-local skill discovery

`skills/` is the only authoritative tree. `.agents/skills/` is a generated local
discovery surface and is ignored by Git; do not put an authoritative new Skill
there. User-level managed installation remains available through
`scripts/install_skills.ps1`; installing global and project-local copies with the
same names may cause duplicate selector entries. Restart or open a new session
if a changed skill is not discovered.

From the repository root:

```powershell
python scripts/sync_project_skills.py
python scripts/sync_project_skills.py --apply
python scripts/sync_project_skills.py --check
```

Use a working Python 3.9+ interpreter; replace `python` with its absolute path
when the Windows `python.exe` alias is unavailable. The helper uses only the
standard library and does not install packages or contact a network service.

The first command is a read-only preview. The second creates only missing
entries. Existing correct links and byte-identical copies are retained. Use
`--mode copy` for managed copies. Auto mode attempts a relative link, then
falls back to copying. Links already track the source. Use a fresh project
for a clean installation if source identity or an old copy is ambiguous.

## Updating copies

Run `python -B scripts/sync_project_skills.py --update-preview` before an
authorized `--update-managed`. The preview labels unchanged entries, missing
ones, safe updates and blocked collisions. A non-matching copy without a
management stamp, a local edit to a managed copy or a conflicting link blocks
the entire switch. Pre-V0.3.2 project copies are unmarked. Preserve them.
Do not invent a management stamp to force an update. An unchanged unmarked
project copy stays unmanaged. Use `--check` to check current source parity.

For user-level deployment `scripts/install_skills.ps1` accepts
`-DestinationRoot`, `-PythonExe`, `-UpdatePreview`, `-WhatIf` and `-Rollback`.
Its default action is an actual installation, and its default destination
is the user Skill directory. Prefer a separate explicit test destination.
The old global source-only marker has no historic hash. The preview flags
such entries as migrate_legacy. Compare local edits before migration.
Unmarked global collisions block deployment. The full global inventory must
match every local name in the versioned Skill inventory. Both entrypoints require Python 3.9+.

## Switching and recovery

The helper stages all entries on the destination volume and compares complete
file lists and SHA-256 digests. An unrelated ordinary directory is copied
unchanged as part of the snapshot. Unmanaged links, nested reparse points and
overlapping paths block a copy switch. Reserve space for the full tree and
protect the sibling history as local data. Avoid concurrent edits. Filesystem
metadata and custom ACL parity are not certified. A deployment lock serializes
cooperating writers.

The switch uses two directory renames. Readers may briefly see no directory.
A failed publish or post-check attempts restoration and verifies the original
tree. This does not guarantee crash atomicity. No old version is deleted.
For an existing installation the preceding snapshot remains in the sibling
`.<destination-name>-history` directory. `--rollback` or `-Rollback` checks
both snapshot digests and switches them back. A successful rollback restores
the previous installed bytes, which can differ from the current canonical
source. An initial install with no predecessor has nothing to restore.
For an interrupted process or a blocked recovery, stop writers and inspect the
lock, history and live tree before any repair. Never remove a lock blindly.
After a verified update open a new session for discovery. File checks alone
cannot demonstrate the host's selection or a second computer's behavior.
