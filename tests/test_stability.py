"""V0.3.2 report regression inputs and the limits of the claims they support."""
import json
import runpy
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SK = ROOT / "skills"
diff = runpy.run_path(str(SK / "research/manuscript-review/scripts/check_revision.py"))
receipts = runpy.run_path(str(SK / "governance/skill-usage-report/scripts/format_receipt.py"))
route = runpy.run_path(str(SK / "router/ask-jiang/scripts/plan_workflow.py"))
plan = route["plan"]
receipt = receipts["format_receipt"]


class ScientificText(unittest.TestCase):
    def check(self, a, b, flag):
        report = diff["compare"](a, b)
        self.assertEqual(report["status"], "review_required")
        self.assertTrue(report["priority_review"])
        self.assertFalse(report["coverage"]["meaning_verified"])
        for flags in [report["whole_text_flags"], report["changes"][0]["flags"]]:
            self.assertIn((flag, "high"), [(f["check"], f["priority"]) for f in flags])
        return report

    def test_report_examples(self):
        for a, b, flag in [
            ("强度为15MPa。", "强度为25MPa。", "number_sequence"),
            ("The material does not improve strength.", "The material does not significantly improve strength.", "significance"),
            ("The interface enhances thermal transfer.", "The interface reduces thermal transfer.", "direction"),
            ("5 wt%", "5 vol%", "technical_units"),
        ]:
            with self.subTest(a=a):
                self.check(a, b, flag)

    def test_cjk_signed_numbers_and_scientific_notation(self):
        for word in ["测得", "強度は", "강도는"]:
            self.check(word + "15MPa", word + "25MPa", "quantity_sequence")
            self.assertEqual(diff["NUMBER"].findall(word + "−1.25e-2以下"), ["−1.25e-2"])
        self.assertEqual(diff["NUMBER"].findall("PLA15 CF25 1.23e-5"), ["1.23e-5"])

    def test_composition_and_compound_units(self):
        for unit in ["mol%", "mass%", "wt.%", "W/(m·K)", "W·m⁻¹·K⁻¹", "J/m²", "N/mm", "MPa"]:
            with self.subTest(unit=unit):
                self.check("值为5" + unit, "值为5 vol%", "quantity_sequence")
                self.check("标注 " + unit, "标注 vol%", "technical_units")

    def test_limits(self):
        for a, b in [("大于", "小于"), ("以上", "以下"), ("不超过", "超过"), ("≤", "<"), ("at least", "at most")]:
            self.check(a + " 5", b + " 5", "numeric_bounds")

    def test_direction_and_statistics(self):
        for a,b in [("增加","降低"),("増加","低下"),("increase","decrease"),("increased","decreasing")]:
            self.check(a, b, "direction")
        for word in ["有意", "显著", "significant", "significantly"]:
            self.check("X", "X " + word, "significance")

    def test_unchanged_science_has_no_lexical_priority(self):
        x = diff["compare"]("强度为15MPa。", "强度为15MPa。另见附录。")
        self.assertFalse(x["priority_review"])
        self.assertTrue(x["text_edits"])


class ScopeAndUse(unittest.TestCase):
    def record(self, name="manuscript-review"):
        return dict(status="actual_use", routed=False, parts=[dict(label="论文", mode="research", used=[name])])

    def test_registered_local_set_matches_canonical(self):
        local = json.loads(receipts["REGISTRY"].read_bytes())["local"]
        self.assertEqual(sorted(local), sorted(p.parent.name for p in SK.glob("**/SKILL.md")))

    def test_unknown_name_rejected_and_external_only_explicit(self):
        for n in ["not-a-real-skill", "manuscript-reveiw", "extra:audit"]:
            with self.assertRaisesRegex(ValueError, "Unregistered"):
                receipt(self.record(n))
        self.assertIn("extra:audit", receipt(self.record("extra:audit"), external=["extra:audit"]))

    def test_detail_requires_actual_not_planned_use(self):
        r = self.record()
        self.assertEqual(receipt(r, detailed=True)["details"][0]["status"], "unverified")
        row = dict(kind="program", skill="manuscript-review", status="done", contribution="check_revision.py")
        r["parts"][0]["evidence"] = [row, dict(row, kind="rule", contribution="术语核对")]
        self.assertEqual(receipt(r), "Skill｜科研 · manuscript-review")
        self.assertEqual([d["kind"] for d in receipt(r, detailed=True)["details"]], ["program", "rule"])
        for k,v in [("skill","artifact-qa"), ("status","planned"), ("status","failed")]:
            r["parts"][0]["evidence"] = [{**row,k:v}]
            with self.assertRaises(ValueError):
                receipt(r)
        r["parts"][0]["incomplete"] = True
        self.assertIn("未完成", receipt(r))

    def test_same_owner_different_obligations(self):
        normal, strict = [plan(["review"], mode) for mode in ("research", "strict")]
        self.assertEqual(normal["stages"], strict["stages"])
        self.assertTrue(set(normal["checks_in_scope"]) < set(strict["checks_in_scope"]))
        self.assertIn("locate_discrepancies", strict["checks_in_scope"])
        self.assertNotIn("test_competing_interpretation", strict["checks_in_scope"])

    def test_no_cross_part_inference(self):
        self.assertEqual(plan(["transform"], "daily")["mode"], "daily")
        self.assertEqual(plan(["transform", "claim"], "daily")["mode"], "strict")
        self.assertEqual(plan(["transform"], "strict")["stages"], [])
        self.assertIn("test_sensitive_assumptions", plan(["analysis"], "strict")["checks_in_scope"])
        self.assertNotIn("test_sensitive_assumptions", plan(["transform"], "strict")["checks_in_scope"])
