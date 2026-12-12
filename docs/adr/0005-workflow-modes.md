# 0005 — Select workflow depth per request

## Status

V0.3 established the depth and stage rules below. V0.3.1 retains those
rules and supersedes the opt-in receipt with [ADR 0006](0006-mode-markers-and-receipts.md).

## Decision

Expose all 17 descriptions. Ordinary work can use zero research Skills. Select
the lightest adequate mode using [ask-jiang](../../skills/router/ask-jiang/SKILL.md)
for mixed or high-consequence decisions. A clear bounded task may go straight
to its specialist. The router leaves the active set after choosing a route.
Within one stage allow a single primary and at most two necessary supports.
Advance to the next stage with the minimum sufficient evidence and unresolved
conditions. Do not split work solely to evade the budget.

Resolve routine choices from current evidence and existing authority. Escalate
only the affected decision when methods, cost, evidence or permissions require
a user choice. Never infer new permissions from mode or discovery.

Historical V0.3 behavior (superseded in V0.3.1) required an explicit request
or agreed evaluation for a receipt. Keep scientific provenance independent.

## Consequences

Depth, prose length and the existing S0/S1/S2 theory decision are separate.
No new specialist, model-level hook, usage telemetry or global installation is
introduced. Validate human action classification separately from the planner,
discovery separately from selection, and scientific quality on authorized work.
