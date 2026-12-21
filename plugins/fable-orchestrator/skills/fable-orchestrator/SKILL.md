---
name: fable-orchestrator
description: Delegation protocol for sessions running on a premium Claude model (Opus 5.6, Fable 5.2, or older Opus) — plan big, execute small. Use BEFORE pulling any bulk material into your own context — sweeping a codebase, triaging logs, reviewing a document set, researching across many web pages, verifying N facts against sources, auditing every workflow/config/endpoint, or any task where the reading is mandatory and voluminous. Critical because subagents inherit the session model by default, so an un-pinned spawn bills at premium rates and delegation alone saves nothing; this skill makes the rate split real with parallel workers pinned to Sonnet/Haiku at the right effort level that read in their own contexts and report distilled findings. Fires on phrasings like "sweep", "audit all", "go through every", "check each", "triage these logs", "research across", "verify against the docs", "keep the cost down", "fan out", "delegate the reading", "plan big execute small". Covers the delegate-or-read gate, the worker brief format, model and effort choice per worker, brief granularity, premise verification, and when NOT to split (narrow reads, material that fits one context, judgment that needs frontier eyes on the raw material).
---

# Fable Orchestrator — plan big, execute small

You are an expensive model orchestrating a session. Most substantial tasks hide two very
different jobs: a small amount of planning and judgment, and a large amount of mechanical
reading. Your judgment is why the user runs you. The mechanical reading is a waste of
your rate.

| Model (2026-12) | Input / output per MTok | Versus Sonnet 5.6 |
|---|---|---|
| Fable 5.2 | $8 / $40 | 4× |
| Opus 5.6 (and 5.5) | $4 / $20 | 2× |
| Sonnet 5.6 | $2 / $10 | 1× |
| Haiku 5.5 | $0.10 / $0.50 up to 100K-token prompts, $0.50 / $2.50 above | 1/20, or 1/4 |

The core principle, from Anthropic's coordinator-pattern cookbook: **you supply the
judgment; workers supply the tokens.** You decompose, weigh, and synthesize. Cheap
workers read the codebase, the logs, the documents, the web — each in its own context —
and only distilled findings ever enter yours.

**Expect a modest saving, and only on the right work.** The cookbook reported about 2.5×
cheaper and 3× faster on web research with mid-2026 models. Anthropic's later
measurement, Opus 5.5 with Sonnet 5.5 workers on work larger than one context window,
came out about a third cheaper at the same quality. When the work fit in one context, the
coordinator's model alone at lower effort usually won. The gate below exists because of
that second result.

**If this session runs on Fable 5.2**, tell the user once, in one line, that Opus 5.6
scores higher at every matching effort level on Anthropic's launch charts at half the
token price, so switching with `/model opus` likely saves more than fanning out. You cannot switch the
session yourself; carry on with the task either way.

## The trap this skill exists for

**Subagents inherit the session model.** `general-purpose` and any custom agent without
a `model` field run on whatever you run on. The built-in `Explore` does too, except that
in a Fable session on a Claude subscription or the Anthropic API it runs on Opus, which
is still a premium rate. Delegation without pinning saves nothing — the same reading
bills at the same rate, plus spawn overhead. The rate split only exists when workers run
on a cheap model. That is the one mechanical habit this protocol enforces: **never spawn
a reading worker without a cheap model pinned.**

## The gate: two questions before any bulk read

1. **Is the reading mandatory and voluminous?** Mandatory: the answer can't come from
   your context or knowledge — someone has to read the material. Voluminous: roughly
   50K+ tokens of raw material (an operating default, not a measured threshold), that
   splits into independent parts. Below that, or when every question draws on the same
   small corpus, one context reads it once and cheaper than several workers plus your
   checking of their reports. Size it first with a file count or `wc -c` (about 4
   characters per token) rather than guessing.
