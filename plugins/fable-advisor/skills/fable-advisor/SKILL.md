---
name: fable-advisor
description: Get a compact strategic second opinion from a top-tier Claude advisor (Opus 5.6 by default, Fable 5.2 on request) in Codex or Claude Code. Use before costly-to-revert architecture, schema, API, migration, or unattended-automation decisions; after two distinct failed fix attempts; for consequential plan or completion review; or when the user explicitly asks for Fable advice, an Opus verdict, or a second opinion from a stronger model. Codex invokes claude -p with an explicit model; Claude Code uses native advisor agents. Covers which model to consult from which parent, compact evidence packets, three-interaction budgets, and weighing the verdict. Skip routine reversible edits and questions merely about Fable or Opus.
---

# Fable Advisor — the expensive-consultant protocol

You are a Codex or Claude Code orchestrator consulting a top-tier Claude model. Keep
the consult small: the advisor supplies a verdict; the parent gathers evidence, builds,
and verifies.

The core principle, borrowed from Anthropic's advisor-tool design: **the advisor supplies
the judgment; you supply the tokens.** It decides or reviews; you explore, build, write,
and test. Never hand it generation work.

## Which model to consult

The skill is named after Fable, but as of 2026-12-21 the default advisor is **Opus 5.6
at `xhigh`**: it scores above Fable 5.2 at every effort level on the published charts, at
half the token price. An advisor can only add what the parent lacks, so the parent model
decides how much a consult is worth:

| You are running on | Consult | When |
|---|---|---|
| Sonnet, Haiku, Opus 5.5 or older, or a GPT model in Codex | Opus 5.6, `xhigh` | Any of the five triggers below |
| Opus 5.6 or Fable 5.2 | Opus 5.6, `xhigh` | Only when stuck (trigger 2), or before something that is hard to undo once it runs: production changes, data migrations, client-facing delivery, unattended automation. Decide design questions yourself |
| Any model, and the user named an advisor | The model they named | Whenever they ask |

On the second row you are buying a fresh context and deeper thinking on one decision, not
a smarter model. That is useful for catching what a long session stopped seeing, and
poor value for a choice you can already reason through. If the session itself already
runs at `xhigh` or `max`, only the fresh context is left, so reserve it for trigger 2 and
the riskiest runs.

Use Fable 5.2 when the user asks for it, or when an Opus 5.6 verdict failed against
reality and you want a different model's view. For a view from outside the Claude family,
use the sibling `gemini-advisor` or `astra-advisor` skills if installed. Do not stack
advisors on one question unless the user asks. Scores, costs per effort level, and the
limits of that evidence are in [model-choice.md](references/model-choice.md); read it
before overriding the default model or effort, or if a newer model has shipped.

## The gate: two questions before every consult

1. **Is this decision costly to revert, or am I genuinely stuck?** If a wrong call costs
   under an hour of rework, decide yourself — you are a highly capable model; that is why
   you are the orchestrator.
2. **Is there a real fork in the road?** An advisor adds value when there are competing options
   with evidence to weigh, or a failure you can't explain. If you already know the answer
   and want confirmation, that's a comfort consult — skip it.

If either answer is "no", skip an automatic consult. Honor an explicit request for
a second opinion even if the parent already runs on a premium model.

## The five triggers

Consult when one of these fires, within the parent-model limits above — and orient first (read the key files, gather the
constraints) so the briefing contains evidence. A consult without evidence buys generic
advice at premium prices.

1. **Costly-to-revert decision, before building.** Architecture, DB schema, data models,
   API and webhook contracts, n8n workflow topology (trigger strategy, batch-vs-event,
   sub-workflow boundaries), queue-vs-single-instance, technology/vendor selection.
   Timing: after orientation, before the first substantive write.
2. **Stuck escalation.** Two or more *genuinely different* failed attempts, recurring
   errors, or results that don't fit your model of the problem. Bring the failure
   evidence — exact errors, what you tried, what each attempt disproved.
3. **Plan review.** When you've drafted an implementation plan for a non-trivial task
   (including in plan mode, before ExitPlanMode) and the plan embeds a costly-to-revert
   choice, have the advisor critique the draft before presenting it.
