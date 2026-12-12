# Codex Research Workspace

V0.3.3 adds [workspace maintenance](skills/governance/workspace-maintenance/SKILL.md)
for installation checks and separate timestamped GitHub versions. It keeps four opening markers and short per-answer Skill records.
Strict review adds action-specific checks within the same scope. The revision
checker flags scientific changes and the receipt checks registered names.
Use `【日常】`, `【讨论】`, `【科研】` or `【严格审查】` at the start of a task.
Selections are optional. For a mixed answer mark each separate instruction
on its own line if helpful. See [routing](skills/router/ask-jiang/SKILL.md),
[the planner](skills/router/ask-jiang/references/planning.md) and
[the receipt](skills/governance/skill-usage-report/SKILL.md).
Open this repository as the project or install managed user copies. For
cross-project use, merge the routing and receipt preferences from
[the global template](templates/codex/global_AGENTS.md) into your own
global instructions. Preserve existing preferences. Supply the checkout path
for shared resources. The installer only manages Skills.

This version embeds academic-expression guidance in manuscript
drafting and revision, a bundled text-change checker in `manuscript-review`, and
known-format log summaries in the existing analysis steps. The Skill inventory
and task entrypoints include the 18 listed below. Changed-block reports need
scientific review; the log helper currently recognizes one unittest run.
For installed Skills, supply the repository location or use
CODEX_RESEARCH_WORKSPACE_ROOT. The bundled manuscript-review resolver checks shared
resources. Protected text uses fixed paragraph slots, including whitespace; a
structural paragraph-count change requests identity review. Check local discovery in a fresh session.
Evaluate scientific editing quality separately on authorized manuscripts.
Revision reports prioritize changes to negation and scope words. Log summaries
require at least one test by default and distinguish skipped and insufficient
tests. Distribution validation checks its versioned minimum and expected modules.

This repository stores durable research context, reusable workflows, professional
rules, decisions, scripts, and templates so Codex work can continue reliably
across computers.

## Architecture

| Layer | Purpose |
| --- | --- |
| `AGENTS.md` | compact operating entrypoint |
| `PLANS.md` | current objectives and unresolved work |
| `docs/rules/` | reusable professional and workflow rules |
| `docs/knowledge/` | candidate scientific models, sources, assumptions, and limits |
| `docs/project_briefs/` | project-specific facts, parameters, and boundaries |
| `docs/shared_language/CONTEXT.md` | canonical terminology |
| `docs/adr/` | durable architecture and policy decisions |
| `skills/` | reusable operational workflows |
| `notes/` | historical decisions, mistakes, sessions, and maintenance logs |
| `scripts/` | reproducible utilities |
| `templates/` | reusable artifact and prompt templates |
| `data/`, `outputs/`, `archive/` | protected inputs, generated artifacts, and inactive history |

This separation is intentional: universal Skills must not contain project file
names, experimental parameters, private identifiers, or project-specific history.

## Start a session

Start with `AGENTS.md`. Use this matrix if selection is unclear. Read `PLANS.md`
when continuing the project. Read both for repository maintenance. No update,
installation, submission or remote operation is implied by opening a session.

## Skill responsibility matrix

| Skill | Primary responsibility | Boundary |
| --- | --- | --- |
| `workspace-maintenance` | research Skill installation, synchronization and version publication | excludes other repositories and Office export |
| `ask-jiang` | select the smallest workflow | routes; does not resolve research assumptions |
| `theory-grounding` | route S0/S1/S2 and check candidate theory applicability | theory stage; does not certify sources or replace domain analysis |
| `research-grill` | resolve consequential ambiguity | clarifies; does not choose the Skill stack |
| `shared-language` | control durable terms and symbols | terminology, not full artifact editing |
| `analysis-feedback-loop` | reproducible calculations and figures | analysis, not manuscript orchestration |
| `manuscript-pipeline` | orchestrate full-paper production | coordinates; delegates review and claim audit |
| `manuscript-review` | review an existing draft | broad manuscript quality, not full production |
| `claim-evidence-audit` | test claim support and wording strength | claim ledger, not prose or release review |
| `dsc-analysis` | analyze DSC data | DSC only |
| `heat-transfer-analysis` | analyze thermal models and interpretation | thermal scope only |
| `presentation-review` | review/revise slides and audit PPTX changes | delegates final native release |
| `research-brief-editor` | produce evidence-grounded short Office sources | brief content, not Office export |
| `artifact-qa` | generic structural, numerical, and visual QA | excludes final native Office pairs |
| `office-native-release` | native Word/PowerPoint export and pair QA | final declared Office releases only |
| `japanese-email` | concise Japanese email drafting | email only |
| `handoff` | continuation record | records state; does not redo the task |
| `skill-usage-report` | brief record after each task, by answer part for mixed work | actual contributions only, outside deliverables |

