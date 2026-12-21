# fables

**Advisor and orchestrator protocols for Claude Opus and Fable, GPT-6.3 Astra and Gemini 4 Neon.**

Each plugin is a small fable about using a premium model well, sharing a moral —
*judgment belongs on the strongest model, tokens belong on the cheapest one that can do
the leg.* Same economics, opposite directions:

| Plugin | Direction | For sessions running on | One line |
|---|---|---|---|
| [**fable-advisor**](#fable-advisor-consult-up) | consult **up** | Codex or Claude Code | Buy a compact Opus 5.6 verdict (Fable 5.2 on request) via Claude CLI or a native Claude agent |
| [**fable-orchestrator**](#fable-orchestrator-delegate-down) | delegate **down** | Opus 5.6, Fable 5.2, or another premium Claude model | Plan big, execute small: push bulk reading to cheap parallel workers, keep only distilled findings at premium rates |
| [**astra-advisor**](#astra-advisor-and-astra-orchestrator) | consult **up** | Codex, or Claude Code with Codex CLI | Buy a compact GPT-6.3 Astra verdict through the host-appropriate route |
| [**astra-orchestrator**](#astra-advisor-and-astra-orchestrator) | route **deliberately** | GPT-6.3 Astra in Codex | Use Terra 6.1, Sol 6.2 and Luna 6 readers, selectively use Astra, and keep synthesis with the parent |
| [**gemini-advisor**](#gemini-advisor) | consult **sideways** | Claude Code or Codex, with Antigravity CLI | Buy a cheap cross-vendor Gemini 4 Neon verdict through `agy`, with writes, shell and MCP denied |

Install the Fable plugins in Claude Code:

```
/plugin marketplace add czlonkowski/fables
/plugin install fable-advisor@fables
/plugin install fable-orchestrator@fables
```

### What changed on 2026-12-21 (v0.10.0)

Opus 5.6 and Sonnet 5.6 shipped, and Anthropic's
[launch charts](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6) changed the
premise of both Fable plugins. The names stay; the routing does not.

| AA Intelligence Index v5.1, score / cost per task | low | medium | high | xhigh | max |
|---|---|---|---|---|---|
| Opus 5.6 ($4 / $20 per MTok) | 59 / $1.68 | 59 / $1.91 | 61 / $2.54 | 62 / $3.95 | 65 / $12.38 |
| Fable 5.2 ($8 / $40) | 51 / $3.74 | 54 / $4.61 | 58 / $10.99 | 59 / $18.26 | 62 / $32.61 |
| Sonnet 5.6 ($2 / $10) | 46 / $0.63 | 49 / $0.85 | 54 / $1.60 | 57 / $3.11 | 59 / $8.15 |

- **The default advisor is now Opus 5.6 at `xhigh`.** It scores above Fable 5.2 at every
  matching effort level on all three charts, at half the token price. Ask for Fable by
  name and you still get Fable.
- **An Opus 5.6 or Fable 5.2 session consults less.** The advisor is no longer a stronger
  model there, only a fresh context, so consults are kept for being stuck and for things
  that are hard to undo once they run.
- **Workers are routed by model *and* effort.** Sonnet 5.6 at `high` costs about what
  Opus 5.6 at `low` costs and scores lower, so hard branches go to Opus at `low` instead.
- **The delegation gate is stricter.** Small or shared corpora stay in one context.

Checked on 2026-12-21 with old and new versions in headless Claude Code 2.1.354 sessions,
one run each: every routing decision came out as described above. On the same
architecture task a session cost $0.26 instead of $0.43 with a Sonnet 5.6 parent, and
$0.28 instead of $0.56 with an Opus 5.6 parent, reaching the same decision. A 1.5 MB code
sweep cost about the same with both versions ($2.84 and $2.73). Single runs, so treat the
amounts as indicative.

The numbers were read off the published charts (about 2% accuracy). They are vendor
benchmarks and do not measure advice quality or bulk reading. All three charts are tabulated in
[model-choice.md](plugins/fable-advisor/skills/fable-advisor/references/model-choice.md).

---

## gemini-advisor

**A cross-vendor second opinion at API prices.** The parent (Claude Code or Codex)
writes a compact brief; `scripts/consult.py` runs one Antigravity CLI (`agy`)
print-mode turn on Gemini 4 Neon and returns a ≤300-word verdict plus token usage
and an estimated USD cost. Neither host can pin a Gemini model on a native
sub-agent, so both use the CLI.

| Situation | Model id |
|---|---|
| Default consult | `gemini-4-neon-high` |
| Stuck after 2+ distinct failed fixes, subtle correctness, or the user asks for depth | `gemini-4-neon-xhigh` |
| Narrow reconciliation follow-up | `gemini-4-neon-medium` |
| Carbon, Hydrogen, Argon, low levels | only on explicit request |

Why Neon high: with pay-as-you-go billing every thinking token is paid for. On
Artificial Analysis (checked 2026-12-04) Neon high scores 60, xhigh 62 at ~2.3× the
output tokens, medium 55 at ~0.5×. Carbon high also scores 60 but at about 2.2× the
cost and 2.5× the time; Hydrogen xhigh scores 54 and costs slightly more than
Neon high. The full table and reasoning are in
[model-choice.md](plugins/gemini-advisor/skills/gemini-advisor/references/model-choice.md).

**Safety.** In print mode `agy`'s default auto-approved a file write and a shell
command in testing, and `--mode plan` produces a plan artifact instead of an answer.
The script therefore passes session-only deny rules (`write_file(*)`, `command(*)`,
`mcp(*)`) through `--settings`: denials go back to the model, which keeps reading
and answers. It also checks the model id against `agy models` before the paid call
and never falls back to another model.

**Measured (2026-12-04, agy 1.5.24):** one Neon high consult on the eval-0
architecture fixture: 33.3k input / 7.4k output tokens (6.4k thinking), $0.21
estimated, 5.8 minutes, a committed verdict that refined both offered options.
Every call carries ~14–15k tokens of Antigravity system prompt. Run consults in
the background. The scenarios in `evals/gemini-advisor.json` are unrun
specifications.

Use it from Claude Code:

```text
/plugin install gemini-advisor@fables
```

Then ask for a Gemini second opinion or invoke `/gemini-advisor:gemini-advisor`. In
Codex, this checkout exposes `.agents/skills/gemini-advisor`; use `$gemini-advisor`.
Requires an installed, signed-in `agy` with the Gemini 4 models listed.

---

## astra-advisor and astra-orchestrator

The Astra pair separates compact consultation from scoped reading delegation,
with explicit GPT model selection and separate runtime routes:

| Skill | In Codex | In Claude Code |
|---|---|---|
| `astra-advisor` | Native `gpt-6.3-astra` sub-agent, fresh context, `high` reasoning by default | Authenticated `codex exec --model gpt-6.3-astra`, read-only shell sandbox, ephemeral session |
| `astra-orchestrator` | Astra parent with native Terra 6.1 / Sol 6.2 / Luna 6 workers or a justified Astra branch | Not supported; CLI consultation belongs to the advisor |

The Astra model ID `gpt-6.3-astra` was confirmed on 2026-12-14 by a successful
`codex exec` call on `codex-cli 0.177.4`, whose `--help` the CLI examples were also
checked against ([official OpenAI model
documentation](https://developers.openai.com/api/docs/models/gpt-6.3-astra)); account
access must still be available when invoked. A skill does not switch the parent
model, and a Claude Code agent's model field cannot select a GPT model.

The orchestrator uses Terra 6.1 as the default reader, Sol 6.2 for code analysis,
interpretation and specialist legal/tax/finance research, Luna 6 for mechanical
extraction, and Astra 6.3 for justified difficult branches. Terra 6.1 was chosen
from public benchmarks (2026-11-19): on Vals AI it scores 60.5 on the Vals Index
and 49.5% on Terminal-Bench 4.0, against Sol 6.2's 66.1 / 60.6% and Luna 6's
52.3 / 13.6%, at half Sol's token price; it trails Luna on legal and tax research
and loses its cost edge at `xhigh` and above. Resolve exact model IDs and
supported effort levels from the current native tool. This routing update has not
been runtime-tested.

### Use in Codex

This checkout includes `.agents/skills/astra-advisor` and
`.agents/skills/astra-orchestrator` as relative symlinks to the packaged skills.
Open Codex in this repository (`fable-advisor/`) and invoke:

```text
Use $astra-advisor to review this architecture decision before we implement it.
Use $astra-orchestrator to inventory all API clients and their retry behavior.
```

Codex supports [repository skills and symlinked skill
folders](https://learn.chatgpt.com/docs/build-skills). For another project, copy the
complete desired skill folder from `plugins/<name>/skills/<name>/` into that
project's `.agents/skills/`. Both packages also contain `.codex-plugin/plugin.json`
for Codex plugin distribution. No user-level installation or settings change is
performed by this repository change.

Native delegation explicitly pins model and reasoning and starts with a compact
brief instead of the parent transcript. If native sub-agents are unavailable,
report that limitation; do not start nested CLI workers from Codex. See the
runtime references linked from each skill for the available-tool contract.

### Use the advisor in Claude Code

The Claude Code marketplace includes `astra-advisor` alongside the Fable plugins.
To load the plugin directly from this checkout:

```bash
claude --plugin-dir ./plugins/astra-advisor
```

Or install it from the marketplace:

```text
/plugin marketplace add czlonkowski/fables
/plugin install astra-advisor@fables
```

Invoke `/astra-advisor:astra-advisor` or explicitly ask to use the Astra advisor.
The skill uses your installed, authenticated Codex CLI, passes the compact brief
through stdin, and reads the final verdict file after successful completion. It
does not define a Claude sub-agent with an unsupported GPT model field.

### Protocols and limits

- **Advisor:** default one consult, maximum three executed interactions per task;
  brief under 1,200 words, up to five file pointers, answer under 300 words. The
  parent implements and verifies. Explicit second-opinion requests are honored;
  routine edits and comfort checks do not trigger extra calls.
- **Orchestrator:** keep small shared-corpus work in one parent context. Use
  Luna 6/low for mechanical extraction and Terra 6.1/medium–high for routine
  bounded reading and visual inputs; use Sol 6.2/high for code analysis and
  specialist research, selectively xhigh. Astra/high is a
  starting point for a difficult independent branch or justified evidence review.
  A declared reasoning-gap escalation can consume the brief's single retry;
  access failures do not trigger fallback. At most six worker interactions,
  including retries. Reports carry evidence pointers; the parent verifies and
  decides. Count verification and repair when comparing costs.
- **Host boundaries:** read-only shell sandboxing does not automatically restrict
  every connector. Advisors and workers must not mutate external systems, edit
  project files, or recursively delegate. Respect host permissions and user scope.

These are operating defaults. A 2026-09-14 pilot using older workers (three questions over four source
files, one attempt per configuration) favored one bundled Astra session; among
delegated configurations, Luna/high plus Astra verification cost less than the
prior Luna/low, Terra/medium, Sol/high mix. This does not prove savings on larger
workloads or establish a ranking for Terra 6.1, Luna 6 and Sol 6.2. API prices, subscription usage, caching, reasoning, verification, and
retries affect actual cost; no Fable savings or trigger benchmark is claimed for
Astra. The scenarios in `evals/astra-advisor.json` and
`evals/astra-orchestrator.json` cover consult restraint, exact model selection,
host routing, worker reports, failures, and user overrides. They are evaluation
specifications, not measured GPT behavioral results.

---

## fable-advisor (consult up)

**Buy a top-tier second opinion at decisions that are costly to reverse.**

The parent can run in Codex or Claude Code. It gathers the evidence, implements,
and verifies; the advisor returns a compact verdict. Both consultation routes use
`xhigh` effort by default, with explicit user overrides respected.

| Parent host | Default | When you ask for Fable |
|---|---|---|
| Codex | `claude -p --model claude-opus-5-6 --effort xhigh`, briefing on stdin | `--model claude-fable-5-2` |
| Claude Code | Native `opus-advisor` agent (`claude-opus-5-6`, `effort: xhigh`) | Native `fable-advisor` agent (`fable`, `effort: xhigh`) |

How often it consults depends on the model you are running on:

| Your session | Automatic consults |
|---|---|
| Sonnet, Haiku, Opus 5.5 or older, or a GPT model in Codex | All five triggers below |
| Opus 5.6 or Fable 5.2 | Only when stuck, or before production changes, migrations, client-facing delivery and unattended automation |

### Why

A short independent review can prevent substantial rework. Keep evidence focused,
cap interactions, and leave implementation with the parent. The original pattern
was adapted from [Anthropic's advisor tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/advisor-tool).
Actual cost depends on the selected model, reasoning, runtime context, and account
billing; the older Opus/Fable benchmarks below are historical Claude Code results,
not Codex measurements or a promise of current per-consult pricing.

### Use from Codex

The repository exposes `.agents/skills/fable-advisor` as a relative symlink to the
packaged skill. Open Codex in `fable-advisor/` and ask:

```text
Use $fable-advisor for a second opinion on this architecture before implementation.
```

For use in other projects, install the complete skill folder from
`czlonkowski/fables`, path `plugins/fable-advisor/skills/fable-advisor`, using Codex's
Skill Installer, or copy it into that project's `.agents/skills/fable-advisor/`.
It includes its CLI reference and does not require the Claude plugin to be installed.

The [CLI route](plugins/fable-advisor/skills/fable-advisor/references/codex-cli.md)
uses `claude -p --model claude-opus-5-6 --effort xhigh`, tools disabled, safe mode,
JSON output, and no persisted session. It bounds turns, spend, and runtime, verifies
success and model metadata, and uses a fresh invocation for a justified follow-up.
Codex supplies source excerpts because the default advisor cannot open files.

Checked against [Claude's programmatic-use documentation](https://code.claude.com/docs/en/headless),
[CLI reference](https://code.claude.com/docs/en/cli-reference), and
[model configuration](https://code.claude.com/docs/en/model-config) on 2026-09-07.
`--safe-mode` preserves the normal login; `--bare` skips subscription OAuth/keychain
access. The native agent's `effort` field follows the
[sub-agent documentation](https://code.claude.com/docs/en/sub-agents).

### What's inside

| Component | What it does |
|---|---|
| **Skill** `fable-advisor` | The decision protocol: when to consult (and when not to), hard budget caps, the briefing-packet format, how to weigh the advice |
| **Agent** `opus-advisor` | The default: a Claude Code read-only subagent pinned to `claude-opus-5-6` at `effort: xhigh`, plus a system prompt that enforces terse, committed verdicts (Verdict → Why → Risks → Would change my mind, ≤300 words) |
| **Agent** `fable-advisor` | The same agent on `model: fable`, for explicit Fable requests or a different-model second look |

**Recommended:** add this line to `AGENTS.md` for Codex or `CLAUDE.md` for Claude
Code to make the consultation rule explicit (the trigger benchmarks below cover
Claude Code only):

```
Before committing to any costly-to-revert decision (architecture, DB schema, API/webhook
contracts, technology selection, production migration plans), before starting any
unattended loop/schedule/routine, or when stuck after 2+ failed fix attempts, consult
the fable-advisor skill first.
```

Requirements: authenticated Claude Code with the selected model available: 2.1.354 or
later for Opus 5.6, 2.1.321 or later for Fable 5.2 (`claude update`). The Codex CLI
route was smoke-tested with both.
The native agent stays inside Claude Code; Codex invokes the CLI process instead.

### Making it fire reliably

We benchmarked the skill's triggering on 20 realistic queries (10 should-fire, 10 tricky
near-miss negatives) across four description variants, ~200 runs on Opus in July 2026,
before the 0.5.0 description. Result: **zero
false-fires** in every variant — the skill never triggered on trivial changes, decided
architectures, or questions *about* Fable — but recall on bare decision prompts plateaued
around 50–60% regardless of description wording. The cause is structural: Claude Code
consults skills only for tasks it can't handle alone, and Opus believes (correctly, in a
narrow sense) that it can answer a design question itself. That belief is the exact
failure mode this skill exists to counter.

If you want deterministic triggering, use the one-line `CLAUDE.md` setup above. Naming
it also works: prompts that mention Fable, a "second opinion", or "check with a stronger
model" trigger far more reliably (see Prompts to try below).

### How it works

**The gate — two questions before every consult:**
1. Is this decision costly to revert, or am I genuinely stuck?
2. Is there a real fork in the road, with evidence to weigh?

If either is "no", the orchestrator decides on its own.

**The five triggers:**
1. **Costly-to-revert decision, before building** — architecture, DB schema, API/webhook
   contracts, n8n workflow topology, technology selection
2. **Stuck escalation** — 2+ genuinely different failed attempts, evidence in hand
3. **Plan review** — a draft implementation plan embedding a costly-to-revert choice
4. **Pre-completion review** — before declaring done on production deploys, migrations,
   client-facing deliverables
5. **Unattended-automation design** — before starting a loop, schedule, or routine
   (`/loop`, `/schedule`, `/goal`, cron-style agents) that runs without a human
   watching. A loop multiplies its design flaws — a bad stop condition or interval
   fails on *every* iteration — so the advisor reviews stop conditions, interval-to-change-rate
   match, per-iteration verification, blast radius, and cost per iteration, once,
   before it runs. (Read-only, easily-cancelled polling doesn't need this.)

**The budget (hard rules):**
- Default **one** consult per task, hard cap **three** advisor interactions, any model
- Every consult announced to the user in one line before it happens
- One spawn + at most one reconcile follow-up per question
- Generation work (code, docs, configs, workflows) never goes to the advisor

**The briefing packet:** decision in the first line, options with a stated leaning, hard
constraints, curated evidence, ≤5 file pointers the advisor may read narrowly — and an
explicit answer-format request, because advisor output is the biggest cost driver
(Anthropic measured ~7× output reduction from capping, with no quality loss).

### What a consult looks like

```
Consulting Opus 5.6 on sync architecture (trigger: costly-to-revert, consult 1/3).

→ Opus verdict: nightly batch delta sync; per-document webhooks add SharePoint
  subscription-renewal failure modes your one-person team can't absorb. Revisit if
  freshness requirements drop below 4 hours.
```

### Prompts to try

In the style of the [Claude Code prompt library](https://code.claude.com/docs/en/prompt-library):

```
plan how to migrate our API from REST to gRPC — this is hard to undo once services depend on it, so get a second opinion on the approach before finalizing
```

```
I'm torn between Postgres LISTEN/NOTIFY and a proper queue for job dispatch. decide, and check the decision with Fable before we build around it
```

```
review my deploy plan for Saturday's production migration and fix anything risky before I run it
```

```
I'm about to turn this on for the weekend: /schedule every 15 min, triage new support tickets and reply automatically. get a second opinion on the loop design first — stop conditions, interval, what could go wrong unattended
```

The skill can also trigger without an advisor being named when a task hits a costly-to-revert
decision, a stuck debugging loop, or a pre-production review — but unnamed triggering is
~50–60% reliable in our benchmark. For deterministic behavior, use the one-line
`CLAUDE.md` setup from What's inside.

### Evals

The repo ships the eval scenarios used to develop the skill (`evals/`): an
architecture-decision task (should consult once), a trivial-change task (should not
consult at all), and a production-migration plan review (should consult before
finalizing). Runs compare with-skill vs. no-skill orchestrators on consult discipline,
briefing compactness, and outcome quality.

**Measured results (v0.1, July 2026, Fable advisor, 3 scenarios × with/without skill, Opus orchestrators):**

- Consult discipline was perfect: exactly **1** consult on each costly-to-revert task,
  **0** on the trivial task. Briefings came in at ~511 words — well under budget — and
  every consult was announced to the user with the verdict relayed afterward.
- On the trivial task the skill added **zero overhead** (same duration as baseline,
  ~half the output tokens).
- The consults earned their keep: in the architecture task Fable corrected the polling
  cadence and contributed the failure-mode list; in the migration review it confirmed
  the orchestrator's 8 fixes and **added 3 gaps the orchestrator had missed** (window
  pre-staging, owner-account ordering before credential import, webhook re-registration
  verification).
- Trigger benchmark: ~200 runs across 4 description variants — **zero false-fires**,
  which is why the budget rules can afford to be generous about consulting.

---

## fable-orchestrator (delegate down)

**Plan big, execute small.**

Teaches a session running **on Opus 5.6, Fable 5.2**, or another premium Claude model
to work like the coordinator in
[Anthropic's plan-big-execute-small cookbook](https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_plan_big_execute_small.ipynb):
the premium model plans, decomposes, and synthesizes — but never pulls bulk material into
its own context. Cheap parallel workers (Sonnet/Haiku) do the token-heavy reading in their own
context windows and report back distilled findings.

### Why

Most substantial tasks are two jobs in one: a little judgment and a lot of mechanical
reading. On an Opus 5.6 session both bill at **$4/$20 per MTok** — 2× Sonnet 5.6, 40×
Haiku 5.5 (8× for prompts over 100K tokens) — unless the reading is moved. On Fable 5.2
($8/$40) every gap doubles. (Prices as of 2026-12.)

And there's a trap that makes naive delegation useless: **subagents inherit the session
model.** An un-pinned `general-purpose` spawn runs on whatever the session runs on —
same reading, same premium rate, plus spawn overhead. (`Explore` inherits too, except
that a Fable session on the Anthropic API or a Claude subscription runs it on Opus.) The rate split only
exists when workers are explicitly pinned to a cheap model, which is the one mechanical
habit this skill enforces.

What to expect: the cookbook measured roughly **2.5× cheaper and 3× faster** on web
research against a rigor-matched solo frontier agent. Anthropic's later
[cost guide](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence)
is more sober: about **a third cheaper** at the same score with Opus 5.5 and Sonnet 5.5
workers when the work exceeds one context window, and no gain when it fits in one. The
skill's gate follows the second result.

### What's inside

| Component | What it does |
|---|---|
| **Skill** `fable-orchestrator` | The delegation protocol: the delegate-or-read gate, five workload shapes, the worker brief format, model-tier choice, brief granularity, premise verification, and when NOT to split |
| **Agent** `worker` | A read-only reader (`Read, Grep, Glob, WebFetch, WebSearch`) pinned to `model: sonnet`, `effort: medium` (override per spawn) whose system prompt enforces the distilled-report contract: findings with evidence pointers, never raw dumps |

**Recommended:** for deterministic firing, add this line to your project or global
`CLAUDE.md` (same reasoning as the advisor's — Claude under-consults skills for work it
believes it can do itself, and "just read everything myself" is exactly such work):

```
When this session runs on Opus 5.6, Fable 5.2 or another premium model and a task requires bulk
reading — sweeping code, triaging logs, reviewing documents, researching the web —
consult the fable-orchestrator skill before reading the material yourself.
```

Requirements: Claude Code with Sonnet/Haiku available as subagent models (on the Anthropic API the
`sonnet` alias resolves to Sonnet 5.6 from version 2.1.354 and `haiku` to Haiku 5.5; on
Bedrock, Google Cloud, Foundry and Claude Platform on AWS `haiku` is still Haiku 4.5
unless pinned).

### How it works

**The gate — two questions before any bulk read:**
1. Is the reading mandatory and voluminous (roughly 50K+ tokens in independent parts)?
2. Can a cheap model extract what's needed, or does the judgment live in the raw
   material itself?

Mandatory + voluminous + extractable → fan out. Anything else → the coordinator reads it itself.

**The five workload shapes:** codebase sweep · log triage · document review · web
research · coverage verification (N facts × M sources — the shape the cookbook
measured).

**The worker brief:** `SUB-QUESTION` (one line) / `SCOPE` (exact paths, globs, URLs) /
`REPORT` (shape + length cap — worker output is what enters premium context) / `DON'T`
(out of scope, rabbit holes). Independent briefs go out in one message, in parallel.
Fewer, bigger briefs: each spawn has a floor cost, and the cookbook found
over-splitting *raised* the bill.

**The discipline:**
- `haiku`/`medium` for mechanical sweeps and schema-shaped extraction, `sonnet`/`medium` for reading judgment, `opus`/`low` for the rare hard branch, never Fable for workers
- Decisions, plans, and synthesis never delegated down — workers report facts
- One premise-verification worker when the fan-out rests on an assumed list (the
  cookbook's own run verified 20 facts perfectly against a park list that was wrong)
- Failed worker → re-assign the brief once; don't quietly read it yourself at the premium rate
- Reports are trusted: no re-reading what a worker read, spot-checks only narrow and
  only for load-bearing surprises
- The final message tells the user the shape of the run: how many workers, which
  models, what stayed at premium rates

### What a fan-out looks like

```
Fan-out: 6 workers (4 haiku/medium, 2 sonnet/medium) read ~90 files; only their reports
entered this Opus 5.6 context. Premise check included (service list verified against docker-compose).
```

### Prompts to try

```
audit all ~80 workflows on the n8n instance for hardcoded credentials and http:// endpoints — keep the token bill sane
```

```
go through last week of logs in /var/log/hermes and figure out why memory climbs every night around 02:00
```

```
research current pricing and rate limits for the top 5 managed vector DB providers, verified against official docs (not blog posts), and recommend one for our scale
```

```
sweep the monorepo and inventory every call to the OpenAI API with file:line, model used, and whether it goes through our retry wrapper
```

### Triggering — read this before relying on it

We ran the same 20-query trigger benchmark that shaped `fable-advisor` (10 realistic
bulk-reading tasks that *should* fire, 10 tricky near-misses that shouldn't), 3 probes
each across 5 description variants. Fable wasn't available as the CLI model at test
time, so this ran on **Opus 4.8 as a proxy** — read the numbers as indicative.

- **Zero false-fires (precision 100%) on every variant.** The skill stayed quiet on all
  ten near-misses — single-file reads, "explain the pattern" questions, a
  second-opinion prompt that belongs to `fable-advisor`, and pure generation tasks.
- **Recall was near-zero regardless of wording.** Opus rarely *consulted* the skill on
  genuine bulk-reading tasks, and none of four rewrites moved the needle — the original
  description was kept as best. This is the same structural effect measured for
  `fable-advisor`, and it's stronger here: Claude Code consults a skill only for work
  it can't easily do alone, and "read a pile of files myself" is exactly the work a
  capable model is confident it *can* do. That confidence is the failure mode this
  skill counters — and a stronger model (the real Fable target) tends to under-consult
  *more*, not less.

**So don't rely on unnamed triggering — use the `CLAUDE.md` line above.** It's the
deterministic mechanism; the description's job is mainly to not false-fire, which it
does well. Naming the skill, or flagging cost / "fan out" / "at Fable prices" in the
prompt, also helps.

Full eval scenarios (a coverage-shaped task graded on worker fan-out and rate split, a
narrow task graded on zero overhead) are still planned. The ~2.5×/3×/84–98% figures
above remain the cookbook's, on its web-research workload — not yet re-measured in
Claude Code.

---

## Author

Built by [Romuald Członkowski @aiadvisors](https://aiadvisors.pl/en).

## License

MIT — © 2026 [Romuald Członkowski @aiadvisors](https://aiadvisors.pl/en)
