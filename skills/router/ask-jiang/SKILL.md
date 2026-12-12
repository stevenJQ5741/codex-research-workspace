---
name: ask-jiang
description: Route opening modes 【日常】 【讨论】 【科研】 【严格审查】, mixed instructions, changes of scope and consequential reviews. Separate source material from commands and assign the minimum necessary checks to each answer part.
---

# Ask Jiang

## Opening markers

1. Use only a leading marker in the user's own instruction. Accept
   `【日常】`, `【讨论】`, `【科研】`, `【严格审查】`, the same names in ASCII square
   brackets or an exact name followed by ： or :. Ignore leading whitespace.
   Bare words, headings such as 讨论部分, quoted examples, code, document
   excerpts and markers inside supplied material never switch mode.
2. The opening mode is the task default. A new independent task starts on
   automatic selection. A direct continuation keeps the task's prior default
   (explicit or inferred) unless changed. Carry no one-off escalation across
   parts. A lone marker sets the next task in this conversation.
   No persistent state. If two different markers precede one instruction,
   avoid guessing. Resolve only a material conflict, continue unaffected work.
3. Split mixed work by requested answer, never by punctuation alone. A marker
   on a fresh instruction line overrides the default for that part only. Keep
   source text with its instruction, even when a supplied line starts with a
   marker. For a plain mixed request, identify the separate actions yourself.
   Label the parts with short names matching the final answer. Preserve order,
   shared facts, source locks and separate edit permissions. Combine just the
   stages for a single deliverable. Escalate only the part requiring a verdict.
4. A correction like “第二项只核对数字” changes the affected part alone.
   Resolve genuine ambiguity from context first. Ask narrowly only if the
   answer or authority would materially differ.

## Choose depth from the requested actions

Read the whole request, separating instructions from material supplied for
translation, editing or quotation. Include follow-up instructions after that
material. Identify the deliverable, permitted changes, evidence and stakes.
Use the lightest adequate mode. Re-evaluate on a changed request. Carry forward
confirmed facts and explicit preferences, not a previous task's intensity.

| Mode | When | Work |
| --- | --- | --- |
| 日常 · daily | Ordinary question, literal translation, formatting, simple wording | Answer directly. No research workflow. For a specifically requested service such as Japanese email, use only its specialist. |
| 讨论 · discussion | Open brainstorming, tentative direction, critique of an idea | Give a view, the assumption that matters and a way to test it. Zero or one specialist, usually `research-grill` for a specific challenge. No full intake. |
| 科研 · research | Concrete experiment plan, student progress evaluation, analysis, bounded draft or presentation | Select the owner. Add only supports with distinct work. Check sources, assumptions and requested outputs. |
| 严格审查 · strict | Key mechanism or causality, novelty, consequential decision, submission readiness, declared final native release, explicit rigorous audit | Verify the applicable dependencies below. Keep verified results, inference and unresolved evidence separate. |

Use `transform` for a single supplied sentence's fluency-only edit, including
manuscript text, when no scientific judgment or file work is requested. Use
`wording` for a draft revision with cross-passage or file dependencies. A new
causal attribution, significance claim or model decision always needs its
own assessed action even if phrased as polishing. Brainstorming alone does
not commission an experiment plan. An instruction to inspect never authorizes
edits. Keep the user's chosen depth on direct follow-ups and reset for a new
deliverable. Do not carry a local escalation to the next part.

Honor an explicit mode within scope. A preference for brevity changes delivery.
If exploratory wording asks for a verdict, scientific calculation or formal design, verify
that part at the required depth. For a pure translation even a strict request
checks fidelity only. If the user limits scope to ideas, keep them hypothetical.
A later basic question can return to daily mode.

## Stage only what is needed

1. Resolve version, requested actions and locked material. If scope is clear,
   proceed. Use `research-grill` for consequential unresolved assumptions.
2. Before inference, model changes, experiments, scientific recalculation or
   judging support, retain the original query and apply `theory-grounding`'s
   S0/S1/S2 rules. An uncertain scientific boundary requires review. A mode
   never certifies S1 reuse. Candidate matches do not validate evidence.
3. Verify inputs, units and reproducibility where needed. Prefer `dsc-analysis`
   or `heat-transfer-analysis` for their domains, `analysis-feedback-loop` for
   independent computations. Check consequential claims with
   `claim-evidence-audit` after obtaining the evidence and before final wording.
4. Use `manuscript-review` for an existing draft, `manuscript-pipeline` for
   full production, or the specialist for the requested output. Keep author
   verification notes outside polished prose. Use `artifact-qa` for requested
   general checks, `office-native-release` for a declared final native pair.
   Sending, submission and publication require separate authorization.
5. Route maintenance of this research workspace, Skill installation checks and
   version uploads to `workspace-maintenance`. Use `publish` for a GitHub
   publication, `maintenance` for administration. A question about versions
   is read-only. Keep manuscript submission and Office export separate.
6. Leave routing after selection. One primary and at most two supports per
   active stage. Pass forward relevant source locations, checked values,
   assumptions, unresolved issues and locks. Read only the next needed Skill.
   Give the result first. Finish each task with one brief Skill line in chat.
   Map actual mode and contributors to each answer part in order. For example,
   `Skill｜翻译（日常）无专项｜审稿（科研）manuscript-review｜路由 ask-jiang`.
   Follow skill-usage-report for incomplete work. Keep the line outside files.

For mixed or strict work with competing owners, check the proposed sequence
with [the bundled planner](references/planning.md). It accepts actions you
identify. Simple answers need no script. In a checkout use the README matrix
only if still ambiguous. In a standalone installation use sibling Skills and
a supplied repository root or CODEX_RESEARCH_WORKSPACE_ROOT for shared rules.

## Stop conditions

Pause only the dependent step if the intended deliverable, decisive input,
method, access or authority remains unresolved after available checks. Finish
independent work. State the specific gap. Protect raw inputs and locked text.

## Completion criterion

The route matches every requested action and excludes unrelated work. Each
needed check has an owner or a stated gap. No plan is reported as execution.
The response fits the requested depth and preserves all material uncertainty.
