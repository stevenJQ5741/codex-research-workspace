"""Check prefix parsing, independent answer scopes and actual-use reporting."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1] / "skills"


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


router = load("marker_router", "router/ask-jiang/scripts/plan_workflow.py")
report = load("use_report", "governance/skill-usage-report/scripts/format_receipt.py")
MODES = {"日常": "daily", "讨论": "discussion", "科研": "research", "严格审查": "strict"}


def request(*rows):
    return {"parts": [{"label": label, "opening": opening, "actions": actions.split()}
                      for label, opening, actions in rows]}


def actual(*rows, routed=False):
    return {"status": "actual_use", "routed": routed,
            "parts": [{"label": label, "mode": mode, "used": used} for label, mode, used in rows]}


def cli(module, args, payload=None):
    return subprocess.run([sys.executable, "-B", module.__file__, *args],
                          input=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                          capture_output=True)


class OpeningTests(unittest.TestCase):
    def test_all_four_modes_and_spellings(self):
        for key, mode in MODES.items():
            for spelling in ("【%s】", "[%s]", "%s：", "%s:"):
                prefix = spelling % key
                with self.subTest(prefix=prefix):
                    self.assertEqual(router.opening_mode("\ufeff　\n " + prefix + "请看这段"), mode)
                    self.assertEqual(router.opening_mode(prefix), mode)

    def test_corpus_is_not_a_command(self):
        for text in ("讨论部分有问题", "日常工作安排", "科研助手", "严格审查员",
                     "“【科研】”怎么翻译", "请解释【讨论】", "> 【讨论】", "【严格】",
                     "只翻译原文\n【严格审查】审稿意见", "‘科研：’", "科研", "科研计划：说明",
                     "~~~\n【科研】\n~~~", "[科研成果]", "# 讨论：", ""):
            self.assertEqual(router.opening_mode(text), "auto", text)

    def test_quoted_line_in_a_transform_does_not_change_the_mode(self):
        text = "【日常】请翻译下面的文字\n【严格审查】这是原文。"
        r = router.plan_parts(request(("译文", text, "transform")))
        self.assertEqual(r["parts"][0]["mode"], "daily")
        self.assertEqual(r["parts"][0]["stages"], [])

    def test_multiple_openings_on_same_instruction_do_not_pick_a_winner(self):
        for text in ["【日常】【科研】", "[科研] 严格审查："]:
            with self.assertRaises(ValueError):
                router.opening_mode(text)

    def test_mode_command_without_an_action_is_not_fake_work(self):
        self.assertEqual(router.opening_mode("【讨论】"), "discussion")
        self.assertEqual(cli(router, ["--opening", "【讨论】"]).returncode, 2)

    def test_user_choice_overrides_carried_mode_only_when_marked(self):
        r = request(("续问", "", "chat"))
        self.assertEqual(router.plan_parts(r, "discussion")["parts"][0]["mode"], "discussion")
        r["parts"][0]["opening"] = "【日常】"
        self.assertEqual(router.plan_parts(r, "discussion")["default_mode"], "daily")
        self.assertEqual(router.plan_parts(request(("新问题", "", "chat")))["default_mode"], "auto")

    def test_local_marker_does_not_spread_to_next_part(self):
        r = router.plan_parts(request(("翻译", "日常：", "transform"),
                                      ("查表", "【严格审查】", "review"),
                                      ("再译", "", "transform")))
        self.assertEqual([p["mode"] for p in r["parts"]], ["daily", "strict", "daily"])
        self.assertEqual([s["primary"] for s in r["parts"][1]["stages"]], ["manuscript-review"])
        self.assertTrue(r["mixed_modes"])

    def test_strict_default_can_be_locally_relaxed(self):
        r = router.plan_parts(request(("数值", "严格审查：", "review"),
                                      ("邮件", "【日常】", "email")))
        self.assertEqual([p["mode"] for p in r["parts"]], ["strict", "daily"])

    def test_implicit_escalation_is_local_even_with_no_second_marker(self):
        r = router.plan_parts(request(("译文", "【日常】", "transform"),
                                      ("因果", "", "mechanism"),
                                      ("排版", "", "transform")))
        self.assertEqual([p["raised"] for p in r["parts"]], [False, True, False])
        self.assertEqual([s["primary"] for s in r["parts"][1]["stages"]],
                         ["theory-grounding", "claim-evidence-audit"])
        self.assertTrue(r["receipt_required"])

    def test_distinct_same_mode_parts_keep_labels_and_owners(self):
        parts = router.plan_parts(request(("正文", "[科研]", "review"), ("图表", "", "qa")))
        self.assertFalse(parts["mixed_modes"])
        self.assertEqual([(p["label"], p["stages"][0]["primary"]) for p in parts["parts"]],
                         [("正文", "manuscript-review"), ("图表", "artifact-qa")])

    def test_malformed_parts_do_not_silently_vanish(self):
        for data in [None, {"parts": []}, {"parts": [None]}, request(("X", "", "typo")),
                     request(("A", "", "chat"), ("A", "", "claim")), request(("a\nb", "", "review")),
                     request((" ", "", "chat")), request(("A", None, "chat"))]:
            with self.assertRaises(ValueError):
                router.plan_parts(data)

    def test_cli_checks_prefix_and_rejects_conflicting_inputs(self):
        r = cli(router, ["review", "--opening", "【严格审查】"])
        self.assertEqual(json.loads(r.stdout)["mode"], "strict")
        self.assertEqual(cli(router, ["chat", "--opening", "[讨论]", "--mode", "daily"]).returncode, 2)
        self.assertEqual(cli(router, ["--parts", "chat"]).returncode, 2)

    def test_cli_parts_are_ordered_and_do_not_echo_the_prompt(self):
        payload = request(("启发", "【讨论】私有示例内容", "idea"), ("进度", "科研：", "progress"))
        response = cli(router, ["--parts"], payload)
        self.assertEqual(json.loads(response.stdout), router.plan_parts(payload))
        self.assertNotIn("私有示例内容", str(json.loads(response.stdout)))


class ReceiptTests(unittest.TestCase):
    def test_simple_task_has_a_receipt_even_with_no_specialist(self):
        r = actual(("", "daily", []))
        self.assertEqual(report.format_receipt(r), "Skill｜日常 · 无专项")

    def test_mixed_answer_shows_each_part_and_router_once(self):
        r = actual(("译文", "daily", []), ("核对", "strict", ["manuscript-review"] * 2), routed=True)
        self.assertEqual(report.format_receipt(r),
                         "Skill｜译文（日常）无专项｜核对（严格审查）manuscript-review｜路由 ask-jiang")

    def test_same_mode_different_contributions(self):
        r = actual(("图表", "research", ["artifact-qa"]), ("正文", "research", ["manuscript-review"]))
        self.assertEqual(report.format_receipt(r), "Skill｜图表（科研）artifact-qa｜正文（科研）manuscript-review")

    def test_unverified_and_incomplete_are_distinct_from_no_use(self):
        r = actual(("译文", "daily", []), ("复核", "strict", None))
        r["parts"][1]["incomplete"] = True
        self.assertEqual(report.format_receipt(r), "Skill｜译文（日常）无专项｜复核（严格审查）未核实（未完成）")

    def test_rejects_plan_and_non_usage_metadata(self):
        for data in (router.plan(["claim"]), router.plan_parts(request(("机理", "", "claim"))),
                     {"status": "actual_use", "parts": [], "routed": False},
                     actual(("X", "daily", ["ask-jiang"])), actual(("X", "daily", ["skill-usage-report"])),
                     actual(("X", "daily", []), ("X", "strict", [])),
                     actual(("X", "wrong", [])), actual(("X", "daily", ["fake\nline"]))):
            with self.assertRaises(ValueError):
                report.format_receipt(data)

    def test_missing_usage_is_not_assumed_empty(self):
        r = actual(("正文", "research", []))
        del r["parts"][0]["used"]
        with self.assertRaises(ValueError):
            report.format_receipt(r)

    def test_receipt_cli_uses_utf8_and_rejects_inferred_usage(self):
        r = actual(("步骤", "research", ["documents:documents", "artifact-qa"]))
        p = cli(report, [], r)
        self.assertEqual(p.stdout.decode("utf-8").strip(), "Skill｜科研 · documents:documents、artifact-qa")
        p = cli(report, [], router.plan(["claim"]))
        self.assertEqual((p.returncode, p.stdout), (2, b""))


if __name__ == "__main__":
    unittest.main()
