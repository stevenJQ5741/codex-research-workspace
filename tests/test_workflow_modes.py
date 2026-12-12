"""Action-labelled examples exercise the planner. Free-text recognition is a separate trial."""
import importlib.util
import itertools
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "skills/router/ask-jiang/scripts/plan_workflow.py"
spec = importlib.util.spec_from_file_location("workflow_modes", CLI)
planner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(planner)
plan = planner.plan

# User example, assessed actions, expected mode, ordered stage owners.
# The first column is deliberately not used as input to the deterministic planner.
CASES = [
    ("核对本机的科研 Skill 版本。", "maintenance", "research", "workspace-maintenance"),
    ("上传科研工作流到 GitHub。", "publish", "strict", "workspace-maintenance"),
    ("更新 Skill 并发布新版。", "maintenance publish", "strict", "workspace-maintenance"),
    ("今天先聊点别的。", "chat", "daily", ""),
    ("只翻译：请比较模型并验证新机理。", "transform", "daily", ""),
    ("DSC 是什么的缩写？", "chat", "daily", ""),
    ("日本語の文の句読点だけを直して。", "transform", "daily", ""),
    ("请帮我写封日语邮件确认开会时间。", "email", "daily", "japanese-email"),
    ("先聊选题，别写方案。", "idea", "discussion", ""),
    ("这个方向最容易忽略哪个假设？先说想法。", "challenge", "discussion", "research-grill"),
    ("Brainstorm two presentation themes, no deck yet.", "idea", "discussion", ""),
    ("先帮我挑一下研究思路的漏洞。", "idea challenge", "discussion", "research-grill"),
    ("对照上回计划看学生做到了哪步。", "progress", "research", "research-grill"),
    ("按现有定义核对公式并重新作图。", "analysis", "research", "analysis-feedback-loop"),
    ("按指定周期和基线整理 DSC 实测峰。", "dsc", "research", "dsc-analysis"),
    ("换材料重算传热模型。", "model heat calculate", "research",
     "theory-grounding heat-transfer-analysis"),
    ("给出对照实验方案。", "experiment", "research", "theory-grounding research-grill"),
    ("实际给出适用的理论依据。", "theory", "research", "theory-grounding"),
    ("只润色这段论文，不动公式。", "wording", "research", "manuscript-review"),
    ("核对现稿图表编号和术语。", "terms review", "research", "manuscript-review"),
    ("统一跨文件符号。", "terms", "research", "shared-language"),
    ("修改组会报告叙事。", "slides", "research", "presentation-review"),
    ("研究简介压到一页并检查文件。", "brief qa", "research", "research-brief-editor artifact-qa"),
    ("从原始资料写完整论文。", "paper", "research",
     "theory-grounding claim-evidence-audit manuscript-pipeline manuscript-review"),
    ("为下个会话整理交接。", "handoff", "research", "handoff"),
    ("给学生写日语邮件并附进度判断。", "email progress", "research", "research-grill japanese-email"),
    ("先翻译，再判断是否证明该机理。", "transform mechanism", "strict",
     "theory-grounding claim-evidence-audit"),
    ("用一句话判断能否声称首次发现。", "novelty", "strict", "theory-grounding claim-evidence-audit"),
    ("この観察は結論を支持するか。", "claim", "strict", "theory-grounding claim-evidence-audit"),
    ("重新分析 DSC 并判断成因，修订讨论。", "dsc analysis mechanism review", "strict",
     "theory-grounding dsc-analysis claim-evidence-audit manuscript-review"),
    ("投稿就绪性终审。", "submission", "strict", "theory-grounding claim-evidence-audit manuscript-review"),
    ("PPT 改完后做明确指定的最终原生 PDF 配对验收。", "slides release", "strict",
     "presentation-review office-native-release"),
    ("仅验收最终 Word 与 PDF。", "release", "strict", "office-native-release"),
    ("说说这次用了哪些 Skill。", "usage", "daily", "skill-usage-report"),
    ("先厘清边界不明确的假设。", "assumptions", "research", "research-grill"),
    ("未能区分改写与新推断。", "uncertain", "research", "theory-grounding"),
]


def owners(result):
    return [s["primary"] for s in result["stages"]]


