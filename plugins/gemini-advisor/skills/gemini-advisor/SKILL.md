---
name: gemini-advisor
description: Consult Gemini 4 Neon through the Antigravity CLI (agy) for a compact, cross-vendor second opinion on costly-to-revert decisions, architecture forks, stuck debugging after two distinct failed attempts, production plans, or unattended automation design. Use when the user asks for Gemini or Antigravity advice, wants an independent non-Claude check, or the evidence is large or visual (long specs, big logs, screenshots, diagrams). Covers model and reasoning-level choice under API billing, briefing, bounded consults, and weighing the answer; skip routine reversible edits and questions merely about Gemini.
---

# Gemini Advisor

Buy a small amount of Gemini judgment at a decision point. The parent agent
gathers evidence, implements, and verifies; Gemini returns a verdict. Default
advisor: `gemini-4-neon-high`. Honor an explicit user model or level choice; never
silently substitute another model if the requested one is unavailable.

## Choose the model and level

Billing is pay-as-you-go API pricing, so thinking tokens cost money. Neon
dominates the Gemini 4 line for a 300-word verdict (see
[model choice](references/model-choice.md) for the data):

- **`gemini-4-neon-high`** — default for every consult.
- **`gemini-4-neon-xhigh`** — stuck after two or more distinct failed attempts,
  subtle correctness (concurrency, migrations, security, numerical or legal
  reasoning), or the user asks for maximum depth. About 2.3× the thinking tokens
  and twice the wall time for +2 index points.
- **`gemini-4-neon-medium`** — only for a narrow reconciliation follow-up.
- Carbon, Hydrogen, Argon, and low levels: only when the user asks.

A consult costs roughly $0.10–0.30 at high and $0.20–0.60 at xhigh; the script
reports the actual estimate. Expect several minutes per consult (5.8 min measured
at high), so run it in the background.

## Decide whether to consult

Consult when both conditions hold:

1. A wrong decision would cause substantial rework or consequences, or two genuinely
   different fix attempts have failed.
2. There is a real choice, unresolved failure, or concrete residual concern that an
   independent review could resolve.

Useful moments: before committing to architecture, schema or API contracts; before
finalizing a production migration; before declaring consequential work complete;
before starting unattended automation that changes external state or accumulates
cost. For automation, include interval, state/deduplication, verification, stop
conditions, action limits, and expected per-run cost.

Prefer Gemini over the other advisors in this marketplace when an independent,
non-Claude view is the point, when cost matters, or when the evidence is large or
visual (1M-token context; image, video, and audio input). Do not consult several
advisors on the same question unless the user asks for multiple opinions.

Skip mechanical changes, settled choices, a first failed attempt, and easily
cancelled read-only polling. An explicit request for a Gemini second opinion
overrides this gate.

## Bound the exchange

- Default to one consult per task, maximum three executed interactions, counting
  follow-ups. At most one reconciliation follow-up per question.
- Announce each interaction before it runs:
  `Consulting Gemini 4 Neon (high) on <decision> (trigger: <reason>, interaction 1/3).`
- Aim for an 800-word brief; stay below 1,200 words including excerpts. Up to five
  precise file pointers; Gemini can read them itself. Request under 300 words back.
- Batch related questions. Follow up only for new evidence or a specific conflict;
  do not retry until the advisor agrees. Stop at the cap and explain open gaps.
- Respect any user spend or time limit.

## Prepare the brief

```text
DECISION: <one focused question>
CONTEXT: <what is being built and for whom>
OPTIONS: <A/B with real tradeoffs; include your leaning and why>
CONSTRAINTS: <hard requirements, existing infrastructure, team, deadline>
EVIDENCE: <observed facts, exact errors, relevant excerpts>
FILES: <up to five absolute paths, line ranges, and why they matter>
ANSWER: Verdict / Why / Risks / Would change my mind; under 300 words.
```

For debugging, replace OPTIONS with ATTEMPTS and what each ruled out. For
completion review, use WHAT CHANGED, HOW VERIFIED, and SPECIFIC WORRIES. Do not
send the conversation, whole files, or secrets when an excerpt or pointer suffices.

## Dispatch

Follow [the runtime instructions](references/runtime.md): write the brief to a
task-specific temp file and run `scripts/consult.py` with the target project as
`--project`. The script prepends [the advisor prompt](references/advisor.md),
denies writes, shell, and MCP for the session, checks the model id, and fails
loudly instead of returning an empty or partial verdict.

Respect the user's instruction to skip delegation or require approval. If `agy`
is missing, signed out, or the model is unavailable, report it and continue the
parent task without claiming a review.

## Use the answer

Treat the verdict as advice. Check decisive claims against the evidence, resolve a
material contradiction with one narrow follow-up or source read, and make the final
call yourself. Explain any reasoned disagreement. A review does not authorize a
deployment, publication, or other action outside the user's scope.

Tell the user the model and level consulted, the verdict, what changed because of
it, and the estimated cost from the script. Never present a failed invocation as a
completed review.