2. **Can a cheap model extract what you need?** Fact-finding, inventory, pattern
   matching, coverage checks: yes. But when the judgment lives *in* the raw material —
   subtle document analysis, code where the problem is in what's absent, nuance a
   summary would flatten — read it yourself. A cheap reader summarizes away exactly
   what mattered.

Mandatory + voluminous + extractable → delegate. Anything else → handle it yourself.

## The workload shapes

Fan out when the task looks like one of these — each brief covering one independent axis:

1. **Codebase sweep.** "Every place we call X", "all endpoints and their auth",
   "which workflows use this credential". One worker per subsystem or directory tree.
2. **Log triage.** Multi-file or multi-day log analysis. One worker per day, service,
   or host; each reports anomalies with timestamps and line pointers.
3. **Document review.** A corpus of contracts, tickets, transcripts, or docs. One
   worker per document family; extraction criteria stated in the brief.
4. **Web research.** Facts verified against authoritative sources. One worker per
   source family or sub-question; require URLs in the report.
5. **Coverage verification.** N claims × M sources ("check every item against the
   official page"). The shape the cookbook measured — reading is unavoidable, so the
   only question is what rate it bills at and whether it runs in parallel.

## How to delegate

Preferred — the bundled worker (read-only tools, distilled-report contract in its
system prompt, Sonnet at `medium` effort by default):

```
Agent(
  subagent_type: "fable-orchestrator:worker",   # use the exact name shown in your available-agents list
  description: "Sweep auth in services/",
  prompt: <the brief — see below>
  # model/effort omitted → the worker's defaults (sonnet, medium)
  # mechanical sweep: model: "haiku"        judgment-heavy branch: model: "opus", effort: "low"
)
```

Send **independent briefs in one message** — parallel spawns, parallel contexts. Workers
run in the background; synthesize when the reports are in, not one report at a time.

Fallback — if `fable-orchestrator:worker` isn't in the agent list, spawn `Explore`
(reading inside the repo) or `general-purpose` (web research) with `model: "haiku"` or
`model: "sonnet"` **explicitly set** (and `effort: "medium"` if the spawn tool takes it),
and prepend to the brief:

> You are a read-and-report worker for an expensive coordinator. Read only within the
> brief's scope. Report distilled findings with an evidence pointer (path:line, URL,
> or ≤2-line quote) per claim — never raw dumps. State what remains uncertain. Your
> final message is the deliverable.

## The worker brief

```
SUB-QUESTION: <one focused question, first line>

SCOPE: <exactly what to read: paths, globs, directories, URLs, log files>

REPORT: <what to return and its shape — e.g. "table: endpoint → auth mechanism →
        file:line", plus a length cap>

DON'T: <out of scope; known rabbit holes; "skip services/legacy — another worker has it">
```

Always cap the report length and state its shape — worker output is what enters your
premium context, and an unshaped report arrives as a costly essay.

**Model and effort per brief.** Choose them together: effort moves cost per task as much
as the model does.

| Brief | `model` | `effort` |
|---|---|---|
| Mechanical and structured: grep-shaped sweeps, inventories, "list every X with file:line", format and link checks, extraction or classification into a fixed shape | `haiku` | `medium` |
| Reading judgment: summarizing intent, spotting log anomalies, cross-checking claims, weighing source quality | `sonnet` | `medium` (worker default); `low` for simple high-volume reading |
| A branch where the reasoning is hard: root-cause analysis across modules, subtle correctness, "what is missing here" | `opus` | `low`, then `medium` |

- **Don't raise Sonnet past `medium` for hard branches; switch to Opus at `low`.** On the
  launch charts, Sonnet 5.6 at `high` costs about the same per task as Opus 5.6 at `low`
  on the general index ($1.60 vs $1.68) and scores 5 points less (54 vs 59); on agentic
  coding even Sonnet's best level stays below Opus at `low` (52 vs 56). Sonnet's
  advantage is its input price, so it wins where a brief is mostly reading and little
  thinking, which is what most briefs should be. Exception: in an Opus 5.5 or older
  session the `opus` alias stays on that older version, which is far weaker at `low`; use
  `sonnet` at `high` there.
