"""Exercise the publisher without contacting GitHub or changing local branches."""
import contextlib
import importlib.util
import io
from pathlib import Path
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/publish_default_branch.py"
spec = importlib.util.spec_from_file_location("publisher", SCRIPT)
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)

OLD = "agent/20261101-1530-prior"
STAGE = "agent/staging-research-workflow-v0.3.3"
FINAL = "agent/20261213-0002-research-workflow-v0.3.3"
BASE = "a" * 40
HEAD = "b" * 40
URL = "https://github.com/example/repo.git"


class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.branch = STAGE
        self.default = OLD
        self.refs = {OLD: BASE}
        self.actions = []
        self.dirty = self.diverged = self.advance = self.refuse = False
        self.activity = [dict(activity_type="branch_creation", timestamp="2026-12-11T02:00:00Z"),
                         dict(ref="refs/heads/" + STAGE, before=BASE, after=HEAD,
                              activity_type="push", timestamp="2026-12-12T15:02:38Z")]

    def git(self, *args):
        op = args[0]
        if op == "status":
            return " M draft" if self.dirty else ""
        if op == "symbolic-ref":
            if "--short" in args:
                return self.branch
            if len(args) == 3:
                self.actions.append("tracking")
                self.tracking = args[2]
            return self.tracking
        if op == "rev-parse":
            return HEAD
        if op == "remote":
            return URL
        if op == "merge-base":
            return "c" * 40 if self.diverged else BASE
        if op == "ls-remote":
            return "\n".join(v + "\trefs/heads/" + k for k, v in self.refs.items())
        if op == "push":
            self.assertEqual(args, ("push", URL, HEAD + ":refs/heads/" + STAGE))
            self.assertEqual(self.refs[STAGE], BASE)
            self.actions.append("push")
            self.refs[STAGE] = HEAD
            if self.advance:
                self.refs[OLD] = "c" * 40
            return ""
        if op == "branch":
            if args[1] == "-m":
                self.branch = args[2]
            return ""
        if op == "fetch":
            return ""
        self.fail(args)

    def api(self, path, method="GET", **fields):
        if method == "POST" and path.endswith("/git/refs"):
            self.assertNotIn(STAGE, self.refs)
            self.assertEqual(fields, dict(ref="refs/heads/" + STAGE, sha=BASE))
            self.actions.append("reserve")
            self.refs[STAGE] = BASE
            return {}
        if method == "POST" and path.endswith("/branches/agent%2Fstaging-research-workflow-v0.3.3/rename"):
            self.assertEqual(fields["new_name"], FINAL)
            self.actions.append("rename")
            self.refs[FINAL] = self.refs.pop(STAGE)
            return {"name": FINAL, "commit": {"sha": self.refs[FINAL]}}
        if method == "PATCH":
            self.actions.append("promote")
            if not self.refuse:
                self.default = fields["default_branch"]
            return {}
        if path == "repos/example/repo":
            return {"full_name": "example/repo", "default_branch": self.default}
        if "/activity?" in path:
            return self.activity
        if "/events?" in path:
            return []
        if "/commits/" in path:
            return {"sha": HEAD}
        self.fail(path)

    def execute(self, **options):
        with contextlib.redirect_stdout(io.StringIO()):
            p.publish(self.git, self.api, retries=1, **options)

    def test_preview_does_not_change_remote(self):
        self.execute()
        self.assertEqual(self.actions, [])

    def test_new_branch_is_pushed_and_promoted(self):
        self.execute(apply=True)
        self.assertEqual(self.refs, {OLD: BASE, FINAL: HEAD})
        self.assertEqual(self.actions, ["reserve", "push", "rename", "promote", "tracking"])
        self.assertEqual(self.default, self.branch)
        self.assertEqual(self.tracking, "refs/remotes/origin/" + FINAL)

    def test_dirty_and_unrelated_histories_stop_before_push(self):
        for flag in ["dirty", "diverged"]:
            setattr(self, flag, True)
            with self.assertRaises(RuntimeError):
                self.execute(apply=True)
            setattr(self, flag, False)
        self.assertEqual(self.actions, [])

    def test_default_advancing_after_push_prevents_promotion(self):
        self.advance = True
        with self.assertRaisesRegex(RuntimeError, "advanced"):
            self.execute(apply=True)
        self.assertEqual(self.actions, ["reserve", "push"])

    def test_reject_default_historical_and_malformed_names(self):
        for self.branch in [OLD, "main", "agent/staging-a..b", "agent/staging-v 3", "agent/20260505-1356-abc"]:
            with self.assertRaises(RuntimeError):
                self.execute(apply=True)
        self.branch = self.default = STAGE
        with self.assertRaises(RuntimeError):
            self.execute(apply=True)
        self.assertEqual(self.actions, [])

    def test_remote_staging_collision(self):
        self.refs[STAGE] = BASE
        with self.assertRaises(RuntimeError):
            self.execute(apply=True)
        self.assertEqual(self.actions, [])

    def test_release_name_collision(self):
        self.refs[FINAL] = BASE
        with self.assertRaisesRegex(RuntimeError, "collision"):
            self.execute(apply=True)
        self.assertEqual(self.refs[FINAL], BASE)
        self.assertEqual(self.default, OLD)

    def test_no_event_no_local_time_and_resume_without_second_push(self):
        event = self.activity.pop()
        with self.assertRaisesRegex(RuntimeError, "push time"):
            self.execute(apply=True)
        self.assertEqual(self.refs, {OLD: BASE, STAGE: HEAD})
        self.activity.append(event)
        self.execute(apply=True, resume=True)
        self.assertEqual(self.actions.count("push"), 1)
        self.assertEqual(self.default, FINAL)

    def test_incomplete_promotion_is_not_success(self):
        self.refuse = True
        with self.assertRaisesRegex(RuntimeError, "verification failed"):
            self.execute(apply=True)
        self.assertEqual(self.default, OLD)
        self.assertNotIn("tracking", self.actions)

    def test_server_push_in_jst_and_reject_conflicts(self):
        ref = "refs/heads/" + STAGE
        event = dict(type="PushEvent", created_at="2026-12-31T15:59:58Z",
                     payload=dict(before=BASE, head=HEAD, ref=ref))
        self.assertEqual(p.pushed_at([event], [], ref, BASE, HEAD).isoformat(),
                         "2027-01-01T00:59:58+09:00")
        with self.assertRaisesRegex(RuntimeError, "Conflicting"):
            p.pushed_at([event], self.activity, ref, BASE, HEAD)
        for k in ["ref", "before", "after", "activity_type"]:
            row = dict(self.activity[1], **{k: "unrelated"})
            self.assertIsNone(p.pushed_at([], [row], ref, BASE, HEAD))

    def test_staging_resume_wrong_hash(self):
        self.refs[STAGE] = BASE
        with self.assertRaises(RuntimeError):
            self.execute(apply=True, resume=True)
        self.assertEqual(self.actions, [])


if __name__ == "__main__":
    unittest.main()