Count one primary and at most two supports per active stage. Ordinary conversation
needs none. Discussion uses at most one relevant specialist. Research work uses
the smallest applicable combination. Strict review verifies consequential claims
in dependency order. A mode never broadens the requested deliverable. See
[the mode and reporting decision](docs/adr/0006-mode-markers-and-receipts.md).

## Rules and project briefs

Load reusable rules from `docs/rules/`. Load named project facts from
`docs/project_briefs/INDEX.md`. If a value, filename, sample, event, or model
setting belongs to one project, keep it in a project brief rather than a universal
Skill or professional rule.

## Terms and decisions

Use `docs/shared_language/CONTEXT.md` for canonical terms such as authoritative
source, baseline, release candidate, validation profile, snapshot, and archive.
Use `docs/adr/` for hard-to-reverse policy. Historical logs explain how the
current state developed but are not active policy unless an ADR says so.

## Installation and validation

The repository `skills/` tree is authoritative. Preview the changes first.
PowerShell delegates to Python 3.9+ (use -PythonExe for a known interpreter).
For an authorized installation omit -UpdatePreview. Use an isolated destination
for testing.

```powershell
powershell -ExecutionPolicy Bypass -File scripts/install_skills.ps1 -UpdatePreview
```

For repository-local discovery, preview and then create missing links or copies:

```powershell
python scripts/sync_project_skills.py
python scripts/sync_project_skills.py --apply
```

Project entries and their sibling backup history are generated and Git-ignored.
Use `--update-preview` for a read-only managed update plan. Authorized updates
use `--update-managed`. Use `--rollback` to recover the previous complete set.
Inspect conflicts first. See [installation rules](docs/rules/skill_discovery.md)
for backup scope, limitations, dependencies and copy ownership.
Global installed copies and project-local links with the same names can appear
twice in a selector; both must be synchronized to the same canonical source.

The installer refuses to replace an unmarked personal Skill. After Skill changes:

1. validate every Skill and `agents/openai.yaml`
2. check completion criteria and unresolved placeholders
3. install to an isolated destination and compare hashes
4. run script syntax checks and relevant smoke tests
5. use real tasks to evaluate routing precision

## Branch maintenance

Use a fresh local branch `agent/staging-<topic>` based on the verified
remote default for each authorized version. Commit only the reviewed changes.
With Git, authenticated GitHub CLI, repository admin rights and Python 3.9+,
preview the publication first. Run the second command only with authorization.

```powershell
python -B scripts/publish_default_branch.py
python -B scripts/publish_default_branch.py --apply
```

The publisher obtains the first successful push time from GitHub, renames
the new branch to `agent/YYYYMMDD-HHmm-topic` in JST and promotes it after
verification. Existing published branches remain at their original commits.
See [publication and recovery](skills/governance/workspace-maintenance/references/publication.md).

Branch retention, half-year snapshot tags, deletion eligibility, and post-delete checks
are governed by
`docs/adr/0004-maintenance-boundaries-and-branch-retention.md`. Every pruning
cycle begins with:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/branch_pruning_dry_run.ps1 `
  -PreviousDefault agent/YYYYMMDD-HHmm-topic `
  -SnapshotTag snapshot/YYYY-H1 `
  -InactiveBranch branch-confirmed-inactive
```

Omit `-InactiveBranch` when inactivity has not been confirmed; the script will
protect that branch. It never deletes a remote branch. Remote deletion always
requires a separate approval and post-delete reachability checks.
