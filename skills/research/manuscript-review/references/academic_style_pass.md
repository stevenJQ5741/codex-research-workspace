# Academic revision inside manuscript review

Read the repository's manuscript writing rules first. Apply these examples when
the existing task includes academic wording. Revision depth comes from the
request and locked content recorded in step 2. Review-only returns findings;
cleanup changes the specific defect; authorized polish may improve flow.

| Original issue | Treatment |
| --- | --- |
| “通过全面而深入的实验，开辟了新的道路” | Remove empty evaluation when authorized. Preserve the concrete result and its source. |
| “显著提高强度” | Locate the group, metric and comparison. Keep statistical significance when the stated test supports it. Record a missing source for review. |
| “The fracture pattern may indicate interfacial debonding.” | Preserve the uncertainty and interpretation. Changing this to a demonstrated mechanism requires evidence review. |
| “In recent years … has attracted increasing attention.” | Use the actual technical context and research gap when supplied; flag the missing information if it is needed. |
| A 组 20 MPa、B 组 35 MPa | Check group-value relationships in changed sentences. Counting values alone can miss a swap. |

Use an author's approved sample as a guide to sentence length and terminology.
For applications, use the target brief to distinguish ambition and feasibility
from completed results. Keep these checks within the current writing task.

## Comparing authorized edits

Use the bundled script from this Skill's own directory, including after isolated
installation. Python 3.9+ and its standard library are sufficient.

```powershell
python <skill-directory>/scripts/check_revision.py original.txt revised.txt
python <skill-directory>/scripts/check_revision.py original.md revised.md --protect-paragraph 2
```

It emits JSON to stdout. Exit 0 means the decoded text is identical, exit 1 means
changes require review, and exit 2 means input or configuration failed. Save the
JSON outside the input files. Paragraphs are nonempty blocks separated by blank
lines, numbered from 1. Protection uses fixed ordinal paragraph slots and exact
decoded text, including indentation, line endings and adjacent blank separators.
Changing the paragraph count flags every selected slot for identity review.
This conservative policy can flag a legitimate insertion elsewhere; review the
reported reasons and re-establish the intended locked passages after structural
edits. Edits to an earlier paragraph's length alone do not shift slot identity.
The separate lossless text_edits list includes separator-only changes and source
character ranges. A nonempty unlocalized_change requires manual examination.

High-priority lexical checks include numbers next to CJK text, composition
bases (wt%, vol%, mol%, mass%), thermal and interface units, directional verbs,
significance terms and numerical bounds. Inspect the named group and the
full sentence. A punctuation change, markup or a non-statistical use of
“significant” can trigger a flag. Unchanged token lists cannot prove unchanged
meaning. The comparator never certifies semantics.

Coverage includes UTF-8 .txt, .md and .tex, changed blocks, number order, a small
unit vocabulary, conventional LaTeX citation/reference commands and math
delimiters, and a small bilingual vocabulary of qualifiers and evidence verbs.
All changed blocks remain visible even if no technical pattern matches. The
flags direct review; they do not establish preserved scientific meaning.
Changes to a limited vocabulary of negation and scope terms such as not, no,
without, only, except, 不, 未, 无 and 仅 carry high priority and set
priority_review. Read the whole changed sentence to determine the scope of the
negation; an unchanged token list can still conceal a change in meaning.
Unsupported macros, citation styles, arbitrary units, cross-paragraph entities,
and semantic equivalence need manual review. DOCX/PDF inputs are rejected.
Extracted Word text needs a recorded paragraph mapping; formulas, fields,
embedded charts and layout require the existing document checks.

## Shared repository resources from an installed Skill

Run this Skill's bundled `scripts/resolve_workspace.py --root <repository>` when
an explicit repository location is supplied. Otherwise the resolver uses
`CODEX_RESEARCH_WORKSPACE_ROOT`, then its own script ancestors. It never changes
the environment. An invalid configured location reports workspace_unavailable
and exit 2, so a stale installation cannot silently select a different checkout.
Use the returned writing_rules and log_summary paths for shared resources.
The text comparison tool remains independently runnable if shared rules cannot
be located; report which requested workflow dependencies are unavailable.
