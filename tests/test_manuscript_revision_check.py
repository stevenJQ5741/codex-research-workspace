import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/research/manuscript-review/scripts/check_revision.py"
spec = importlib.util.spec_from_file_location("revision_checker", SCRIPT)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class RevisionTests(unittest.TestCase):
    def test_unchanged(self):
        self.assertEqual(checker.compare("A 组 20 MPa。", "A 组 20 MPa。")["status"], "identical_text")

    def test_negation_and_scope_changes_get_priority(self):
        for before, after in [
            ("This model does not support a causal interpretation.", "This model does support a causal interpretation."),
            ("No evidence was found.", "Evidence was found."),
            ("Valid only without loading, except case A.", "Valid with loading, including case A."),
            ("该模型不支持因果解释。", "该模型支持因果解释。"),
            ("仅在低应变下适用，未发现证据。", "在低应变下适用，发现证据。"),
            ("除高温条件外有效。", "所有条件有效。"),
        ]:
            with self.subTest(before=before):
                report = checker.compare(before, after)
                self.assertTrue(report["priority_review"])
                flag = next(f for f in report["whole_text_flags"] if f["check"] == "negation_and_scope")
                self.assertEqual(flag["priority"], "high")

    def test_preserved_negation_has_no_lexical_priority_flag(self):
        report = checker.compare("This model does not support causation.", "The model does not support causation.")
        self.assertFalse(report["priority_review"])
        self.assertEqual(report["status"], "review_required")

    def test_swap_with_same_number_counts_is_visible(self):
        result = checker.compare("A 组 20 MPa，B 组 35 MPa。", "A 组 35 MPa，B 组 20 MPa。")
        flag = next(f for f in result["changes"][0]["flags"] if f["check"] == "number_sequence")
        self.assertTrue(flag["same_multiset"])
        self.assertEqual(result["status"], "review_required")

    def test_qualifier_and_evidence_changes(self):
        for before, after in [
            ("It may indicate debonding.", "It proves debonding."),
            ("模型估计该值。", "实验测得该值。"),
        ]:
            with self.subTest(before=before):
                flags = checker.compare(before, after)["changes"][0]["flags"]
                self.assertIn("qualifiers_and_evidence_terms", [f["check"] for f in flags])

    def test_figure_swap(self):
        result = checker.compare("A 组见图2，B 组见图3。", "A 组见图3，B 组见图2。")
        flags = result["changes"][0]["flags"]
        self.assertIn("references", [f["check"] for f in flags])

    def test_math_and_citation_change(self):
        result = checker.compare(r"$a=b$ \cite{old}", r"$a=c$ \cite{new}")
        self.assertEqual(
            {f["check"] for f in result["changes"][0]["flags"]}, {"references", "math"}
        )

    def test_protected_paragraph_and_line_location(self):
        result = checker.compare("前言。\n\n锁定。\n\n结尾。", "前言。\n\n改动。\n\n结尾。", [2])
        self.assertTrue(result["protected_change"])
        self.assertEqual(result["changes"][0]["before"][0]["line"], 3)

    def test_merge_requires_review_and_keeps_sources(self):
        result = checker.compare("First paragraph.\n\nSecond paragraph.", "First paragraph. Second paragraph.")
        self.assertEqual(len(result["changes"][0]["before"]), 2)
        self.assertEqual(result["status"], "review_required")
        self.assertFalse(result["coverage"]["meaning_verified"])

    def test_unrecognized_technical_edit_still_visible(self):
        result = checker.compare("Observed association.", "Demonstrated causation.")
        self.assertEqual(result["status"], "review_required")
        self.assertEqual(result["changes"][0]["after"][0]["text"], "Demonstrated causation.")

    def test_invalid_protected_index(self):
        with self.assertRaises(ValueError):
            checker.compare("one", "one", [2])

    def test_protected_indentation(self):
        before = "Start\n\n    LOCK\n\nEnd"
        result = checker.compare(before, "Start\n\n LOCK\n\nEnd", [2])
        self.assertTrue(result["protected_change"])
        block = result["protected_checks"][0]["before"]
        self.assertEqual(before[block["start"]:block["end"]], block["text"])
        self.assertTrue(block["text"].startswith("    LOCK"))

    def test_protected_blank_separator(self):
        for after in ("Start\n\n\nLOCK\n\nEnd", "Start\n\nLOCK\n \nEnd"):
            result = checker.compare("Start\n\nLOCK\n\nEnd", after, [2])
            self.assertTrue(result["protected_change"])
            self.assertTrue(result["text_edits"])

    def test_protected_repeated_paragraph_slot(self):
        result = checker.compare("A\n\nA\n\nA\n\nA", "A\n\nB\n\nA\n\nA", [2])
        self.assertTrue(result["protected_change"])

    def test_protected_split_merge_and_move(self):
        before = "Start\n\nLOCK\n\nEnd"
        for after in ("Start\n\nLO\n\nCK\n\nEnd", "Start LOCK\n\nEnd", "Start\n\nEnd\n\nLOCK"):
            self.assertTrue(checker.compare(before, after, [2])["protected_change"])

    def test_protected_line_endings(self):
        result = checker.compare("Start\r\n\r\nLOCK\r\n\r\nEnd", "Start\n\nLOCK\n\nEnd", [2])
        self.assertTrue(result["protected_change"])

    def test_protected_math_indentation(self):
        result = checker.compare("Intro\n\n    $a=b$", "Intro\n\n$a=b$", [2])
        self.assertTrue(result["protected_change"])

    def test_unprotected_prefix_edit_does_not_change_locked_slot(self):
        result = checker.compare("Short\n\nLOCK\n\nEnd", "Longer introduction\n\nLOCK\n\nEnd", [2])
        self.assertFalse(result["protected_change"])

    def test_whitespace_only_input_has_localized_edits(self):
        result = checker.compare(" \n\n", "\n")
        self.assertEqual(result["status"], "review_required")
        self.assertTrue(result["text_edits"])
        self.assertFalse(result["unlocalized_change"])

    def test_cli_paths_hashes_and_input_contract(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            original, revised = root / "原稿.txt", root / "修订.txt"
            original.write_text("A 20 MPa", encoding="utf-8")
            revised.write_text("A 35 MPa", encoding="utf-8")
            outcome = subprocess.run(
                [sys.executable, str(SCRIPT), str(original), str(revised)],
                cwd=root, capture_output=True, encoding="utf-8",
            )
            self.assertEqual(outcome.returncode, 1)
            report = json.loads(outcome.stdout)
            self.assertEqual(len(report["inputs"]["original"]["sha256"]), 64)
            self.assertEqual(original.read_text(encoding="utf-8"), "A 20 MPa")
            unsupported = root / "paper.docx"
            unsupported.write_bytes(b"placeholder")
            failed = subprocess.run(
                [sys.executable, str(SCRIPT), str(unsupported), str(revised)],
                capture_output=True, encoding="utf-8",
            )
            self.assertEqual(failed.returncode, 2)
            self.assertEqual(json.loads(failed.stdout)["status"], "input_error")


if __name__ == "__main__":
    unittest.main()
