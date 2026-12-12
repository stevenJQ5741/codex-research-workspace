#!/usr/bin/env python3
"""Publish one reviewed version under the JST time of its first GitHub push.

Without --apply, validate and print a plan only. This tool never commits, force
pushes, deletes branches, changes credentials, or changes global proxy settings.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from datetime import datetime, timedelta, timezone
from urllib.parse import quote
import time


def proxy_environment():
    env = os.environ.copy()
    if sys.platform != "win32" or env.get("HTTPS_PROXY") or env.get("https_proxy"):
        return env
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Internet Settings") as key:
            enabled = winreg.QueryValueEx(key, "ProxyEnable")[0]
            server = winreg.QueryValueEx(key, "ProxyServer")[0]
        if enabled and re.fullmatch(r"(?:127\.0\.0\.1|localhost):[0-9]{1,5}", server):
            env["HTTPS_PROXY"] = "http://" + server
            env.setdefault("HTTP_PROXY", "http://" + server)
    except (OSError, ImportError):
        pass
    return env


def run(command, root, env, check=True):
    result = subprocess.run(command, cwd=root, env=env, text=True,
                            encoding="utf-8", errors="replace",
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    if check and result.returncode:
        raise RuntimeError(f"{command[0]} failed (exit {result.returncode}): {result.stderr.strip()}")
    return result.stdout.strip() if check else result


JST = timezone(timedelta(hours=9))
STAGING = re.compile(r"agent/staging-([a-z0-9]+(?:[.-][a-z0-9]+)*)")


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def pushed_at(events, activities, ref, base, head):
    """Match the push itself. A ref creation, commit date or unrelated push is insufficient."""
    dates = []
    for e in events:
        if e.get("type") != "PushEvent":
            continue
        p = e.get("payload", {})
        if p.get("ref") == ref and p.get("before") == base and p.get("head") == head:
            dates.append(e["created_at"])
    for a in activities:
        if (a.get("activity_type") == "push" and a.get("ref") == ref
                and a.get("before") == base and a.get("after") == head):
            dates.append(a["timestamp"])
    if not dates:
        return None
    parsed = [datetime.fromisoformat(d.replace("Z", "+00:00")) for d in dates]
    require(all(t.tzinfo for t in parsed), "GitHub push time lacks a time zone.")
    require(len({t.astimezone(JST).strftime("%Y%m%d-%H%M") for t in parsed}) == 1,
            "Conflicting GitHub push times. Inspect staging without promotion.")
    return min(parsed).astimezone(JST)


def publish(git, api, *, apply=False, resume=False, retries=6):
    """Use a newly reserved ref. No overwrite, force push, ref deletion or local-time fallback."""
    require(not git("status", "--porcelain", "--untracked-files=normal"), "Dirty working tree.")
    stage = git("symbolic-ref", "--quiet", "--short", "HEAD")
    match = STAGING.fullmatch(stage)
    require(match and len(stage) <= 120, "Use a fresh agent/staging-<topic> branch.")
    topic = match[1]
    sha = git("rev-parse", "--verify", "HEAD")
    url = git("remote", "get-url", "origin")
    require(url == git("remote", "get-url", "--push", "origin"), "Unexpected push destination.")
    remote = re.fullmatch(r"(?:https://github\.com/|git@github\.com:)([\w.-]+/[\w.-]+?)(?:\.git)?", url)
    require(remote, "Expected a GitHub origin without embedded credentials.")
    path = "repos/" + remote[1]
    info = api(path)
    require(info["full_name"].lower() == remote[1].lower(), "Repository mismatch.")
    old = info["default_branch"]
    require(old and stage != old, "Cannot publish onto the default branch.")
    ref = "refs/heads/" + stage

    def heads():
        return {r.removeprefix("refs/heads/"): h for h, r in
                (line.split("\t") for line in git("ls-remote", "--heads", "origin").splitlines())}

    before = heads()
    base = before.get(old)
    require(base and base != sha and git("merge-base", base, sha) == base,
            "Release must contain the current default and a new commit.")
    if resume:
        require(before.get(stage) == sha, "Only resume the matching staged release.")
    else:
        require(stage not in before, "Remote branch already exists. Inspect before resuming.")
    print(json.dumps(dict(repository=remote[1], staging=stage, previous=old, base=base,
                          release=sha, apply=apply, resume=resume)), flush=True)
    if not apply:
        return

    def verify_base(snapshot):
        require(snapshot.get(old) == base and api(path)["default_branch"] == old,
                "Original default advanced or changed. Stop and inspect.")
        require(git("rev-parse", "--verify", "HEAD") == sha and
                git("symbolic-ref", "--quiet", "--short", "HEAD") == stage,
                "Local branch or commit changed.")

    if not resume:
        verify_base(heads())
        # Create-only API refuses a name taken since preflight. The following
        # ordinary push generates a distinct server push event for this version.
        api(path + "/git/refs", "POST", ref=ref, sha=base)
        print("Reserved", ref, base, flush=True)
        now = heads()
        verify_base(now)
        require(now.get(stage) == base, "Staging changed before push.")
        git("push", url, sha + ":" + ref)
        print("Pushed", ref, sha, flush=True)
    now = heads()
    verify_base(now)
    require(now.get(stage) == sha, "Staging tip differs from the release.")
    for attempt in range(retries):
        stamp = pushed_at(api(path + "/events?per_page=100"),
                          api(path + "/activity?per_page=100"), ref, base, sha)
        if stamp is not None:
            break
        if attempt + 1 < retries:
            time.sleep(3)
    require(stamp, "No verified GitHub push time. Keep staging. Check --resume later.")
    final = "agent/" + stamp.strftime("%Y%m%d-%H%M") + "-" + topic
    print("Verified GitHub push JST", stamp.isoformat(), "target", final, flush=True)
    now = heads()
    verify_base(now)
    require(now.get(stage) == sha and final not in now and not git("branch", "--list", final),
            "Branch name collision or staged tip changed.")
    renamed = api(path + "/branches/" + quote(stage, safe="") + "/rename", "POST", new_name=final)
    require(renamed["name"] == final and renamed["commit"]["sha"] == sha, "Rename mismatch.")
    print("Renamed", final, flush=True)
    for attempt in range(retries):
        now = heads()
        if now.get(final) == sha and stage not in now:
            break
        time.sleep(2)
    verify_base(now)
    require(now.get(final) == sha and stage not in now, "Renamed branch unverified.")
    require(api(path + "/commits/" + sha)["sha"] == sha, "Published commit unavailable.")
    verify_base(heads())
    api(path, "PATCH", default_branch=final)
    post = heads()
    require(api(path)["default_branch"] == final and post.get(old) == base
            and post.get(final) == sha, "Post-publication verification failed.")
    print("Remote default verified", final, sha, flush=True)
    git("fetch", "origin", "refs/heads/" + final + ":refs/remotes/origin/" + final)
    require(git("rev-parse", "--verify", "HEAD") == sha and
            git("symbolic-ref", "--quiet", "--short", "HEAD") == stage,
            "Local branch moved. Repair tracking separately.")
    git("branch", "-m", final)
    git("branch", "--set-upstream-to=origin/" + final, final)
    git("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/" + final)
    require(git("rev-parse", "--verify", "origin/HEAD") == sha and
            git("symbolic-ref", "refs/remotes/origin/HEAD") == "refs/remotes/origin/" + final,
            "Local origin/HEAD verification failed.")
    print(json.dumps(dict(branch=final, previous=old, previous_commit=base,
                          commit=sha, push_jst=stamp.isoformat(), verified=True)), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--apply", action="store_true", help="Publish the reviewed staging branch")
    parser.add_argument("--resume", action="store_true", help="Inspect an already pushed staging tip")
    args = parser.parse_args()
    env = dict(proxy_environment(), GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1")
    root = args.root.resolve()

    def git(*cmd):
        return run(["git", *cmd], root, env)

    def api(path, method="GET", **fields):
        cmd = ["gh", "api", "--method", method, path]
        for k, v in fields.items():
            cmd.extend(["-f", k + "=" + v])
        return json.loads(run(cmd, root, env))

    publish(git, api, apply=args.apply, resume=args.resume)


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
        print("Publication stopped. Verify last confirmed state before retrying.", exc, file=sys.stderr)
        sys.exit(1)
