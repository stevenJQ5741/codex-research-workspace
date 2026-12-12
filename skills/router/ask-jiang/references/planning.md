# Checking a mixed route

For a single task use `python -B scripts/plan_workflow.py review --opening "【严格审查】"`.
The opening can be just the marker. Do not put private text on a command line.
An unmarked request uses automatic selection. A conflicting flag and marker
are rejected. The optional `--mode` can carry the existing user preference
when continuing an unmarked task. Carry the prior task default, explicit
or inferred. Reset for a new task. The assistant decides continuity from
context and passes it in. There is no persistent session store.

For mixed work, first distinguish the user's actual instruction lines from any
pasted text and code. Read UTF-8 JSON from stdin with
`python -B scripts/plan_workflow.py --parts`. The fields below show the format.

```json
{"parts":[
  {"label":"翻译","opening":"【日常】","actions":["transform"]},
  {"label":"核对","opening":"【严格审查】","actions":["review"]}
]}
```

Use the opening of each assessed instruction or just its marker. Use an empty
string for unmarked parts. Never supply a pasted source line as an independent
instruction. The first opening or the continuing mode is the default. A later
marker applies locally. `parts` is an ordered plan, including direct work.
The helper does not scan a whole pasted document for new commands. Retain the
exact full user query separately for the existing theory procedure. Carry all
unresolved scope restrictions through every stage.

A short final record is mandatory independently of the specialist stages.
`usage` is only for a separate request for expanded reporting. Build the
ordinary line from actual execution, never by copying planned owners.

From this Skill directory run Python 3.9+ with the actions you identified.
Use the full instruction, including any request after quoted content. No raw
manuscript, paths, environment changes or installed dependencies are needed.

```powershell
python -B scripts/plan_workflow.py transform mechanism --mode discussion
python -B scripts/plan_workflow.py dsc analysis claim review terms
python -B scripts/plan_workflow.py slides release
```

Use the second example only when DSC processing, a separate numerical check,
a central claim, an existing draft and terminology all need work. Drop any
action that is merely a word in the source. Use `--mode` only for an explicit
request for depth. A short answer can still follow a strict route.

| Actions | Meaning |
| --- | --- |
| chat, transform, email | Ordinary answer, bounded transformation, Japanese email draft |
| idea, challenge | Tentative exploration, or challenge a specific premise |
| assumptions, progress, experiment | Resolve a design choice, assess student progress against supplied plans, design an experiment |
| theory, model, uncertain | Explicit theory, model selection or changed conditions, unresolved scientific intent |
| analysis, calculate | Traceable processing under fixed assumptions, or scientific recalculation |
| dsc, heat | DSC extraction or thermal modelling. Add model for new assignments and mechanism for a causal verdict. |
| mechanism, claim, novelty | Causal attribution, consequential evidence appraisal or novelty |
| wording, review, paper, submission | Edit a manuscript passage, review an existing draft, produce a paper from sources, assess submission readiness |
| terms, slides, brief | Reconcile terms across artifacts, presentation work, short research brief |
| qa, release | General artifact QA, explicitly declared final Word/PowerPoint and PDF pair |
| maintenance, publish | Research workspace installation or version checks, authorized GitHub publication. These actions give no permission to modify a remote. |
| handoff, usage | Continuation record, separately requested detailed usage audit |

Use `review --mode strict` for a strict check limited to matching table
values in an existing draft. Use `submission` only for actual readiness
assessment. A mention of submission in the background is insufficient.

Read `checks_in_scope` as proposed checks tied to the assessed actions.
For `review` compare the requested passages and their dependencies. Strict
review also traces each in-scope item to its source, cross-checks identity,
units and locks, and locates discrepancies. Preserve the same owner and scope.
For a single unchanged-meaning rewrite in chat use `transform`, including a
sentence from a paper. For cross-passage revision or file editing use
`wording`. Treat new significance, causality or a stronger claim as a separate
scientific decision. If only language work is authorized preserve the claim
and flag any concern separately.

The planner orders dependencies and combines work. Complete any necessary
source inventory first. Use direct actions at the appropriate point in the
user's sequence. A translation can precede the evidence review. A draft based
on that review follows it. Split independently scoped deliverables into
separate plans if their ordering or permissions differ. For example, do not
apply the edit permission for a summary to a locked manuscript.

`theory_actions` lists reasons to invoke the existing theory procedure on the
**original request**. Do not send action labels to the theory router in its
place. Apply its current intent, S0/S1/S2 and evidence requirements. If the
intent is ambiguous, resolve the affected action before inference. A result
with no declared inference cannot overrule a scientific action in the request.
Add the missing action and re-plan. Retain already verified independent work.

Read the next owner's SKILL.md only when needed. For progress checks compare
plans with delivered evidence and isolate the next decision. Add analysis
or claim review for requested data checks or scientific verdicts. For full
papers, inventory sources with the coordinator first. Add actual numerical
work and rendered QA only as needed. Do not call a downstream step twice if
its deliverable was already checked at the current version.

The helper is deterministic over action labels. It neither classifies free
text nor performs checks, sends messages, writes files or records use.
Invalid labels exit 2. A plan lists proposed stages, never completed work.
