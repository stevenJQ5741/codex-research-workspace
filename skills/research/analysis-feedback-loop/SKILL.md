---
name: analysis-feedback-loop
description: Run reproducible experimental or model analysis with provenance, formula audits, unit checks, staged outputs, scientific sanity checks, and manuscript-ready handoff. Use for calculations, workbooks, plots, tables, fitting, or updates that must remain traceable to raw sources.
---

# Analysis Feedback Loop

## Depth

Research mode checks source mapping, units and reproducibility. Strict
review additionally recomputes the decisive result independently or checks a
limiting case, tests the most influential assumption where relevant and gives
the discrepancy with its location. Identify missing data rather than claiming
an independent check. For inspection-only work leave files untouched.

## Procedure

For scientific recalculation, changed assumptions, experiment design or model
interpretation, use the theory stage before relying on a result. Keep fixed
arithmetic, literal replotting and trace checks within their stated scope.
Generate only requested or necessary outputs. Do not require a baseline from
a prior project for a new analysis. Use a known limit or independent check.

1. Read `docs/rules/data_management_rules.md` and only the applicable scientific
   rule or project brief.
2. Record input path, role, sample identity, units, sheet or range, missing
   values, expected output, and protected raw files.
3. Classify preprocessing, constants, formulas, normalization, sign conventions,
   fits, and substitutions by evidence source.
4. For an extension, reproduce a recorded baseline value or calculation.
5. Implement rerunnable code with deterministic outputs and preserved
   intermediate audit values.
   Reuse suitable verified scripts. For long unittest output, save the complete
   combined log and process return code, then use
   `scripts/utils/summarize_run_output.py` from the supplied repository root or
   CODEX_RESEARCH_WORKSPACE_ROOT. Validate the shared resource location using the
   repository's `skills/research/manuscript-review/scripts/resolve_workspace.py`.
   Run `--help` for its input contract. Use the reported source lines to inspect
   failures; read the full log for unknown, truncated, or inconsistent results.
   The original scientific inputs and audit values remain the evidence for
   numerical and model decisions.
6. Check dimensions, conversions, signs, mappings, repeated constants, solver
   targets, fit degrees of freedom, ranges, trends, and sensitivity.
7. Generate figures and tables from verified machine-readable results and
   cross-check their labels and reported values.
8. Report inputs, assumptions, baseline, deltas, outputs, limitations, and the
   next validation step.

## Stop conditions

Stop when raw inputs would be overwritten, source identity is ambiguous, a
baseline mismatch is unresolved, dimensions or signs fail, required calibration
is missing, or the available sample size cannot support the intended inference.

## Completion criterion

This skill is complete when:

1. raw inputs are unchanged and provenance is recorded
2. assumptions and evidence classes are explicit
3. the baseline is reproduced or its mismatch is resolved
4. formulas, units, signs, and mappings pass audit
5. results and communication artifacts are reproducible
6. limitations and supported inference strength are stated