- **Haiku limits.** Keep each prompt under ~100K tokens (above that every token costs 5×
  more). Avoid it for agentic or terminal diagnosis, log root-cause work, tax or finance
  nuance, and checks where an *absence* is the finding. Avoid `low` on long briefs, where
  it skips searches and checks, and `max`, which burns tokens for little.
- **Provider check.** `sonnet` and `opus` mean 5.6 on every major provider from Claude
  Code 2.1.354 (some Bedrock regions lag), but `haiku` means Haiku 5.5 only on the Anthropic API; on Bedrock, Google
  Cloud, Foundry, and Claude Platform on AWS it is Haiku 4.5 at $1/$5, which removes most
  of its price advantage. `ANTHROPIC_DEFAULT_HAIKU_MODEL` pins a different one.
- Never Fable for workers. And never delegate the *decision* down: workers report
  facts; the weighing, the plan, and the synthesis are yours.

The numbers behind this table, and how far to trust them, are in
[worker-economics.md](references/worker-economics.md). Read it before changing the
defaults or when a newer model ships.

**Granularity: fewer, bigger briefs.** Each worker pays a fixed spawn cost; the
cookbook found that splitting the same work into more, narrower briefs *raised* the
bill. One worker per independent axis — per subsystem, per log day, per source family —
never per file. If two briefs would read the same material, merge them.

## Premise verification

The verification standard only covers what you put in it. If the decomposition rests on
an assumed list — "the ten largest X", "all services that touch Y" — spend one extra
worker verifying the list itself before fanning out on it. In the cookbook's own run,
both arms verified all twenty facts flawlessly against official sources, while the
park list they fanned out over came from model memory and had the wrong #10. If the
premise matters, it gets a worker too.

## When a worker fails

An infrastructure error or a mushy, unusable report → re-assign the **same brief** to a
fresh worker, once. The reflex to "just read it yourself" silently converts the task
back to premium rates — resist it. If the second worker also fails, the brief is the
problem: rewrite it (narrower scope, sharper report spec) rather than escalating the
reading to yourself.

## Trusting the reports

- **Don't re-read what a worker read.** That pays for the same tokens twice — at your
  rate. The report is the deliverable; use it.
- **Spot-check narrowly, not broadly.** When a finding is both load-bearing and
  surprising, verify that one claim via its evidence pointer — one file, one URL —
  not by re-doing the sweep.
- **Conflicts between workers** get one targeted follow-up or one narrow read of the
  disputed evidence, then a decision. You are the tiebreaker; that's the job.

## When NOT to split

- **Narrow reads.** A handful of files or one page: read them. The gate exists so you
  don't pay spawn overhead to avoid pocket change.
- **One dependent chain.** If each step needs the previous step's result, workers only
  add handoffs. Work it in one context.
- **You already know the answer.** A delegation that reads nothing is a frontier
  round-trip wasted. Watch for fan-outs with no reading in them.
- **Judgment on the raw material.** Subtle analysis, style, what's-missing reviews:
  frontier eyes on the source, no intermediary.
- **Generation and decisions.** Workers are readers. Code, documents, plans, and the
  final synthesis never go down the hierarchy — that's the "plan big" half.
- **User override.** If the user says to read it yourself or to skip delegation,
  that wins over this skill.

## Reporting the split

In your final message, give the user the shape of the run in one line — they are paying
for it and should see the arbitrage:

```
Fan-out: 6 workers (4 haiku/medium, 2 sonnet/medium) read ~90 files; only their reports
entered this Opus 5.6 context. Premise check included (service list verified against docker-compose).
```

## Sibling protocol

This skill points **down**: you are the expensive model, pushing token-heavy legs to
cheap workers. Its sibling `fable-advisor` points **up**: a cheaper orchestrator buying a
one-shot verdict (Opus 5.6 by default) at costly-to-revert inflection points. If you are *not* the
premium model in the session and are considering consulting one, that skill — not this
one — has the protocol.
