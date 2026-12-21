# Which model should give the verdict

Read this when choosing between Opus 5.6 and Fable 5.2, when picking an effort level,
or when a newer model has shipped and the routing in `SKILL.md` needs rechecking.

## The evidence (2026-12-21)

Score and cost per task by effort level, low → medium → high → xhigh → max. Values were
measured from the pixels of the three charts in Anthropic's
[Opus 5.6 / Sonnet 5.6 launch post](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6),
so treat costs as accurate to about 2%.

**Artificial Analysis Intelligence Index v5.1**

| Model | low | medium | high | xhigh | max |
|---|---|---|---|---|---|
| Opus 5.6 | 59 / $1.68 | 59 / $1.91 | 61 / $2.54 | **62 / $3.95** | 65 / $12.38 |
| Fable 5.2 | 51 / $3.74 | 54 / $4.61 | 58 / $10.99 | 59 / $18.26 | **62 / $32.61** |
| Sonnet 5.6 | 46 / $0.63 | 49 / $0.85 | 54 / $1.60 | 57 / $3.11 | 59 / $8.15 |
| Opus 5.5 | 32 / $1.16 | 45 / $2.91 | 48 / $4.17 | 54 / $7.40 | 55 / $12.22 |

**FrontierCode 2.0 (agentic coding, %)**

| Model | low | medium | high | xhigh | max |
|---|---|---|---|---|---|
| Opus 5.6 | 56.2 / $1.28 | 56.1 / $1.35 | 56.0 / $1.82 | **57.6 / $3.12** | 56.2 / $12.68 |
| Fable 5.2 | 35.3 / $2.10 | 38.8 / $2.48 | 46.2 / $6.73 | **50.2 / $14.19** | 48.2 / $44.74 |
| Sonnet 5.6 | 42.1 / $0.48 | 46.6 / $0.59 | 49.5 / $0.96 | 52.1 / $1.61 | 52.0 / $3.79 |
| Opus 5.5 | 14.8 / $0.75 | 31.4 / $1.70 | 36.3 / $2.42 | 44.7 / $5.19 | 47.3 / $12.87 |

**Computational materials science (Anthropic internal)**

| Model | low | medium | high | xhigh | max |
|---|---|---|---|---|---|
| Opus 5.6 | 45.9 / $0.15 | 46.0 / $0.16 | 47.8 / $0.20 | 49.8 / $0.30 | **56.6 / $3.57** |
| Fable 5.2 | 36.2 / $0.34 | 37.3 / $0.43 | 42.1 / $0.77 | 49.0 / $2.25 | **54.1 / $10.15** |
| Sonnet 5.6 | 35.6 / $0.09 | 37.2 / $0.11 | 39.0 / $0.16 | 41.7 / $0.26 | 45.5 / $0.81 |

Token prices: Opus 5.6 $4 / $20 per MTok, Fable 5.2 $8 / $40, Sonnet 5.6 $2 / $10.

## What follows

- **Opus 5.6 is the default advisor.** It scores above Fable 5.2 at every matching
  effort level on all three charts, at half the token price. Opus at xhigh equals
  Fable's best index score for about an eighth of the cost per task. The launch post's
  comparison table also puts Opus 5.6 ahead of Fable 5.2 on every benchmark where both
  are reported.
- **`xhigh` is the default effort.** For Opus 5.6, `max` costs 3–12× more than
  `xhigh`; it helped on two charts and *lowered* the coding score for both Opus and Fable. Use `max` only when
  the user asks, or for one hard quantitative or scientific question where more thinking
  is the bottleneck.
- **Fable 5.2 is still worth a call** when the user asks for it, or when an Opus 5.6
  verdict failed against reality and a different Claude model is wanted. Anthropic's
  [model guide](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model)
  still recommends Fable for demanding, long-horizon work when Opus 5.6 at `xhigh` or
  `max` falls short on your own evals. That describes long sessions; a 300-word verdict
  is not one.

## How far to trust this

- These are the vendor's launch charts, published the day the models shipped. One of the
  three benchmarks is internal, and the Opus 5.6 / Sonnet 5.6 index costs are Anthropic's
  estimates.
- None of them measures advisory verdicts on a compact brief. They justify a default,
  not a claim that Opus gives better architecture advice.
- In Anthropic's [advisor measurements](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence)
  on the previous generation, Opus 5.5 with a Fable 5.1 advisor gained 1.7 points, at
  the edge of noise, for about 2.1× the cost: roughly what more effort on the executor
  alone would have bought. An advisor can only add what the parent lacks, which is why
  `SKILL.md` consults less when the parent is already top-tier.

Recheck the routing at every model release: both the capability gap and the price ratio
move.