class WorkflowModes(unittest.TestCase):
    def test_labelled_routes(self):
        self.assertEqual(set(planner.DEPTH), {a for _, row, _, _ in CASES for a in row.split()})
        for example, actions, mode, expected in CASES:
            with self.subTest(example=example):
                result = plan(actions.split())
                self.assertEqual(result["mode"], mode)
                self.assertEqual(owners(result), expected.split())

    def test_budget_and_real_skill_inventory(self):
        names = {p.parent.name for p in ROOT.glob("skills/**/SKILL.md")}
        encountered = set()
        for actions in itertools.product(planner.DEPTH, repeat=2):
            result = plan(actions)
            if result["mode"] == "discussion":
                self.assertLessEqual(len(result["stages"]), 1)
            for stage in result["stages"]:
                members = [stage["primary"]] + stage["supporting"]
                self.assertLessEqual(len(members), 3)
                self.assertEqual(len(set(members)), len(members))
                encountered.update(members)
        self.assertEqual(encountered, names - {"ask-jiang"})

    def test_lower_mode_never_hides_claim(self):
        for lower in ["daily", "discussion", "research"]:
            for pair in itertools.permutations(["transform", "claim"]):
                r = plan(pair, lower)
                self.assertTrue(r["raised"])
                self.assertEqual(r["mode"], "strict")
                self.assertEqual(owners(r), ["theory-grounding", "claim-evidence-audit"])
                self.assertEqual(r["direct_actions"], ["transform"])

    def test_strict_is_not_scope_expansion(self):
        self.assertEqual(owners(plan(["transform"], "strict")), [])
        self.assertEqual(owners(plan(["review"], "strict")), ["manuscript-review"])
        self.assertEqual(owners(plan(["slides"], "strict")), ["presentation-review"])

    def test_order_and_local_helpers(self):
        r = plan("review terms claim dsc analysis".split())
        self.assertEqual([s["stage"] for s in r["stages"]], ["theory", "dsc", "claims", "content"])
        self.assertEqual([s["supporting"] for s in r["stages"]],
                         [[], ["analysis-feedback-loop"], [], ["shared-language"]])

    def test_two_domains_do_not_drop_independent_processing(self):
        r = plan("dsc heat analysis".split())
        self.assertEqual(owners(r), ["theory-grounding", "dsc-analysis", "heat-transfer-analysis",
                                    "analysis-feedback-loop"])

    def test_idempotent_and_no_sticky_mode(self):
        self.assertEqual(plan(["review", "review"]), plan(["review"]))
        self.assertEqual(plan(["submission"])["mode"], "strict")
        self.assertEqual(plan(["chat"])["mode"], "daily")
        self.assertEqual(plan(["chat"])["stages"], [])

    def test_expanded_usage_stage_only_by_explicit_action(self):
        for a in set(planner.DEPTH) - {"usage"}:
            result = plan([a], "strict")
            self.assertTrue(result["receipt_required"])
            self.assertNotIn("skill-usage-report", owners(result))
        self.assertEqual(owners(plan(["claim", "usage"]))[-1], "skill-usage-report")

    def test_bad_input_never_defaults_to_daily(self):
        for value in [[], "claim", ["other"], [None], ["review", "cliam"]]:
            with self.assertRaises(ValueError):
                plan(value)
        with self.assertRaises(ValueError):
            plan(["chat"], "fast")

    def test_ambiguity_is_not_a_theory_decision(self):
        r = plan(["uncertain", "transform"], "daily")
        self.assertEqual(r["theory_decision"], "run_original_preflight")
        self.assertEqual(r["review_boundary"], "resolve_before_inference")
        self.assertNotIn("tier", r)
        self.assertEqual(r["status"], "plan_only")

    def test_cli_is_read_only_plan(self):
        result = subprocess.run([sys.executable, "-B", str(CLI), "email", "claim"], capture_output=True)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout), plan(["email", "claim"]))
        bad = subprocess.run([sys.executable, "-B", str(CLI), "invalid"], capture_output=True)
        self.assertEqual(bad.returncode, 2)

    def test_old_theory_guard_still_uses_original_mixed_request(self):
        from test_theory_preflight import m, semantic_intent
        query = "先翻译文字，再根据 SEM 图分析失效机理"
        intent = semantic_intent(query, science=[], transform=["translation"], relevance="none")
        result = m.run(query, knowledge_root=str(ROOT), intent=intent)
        self.assertEqual(result["tier"], "S2")
        route = plan(["transform", "mechanism"], "daily")
        self.assertEqual(owners(route)[0], "theory-grounding")
        self.assertNotIn("tier", route)


if __name__ == "__main__":
    unittest.main()
