"""Stage, verify and switch a set of Skill copies. Python 3.9+, standard library."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import uuid
from contextlib import contextmanager

MARK = ".codex-research-workspace-managed"
OWNER = "codex-research-workspace"
LEGACY = "source=" + OWNER


def linked(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & 0x400)


def ordinary(path):
    if linked(path):
        raise ValueError("Link or reparse point in managed path: " + str(path))


def files(root, *, source=False, omit_marker=False, allow_links=False):
    """Complete snapshot including empty directories. Only direct discovery links may be opaque."""
    ordinary(root)
    result = {}
    for directory, subdirs, filenames in os.walk(root, onerror=raise_io):
        for name in list(subdirs) + filenames:
            path = Path(directory) / name
            key = path.relative_to(root).as_posix()
            if linked(path):
                if allow_links and "/" not in key and path.is_symlink():
                    result[key] = "link:" + os.readlink(path)
                    if name in subdirs:
                        subdirs.remove(name)
                    continue
                raise ValueError("Linked content is not a regular copy: " + key)
            if source and (name == "__pycache__" or name.endswith(".pyc")):
                if name in subdirs:
                    subdirs.remove(name)
                continue
            if name in subdirs:
                result[key + "/"] = "directory"
            elif not path.is_file():
                raise ValueError("Unexpected special file: " + key)
            elif not (omit_marker and key == MARK):
                result[key] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def raise_io(error):
    raise error


def fingerprint(path):
    if not path.exists():
        ordinary(path)
        return None
    if not path.is_dir():
        raise ValueError("Expected a directory at " + str(path))
    data = json.dumps(files(path, allow_links=True), sort_keys=True).encode()
    return hashlib.sha256(data).hexdigest()


def inventory(root, global_install):
    directory = root / "skills"
    if not directory.is_dir():
        raise ValueError("No canonical skills directory")
    result = {}
    for key in files(directory, source=True):
        if not key.endswith("/SKILL.md"):
            continue
        entry = directory / key
        text = entry.read_text(encoding="utf-8")
        match = re.match(r"---\nname:\s*([a-z0-9][a-z0-9-]*)\s*\n", text)
        if not match or entry.parent.name != match[1] or match[1] in result:
            raise ValueError("Invalid or duplicate canonical Skill: " + key)
        if (entry.parent / MARK).exists():
            raise ValueError("Managed marker inside canonical Skill")
        result[match[1]] = entry.parent
    if not result:
        raise ValueError("No canonical Skill sources")
    if global_install or (root / "AGENTS.md").is_file() and (directory / "router").exists():
        manifest = directory / "governance/skill-usage-report/references/inventory.json"
        names = json.loads(manifest.read_bytes())["local"]
        if not isinstance(names, list) or not names or sorted(result) != sorted(names):
            raise ValueError("Expected the complete registered Skill set")
        for name, folder in result.items():
            if not (folder / "agents/openai.yaml").is_file():
                raise ValueError("Missing interface for " + name)
    return result


def inspect(dest, sources, global_install=False):
    rows = []
    for name, src in sorted(sources.items()):
        target = dest / name
        wanted = files(src, source=True)
        state, action = "missing", "create"
        if linked(target):
            good = not global_install and target.is_symlink() and target.resolve() == src
            state, action = ("linked", "keep") if good else ("conflicting_link", "block")
        elif target.exists():
            state, action = "conflicting_or_stale", "block"
            if target.is_dir():
                current = files(target, omit_marker=True)
                mark = target / MARK
                if mark.is_file():
                    raw = mark.read_text(encoding="utf-8").strip()
                    if global_install and raw == LEGACY:
                        action = "migrate_legacy"
                    else:
                        stamp = json.loads(raw)
                        if (isinstance(stamp, dict) and stamp.get("owner") == OWNER
                                and stamp.get("name") == name and stamp.get("files") == current):
                            action = "update" if current != wanted else "keep"
                elif not global_install and current == wanted:
                    action = "keep_unmanaged"
                if current == wanted and action in {"keep", "keep_unmanaged"}:
                    state = "copy_matches"
        rows.append(dict(name=name, source=str(src), destination=str(target), state=state, action=action))
    if dest.is_dir():
        for extra in dest.iterdir():
            if extra.name not in sources:
                if extra.name.casefold() in {n.casefold() for n in sources}:
                    raise ValueError("Skill case collision")
                rows.append(dict(name=extra.name, destination=str(extra), state="unmanaged_extra", action="preserve"))
    return rows


def controlled_paths(dest, root):
    if not dest.is_absolute() or dest == dest.parent or dest.name in {".git", ".agents", ".codex", ".system"}:
        raise ValueError("Invalid destination")
    for part in [dest, *dest.parents]:
        ordinary(part)
    if (root.is_relative_to(dest) or dest.is_relative_to(root / "skills")
            or dest.is_relative_to(root / ".git") or (dest / ".git").exists()):
        raise ValueError("Destination overlaps repository or source")
    if dest.exists() and not dest.is_dir():
        raise ValueError("Destination is not a directory")
    history = dest.parent / ("." + dest.name + "-history")
    ordinary(history)
    return history


@contextmanager
def locked(history):
    history.mkdir(parents=True, exist_ok=True)
    lock = history / "writing.lock"
    try:
        handle = lock.open("xb")
    except FileExistsError as e:
        raise ValueError("Concurrent or interrupted update. Inspect the history before recovery.") from e
    try:
        with handle:
            handle.write(str(os.getpid()).encode())
        yield
    finally:
        lock.unlink()


def write_state(path, value):
    temporary = path.parent / (uuid.uuid4().hex + ".json")
    with temporary.open("x", encoding="utf-8") as stream:
        json.dump(value, stream)
    os.replace(temporary, path)


def populate(stage, dest, sources, rows, mode, expected):
    stage.mkdir()
    for row in rows:
        name = row["name"]
        target = stage / name
        prior = dest / name
        if row["action"] in {"preserve", "keep", "keep_unmanaged"}:
            if linked(prior):
                if row["state"] != "linked":
                    raise ValueError("Unmanaged links prevent a full copy switch")
                target.symlink_to(os.readlink(prior), target_is_directory=True)
            elif prior.is_dir():
                ordinary(prior)
                shutil.copytree(prior, target, symlinks=True)
                if files(target) != files(prior):
                    raise ValueError("Preserved copy differs: " + name)
            else:
                shutil.copy2(prior, target)
                if target.read_bytes() != prior.read_bytes():
                    raise ValueError("Preserved file differs: " + name)
            continue
        source = sources[name]
        if row["action"] == "create" and mode != "copy":
            try:
                target.symlink_to(os.path.relpath(source, dest), target_is_directory=True)
                continue
            except OSError:
                if mode == "symlink":
                    raise
        shutil.copytree(source, target, symlinks=True, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        if files(target) != expected[name]:
            raise ValueError("Staged file list or hashes differ: " + name)
        stamp = dict(owner=OWNER, name=name, files=expected[name])
        (target / MARK).write_text(json.dumps(stamp, sort_keys=True), encoding="utf-8")


def switch(dest, stage, history, original, intended, check):
    """Two same-volume renames. Keep the old tree and recover on a failed publish or check."""
    if fingerprint(dest) != original or fingerprint(stage) != intended:
        raise ValueError("Concurrent change before switch")
    token = uuid.uuid4().hex
    backup = history / token
    current = history / "last.json"
    ordinary(current)
    moved = published = False
    try:
        if original is not None:
            dest.rename(backup)
            moved = True
        stage.rename(dest)
        published = True
        if fingerprint(dest) != intended or (moved and fingerprint(backup) != original):
            raise ValueError("Post-switch full snapshot mismatch")
        check()
        write_state(current, dict(token=token, before=original, after=intended))
    except BaseException:
        if published:
            dest.rename(stage)
        if moved:
            backup.rename(dest)
        if fingerprint(dest) != original:
            raise RuntimeError("Recovery requires inspection of " + str(history))
        raise
    return token if moved else None


def rollback(dest, history):
    current = history / "last.json"
    ordinary(current)
    state = json.loads(current.read_bytes())
    token = state["token"]
    if not re.fullmatch(r"[0-9a-f]{32}", token) or not state["before"]:
        raise ValueError("There is no preceding installation")
    backup = history / token
    if fingerprint(backup) != state["before"] or fingerprint(dest) != state["after"]:
        raise ValueError("Live or backup tree changed. Rollback refused.")
    switch(dest, backup, history, state["after"], state["before"], lambda: None)
    return {"operation": "rollback", "restored": True, "verified": True}


def deploy(root, dest, operation, mode="copy", global_install=False):
    root = Path(root).resolve()
    dest = Path(os.path.abspath(dest))
    history = controlled_paths(dest, root)
    if operation == "rollback":
        if not history.exists():
            raise ValueError("No backup for destination")
        with locked(history):
            return rollback(dest, history)
    src = inventory(root, global_install)
    expected = {n: files(p, source=True) for n, p in src.items()}
    original = fingerprint(dest)
    rows = inspect(dest, src, global_install)
    complete = all(r["state"] in {"copy_matches", "linked", "unmanaged_extra"} for r in rows)
    blocked = any(r["action"] == "block" for r in rows)
    if operation == "apply":
        blocked |= any(r["action"] != "create" and r["state"] == "conflicting_or_stale" for r in rows)
    result = dict(root=str(root), entries=rows, complete=complete, applied=False, blocked=blocked,
                  operation=operation)
    if operation in {"check", "preview", "update-preview"} or complete or blocked:
        return result
    if operation not in {"apply", "update-managed"}:
        raise ValueError("Invalid operation")
    with locked(history):
        stage = history / ("stage-" + uuid.uuid4().hex)
        # Failed staging is isolated from discovery and kept for diagnosis.
        populate(stage, dest, src, rows, mode, expected)
        intended = fingerprint(stage)

        def verify():
            if {n: files(p, source=True) for n, p in src.items()} != expected:
                raise ValueError("Source changed during installation")
            live = inspect(dest, src, global_install)
            if any(row["state"] not in {"linked", "copy_matches", "unmanaged_extra"} for row in live):
                raise ValueError("Installed Skill set failed verification")
            result.update(entries=live, complete=True, applied=True)
        result["backup"] = switch(dest, stage, history, original, intended, verify)
    return result
