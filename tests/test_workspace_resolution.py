import importlib.util
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/research/manuscript-review/scripts/resolve_workspace.py"
spec = importlib.util.spec_from_file_location("workspace_resolver", SCRIPT)
resolver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(resolver)


class WorkspaceTests(unittest.TestCase):
    def test_repository_detected_by_script_location(self):
        result = resolver.resolve_workspace(environment={})
        self.assertEqual(result["source"], "script_ancestor")
        self.assertTrue(Path(result["resources"]["writing_rules"]).is_file())

    def test_environment_available_from_external_script_location(self):
        root = SCRIPT.parents[4]
        with tempfile.TemporaryDirectory() as temp:
            result = resolver.resolve_workspace(
                environment={resolver.ENVIRONMENT: str(root)}, script=Path(temp) / "resolve_workspace.py"
            )
            self.assertEqual(Path(result["root"]), root)

    def test_explicit_root_takes_precedence(self):
        root = SCRIPT.parents[4]
        result = resolver.resolve_workspace(
            explicit=str(root), environment={resolver.ENVIRONMENT: "/missing"}
        )
        self.assertEqual(result["source"], "argument")

    def test_invalid_configuration_does_not_silently_select_another_root(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                resolver.resolve_workspace(environment={resolver.ENVIRONMENT: temp})


if __name__ == "__main__":
    unittest.main()
