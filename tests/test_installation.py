"""Exercise installation on synthetic local directories only."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import managed_skill_set as m
sys.path.pop(0)


class Installation(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="managed-")
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.root = self.base / "repo"
        self.dest = self.root / ".agents/skills"
        self.a = self.root / "skills/research/alpha"
        for name in ("alpha", "beta"):
            folder = self.a.parent / name
            folder.mkdir(parents=True)
            (folder / "SKILL.md").write_text("---\nname: " + name + "\ndescription: test\n---\n", encoding="utf-8")
            (folder / "data").write_bytes(b"original")

    def deploy(self, operation="apply"):
        return m.deploy(self.root, self.dest, operation, "copy")

    def prepare(self):
        self.deploy()
        (self.a / "data").write_bytes(b"new")
        return m.fingerprint(self.dest)

    def test_preview_apply_update_and_rollback(self):
        original = self.prepare()
        preview = self.deploy("update-preview")
        self.assertEqual([r["action"] for r in preview["entries"]], ["update", "keep"])
        self.assertFalse(self.deploy()["applied"])
        self.assertEqual(original, m.fingerprint(self.dest))
        self.assertTrue(self.deploy("update-managed")["complete"])
        self.assertEqual((self.dest / "alpha/data").read_bytes(), b"new")
        self.assertTrue(self.deploy("rollback")["restored"])
        self.assertEqual(original, m.fingerprint(self.dest))

    def test_changed_copy_blocks_other_updates(self):
        self.prepare()
        (self.dest / "beta/data").write_bytes(b"manual")
        before = m.fingerprint(self.dest)
        self.assertTrue(self.deploy("update-managed")["blocked"])
        self.assertEqual(before, m.fingerprint(self.dest))

    def test_staging_failure_before_any_live_change(self):
        old = self.prepare()
        with mock.patch.object(m.shutil, "copytree", side_effect=OSError("simulated copy error")):
            with self.assertRaises(OSError):
                self.deploy("update-managed")
        self.assertEqual(old, m.fingerprint(self.dest))

    def test_failed_publish_restores_entire_set(self):
        old = self.prepare()
        original = Path.rename

        def fail_publish(path, to):
            if path.name.startswith("stage-") and to == self.dest:
                raise OSError("simulated publish error")
            return original(path, to)

        with mock.patch.object(Path, "rename", fail_publish):
            with self.assertRaises(OSError):
                self.deploy("update-managed")
        self.assertEqual(old, m.fingerprint(self.dest))

    def test_failed_postcheck_restores_entire_set(self):
        old = self.prepare()
        with mock.patch.object(m, "write_state", side_effect=OSError("simulated commit error")):
            with self.assertRaises(OSError):
                self.deploy("update-managed")
        self.assertEqual(old, m.fingerprint(self.dest))

    def test_changed_backup_or_live_refuses_rollback(self):
        self.prepare()
        result = self.deploy("update-managed")
        history = self.dest.parent / ".skills-history"
        backup = history / result["backup"] / "alpha/data"
        backup.write_bytes(b"modified")
        with self.assertRaises(ValueError):
            self.deploy("rollback")
        backup.write_bytes(b"original")
        (self.dest / "alpha/data").write_bytes(b"later edit")
        with self.assertRaises(ValueError):
            self.deploy("rollback")
        self.assertEqual((self.dest / "alpha/data").read_bytes(), b"later edit")

    def test_prior_unmarked_copy_is_never_adopted(self):
        shutil.copytree(self.a, self.dest / "alpha")
        self.deploy()
        self.assertFalse((self.dest / "alpha" / m.MARK).exists())
        (self.a / "data").write_bytes(b"new")
        self.assertTrue(self.deploy("update-managed")["blocked"])

    def test_unrelated_content_survives(self):
        other = self.dest / "personal/content"
        other.parent.mkdir(parents=True)
        other.write_bytes(b"private")
        self.prepare()
        self.deploy("update-managed")
        self.assertEqual(other.read_bytes(), b"private")

    def test_global_requires_all_registered_and_refuses_unmarked_collision(self):
        with self.assertRaises((ValueError, FileNotFoundError)):
            m.deploy(self.root, self.base / "no-install", "update-managed", global_install=True)
        dest = self.base / "installed"
        (dest / "theory-grounding").mkdir(parents=True)
        (dest / "theory-grounding/personal").write_bytes(b"keep")
        old = m.fingerprint(dest)
        self.assertTrue(m.deploy(ROOT, dest, "update-managed", global_install=True)["blocked"])
        self.assertEqual(old, m.fingerprint(dest))

    def test_global_update_then_rollback_in_isolation(self):
        dest = self.base / "global"
        old = dest / "manuscript-review"
        old.mkdir(parents=True)
        (old / m.MARK).write_text(m.LEGACY, encoding="utf-8")
        (old / "legacy").write_bytes(b"v1")
        snap = m.fingerprint(dest)
        result = m.deploy(ROOT, dest, "update-managed", global_install=True)
        self.assertTrue(result["complete"])
        self.assertEqual(len(result["entries"]), len(m.inventory(ROOT, True)))
        self.assertTrue(m.deploy(ROOT, dest, "rollback", global_install=True)["verified"])
        self.assertEqual(snap, m.fingerprint(dest))

    def test_destination_overlap_blocked(self):
        for d in [self.base, self.root, self.root / "skills/sub", self.root / ".git/sub"]:
            with self.assertRaises(ValueError):
                m.deploy(self.root, d, "apply")
