import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "run_summary", ROOT / "scripts/utils/summarize_run_output.py"
)
summary = importlib.util.module_from_spec(spec)
spec.loader.exec_module(summary)

PASS = "...\n----------------------------------------------------------------------\nRan 3 tests in 0.013s\n\nOK\n"
FAIL = """..E
======================================================================
ERROR: test_path (tests.Example)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "example.py", line 1, in test_path
PermissionError: access denied
----------------------------------------------------------------------
Ran 3 tests in 0.013s

FAILED (errors=1)
"""


class RunSummaryTests(unittest.TestCase):
    def test_complete_success(self):
        result = summary.summarize(PASS, 0)
        self.assertEqual(result["status"], "passed")
        self.assertEqual(result["tests"], 3)

    def test_failure_locations(self):
        result = summary.summarize(FAIL, 1)
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["cases"][0]["line"], 3)
        self.assertEqual(result["exception_lines"][0]["text"], "PermissionError: access denied")

    def test_missing_return_code(self):
        self.assertEqual(summary.summarize(PASS)["status"], "unknown")

    def test_explicit_truncation(self):
        self.assertEqual(summary.summarize(PASS, 0, True)["status"], "unknown")

    def test_missing_terminal_result(self):
        self.assertEqual(summary.summarize(FAIL.split("FAILED")[0], 1)["status"], "unknown")

    def test_inconsistent_return_code(self):
        self.assertEqual(summary.summarize(PASS, 1)["status"], "unknown")
        self.assertEqual(summary.summarize(FAIL, 0)["status"], "unknown")

    def test_missing_failure_header(self):
        result = summary.summarize(FAIL.replace("ERROR: test_path (tests.Example)", ""), 1)
        self.assertEqual(result["status"], "unknown")

    def test_multiple_runs(self):
        self.assertEqual(summary.summarize(PASS + PASS, 0)["status"], "unknown")

    def test_trailing_output(self):
        self.assertEqual(summary.summarize(PASS + "later crash\n", 0)["status"], "unknown")

    def test_unknown_format(self):
        self.assertEqual(summary.summarize("COMSOL solver completed\n", 0)["status"], "unknown")

    def test_warnings_and_skips(self):
        log = "ResourceWarning: example\nWARNING: example\n" + PASS.replace("OK\n", "OK (skipped=1)\n")
        result = summary.summarize(log, 0)
        self.assertEqual(result["status"], "passed_with_skips")
        self.assertEqual(len(result["warning_lines"]), 2)
        self.assertEqual(result["counts"]["skipped"], 1)

    def test_zero_tests_is_insufficient(self):
        self.assertEqual(summary.summarize(PASS.replace("Ran 3", "Ran 0"), 0)["status"], "insufficient_tests")

    def test_minimum_test_count(self):
        self.assertEqual(summary.summarize(PASS, 0, min_tests=4)["status"], "insufficient_tests")
        self.assertEqual(summary.summarize(PASS, 0, min_tests=3)["status"], "passed")

    def test_minimum_cannot_disable_gate(self):
        with self.assertRaises(ValueError):
            summary.summarize(PASS, 0, min_tests=0)


if __name__ == "__main__":
    unittest.main()