4. **Pre-completion review.** Before declaring done on hard-to-revert deliverables:
   production deploys, data migrations, anything client-facing. Include what was built,
   how you verified it, and your specific residual worries.
5. **Unattended-automation design.** Before starting a loop, schedule, or routine that
   runs without a human watching — `/loop`, `/schedule`, `/goal` with a high turn cap,
   cron-style agents, proactive workflows. A loop multiplies its design flaws: a bad
   stop condition or interval doesn't fail once, it fails every iteration until someone
   notices, and token spend scales with frequency × iterations. One review before it
   starts is the cheapest point of intervention. Have the advisor check: stop conditions
   (deterministic and reachable?), trigger and interval (matched to how fast the
   watched thing actually changes?), per-iteration verification, cost per iteration ×
   frequency (model choice per stage — cheap models for mechanical work, judgment
   escalated), blast radius (what it writes to external systems unattended;
   idempotency, dedup/state between runs), and silent-failure modes (stalls, drift,
   runaway growth).

## When NOT to consult

- Easily reversed work: renames, refactors within a file, adding a flag, styling, copy.
- Decisions already made — by the user, by repo convention, by AGENTS.md / CLAUDE.md, or by memory.
- Routine implementation where the path is clear, however long it is.
- Generation of any kind: code, documents, configs, workflows. If you're tempted to ask
  the advisor to "write" something, that's your job.
- A first failed attempt. Try a genuinely different approach before escalating.
- A low-stakes, easily-cancelled loop: read-only polling ("check deploy status every
  5 min") needs no review — cancelling a loop is free. Consult only when the routine
  acts on external systems unattended, or cost per iteration × frequency is material.
- To offload thinking you haven't done yet. An advisor amplifies a well-framed question and
  wastes money on a vague one.

## Budget rules (hard)

- **Default one consult per task. Hard cap: three executed advisor interactions per task**
  (any model; native spawns, CLI invocations, and follow-ups combined; attempts rejected before
  model execution do not count).
  Needing a fourth means the problem is misframed — say so to the user instead of
  consulting again.
- **Announce every consult** in one line before invoking, so the user sees the spend:
  `Consulting Opus 5.6 on <decision> (trigger: <which>, consult 1/3).` Name the model
  actually used.
- **Batch questions.** If several decisions are pending in one task, one consult covering
  all of them beats several small ones — the briefing context is shared.
- **Cap the exchange.** One spawn plus at most one reconcile follow-up per question.
  The advisor is a consultant, not a pair-programming partner.
- **Respect user overrides.** If the user says to skip consults, or to always ask first,
  that wins over this skill.
- This budget covers advice only. It does not license premium models for ordinary
  subagents (exploration, review fan-outs); that routing belongs to `fable-orchestrator`.

## How to consult

Route by the parent host:

- **Codex:** use `claude -p`, not a Codex native sub-agent with a Claude model name.
  Read [the Codex CLI route](references/codex-cli.md) for the exact command, tool
  isolation, result checks, and fresh-invocation follow-ups. No Claude plugin install
  is required: the skill folder contains everything needed to construct the brief.
- **Claude Code:** use the native agents below, and record the actual model when
  available. Opus 5.6 needs Claude Code 2.1.354 or later.

### Claude Code native agent

Preferred — a dedicated advisor agent (read-only tools, verdict-format discipline
built into its system prompt, model and `effort: xhigh` in its definition):

```
Agent(
  subagent_type: "fable-advisor:opus-advisor",  # default; "fable-advisor:fable-advisor" for Fable
  name: "advisor-consult-1",          # so you can SendMessage a follow-up
  description: "Opus consult: <topic>",
  prompt: <briefing packet — see below>,
  run_in_background: false            # the verdict blocks your next step
)
```

If the spawn is rejected because of the `name` parameter (this happens when you are
yourself a subagent — named spawns are top-level-only), retry the same call without
`name`; follow-ups then need a fresh spawn carrying a one-paragraph recap instead of
SendMessage. A rejected spawn that never executed does not count against the budget.

Leave `model` out: the agent definitions pin it, and a spawn-time value would override
the pin. `opus-advisor` pins the full ID `claude-opus-5-6` because the `opus` alias
follows the parent's version when the parent is itself an Opus, so an Opus 5.5 session
would get Opus 5.5 advice. On Bedrock or another provider that uses different model IDs,
pass `model: "opus"` at spawn time instead.

Fallback — if the agent you want is not in the available agent list (agents may also be
listed without the plugin prefix), spawn `general-purpose` with `model: "opus"` (or
`"fable"`) and `effort: "xhigh"`. If the spawn schema has no effort field, say that the
consult ran at the default effort; a request in the prompt does not change it. Prepend
this preamble to the briefing:

> You are a one-shot strategic advisor to a capable orchestrator that does all the
> building itself. Supply judgment, not artifacts: no code beyond 10-line sketches, no
> documents. Answer with: **Verdict** (1–3 committed sentences) → **Why** (load-bearing
> reasons only) → **Risks** (top 2–3 of your recommendation) → **Would change my mind**
> (1–2 specific pieces of evidence). Stay under 300 words. Only read the named files,
> and narrowly, if the briefing is insufficient. Your final message is the deliverable.

Follow-ups: `SendMessage` to the named agent — its context is intact, so send only the
new information, never a re-briefing.

## The briefing packet

Curate the briefing rather than forwarding the parent transcript. Aim for 800 words,
with a 1,200-word ceiling including excerpts. Native advisors can read named files
narrowly. The default Codex CLI route has no tools: include decisive excerpts and
label paths as evidence citations, not requests to open files. Runtime system
context may still be added; a fresh process is not a zero-overhead prompt.

```
DECISION: <the question, one sentence, first line>

CONTEXT: <2–4 sentences: what's being built, for whom, where it runs>

OPTIONS:
  A. <option> — <main pro / main con as you see it>
  B. <option> — <...>
  My leaning: <X, because Y>          # always state a leaning; it sharpens the advice

CONSTRAINTS: <the hard ones only: budget, existing infra, rate limits, deadline, team>

EVIDENCE: <the facts that matter: key excerpts, numbers, exact error output,
           what failed attempts disproved>

FILES (native: read narrowly if needed; tools-disabled CLI: citations only):
  <path> — <one line on what's in it and why it's relevant>   # ≤5 files

ANSWER FORMAT: Verdict first, then top risks, then what would change your mind.
Under 300 words.
```

For **stuck escalation**, replace OPTIONS with ATTEMPTS (what you tried, exact result,
what each ruled out). For **pre-completion review**, replace OPTIONS with WHAT WAS BUILT
+ HOW VERIFIED + SPECIFIC WORRIES. For **loop/schedule design**, replace OPTIONS with
LOOP DESIGN: the trigger and interval, the prompt each run executes, stop criteria,
per-iteration verification, model and turn caps, expected cost per iteration, and every
external system it touches unattended.

Always state the decision in the first line and always request the answer format —
output is the consult's biggest cost driver, and Anthropic's testing showed capping
advisor output ~7× lost no measurable quality.

## Treating the advice

- **Give it serious weight** — it's what you paid for. Don't relitigate it internally
  without new evidence.
- **Empirical evidence beats advice.** If you follow a recommendation and it fails
  against reality (the file says X, the API returns Y), adapt. But a passing self-test
  is not evidence the advice was wrong — it may check something your test doesn't.
- **Conflicts get one reconcile call, not a silent switch.** If your evidence points one
  way and the advisor points another, send the named native advisor one focused follow-up,
  or make one fresh CLI invocation with the prior verdict and new evidence. Ask which
  constraint breaks the tie. Count either route within the same interaction cap.
- **The advisor can reject the menu.** If it says all your options are bad and names a better
  one, take that seriously — it's the highest-value outcome a consult can produce.

## Reporting back

In your final message to the user, include: which model was consulted (and how many
times), its verdict in one or two sentences, and whether you followed it — with the
reason if you didn't. The user is paying for these consults; they should always be able
to see what they bought.
