# Worker economics: the numbers behind the routing table

Read this before changing the worker defaults, or when a newer model ships.

## Cost per task by effort (2026-12-21)

Score / cost per task, measured from the pixels of the charts in Anthropic's
[Opus 5.6 / Sonnet 5.6 launch post](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6)
(costs accurate to about 2%).

| Benchmark | Model | low | medium | high | xhigh | max |
|---|---|---|---|---|---|---|
| AA Intelligence Index v5.1 | Sonnet 5.6 | 46 / $0.63 | 49 / $0.85 | 54 / $1.60 | 57 / $3.11 | 59 / $8.15 |
| | Opus 5.6 | 59 / $1.68 | 59 / $1.91 | 61 / $2.54 | 62 / $3.95 | 65 / $12.38 |
| FrontierCode 2.0 (%) | Sonnet 5.6 | 42.1 / $0.48 | 46.6 / $0.59 | 49.5 / $0.96 | 52.1 / $1.61 | 52.0 / $3.79 |
| | Opus 5.6 | 56.2 / $1.28 | 56.1 / $1.35 | 56.0 / $1.82 | 57.6 / $3.12 | 56.2 / $12.68 |
| Computational materials science | Sonnet 5.6 | 35.6 / $0.09 | 37.2 / $0.11 | 39.0 / $0.16 | 41.7 / $0.26 | 45.5 / $0.81 |
| | Opus 5.6 | 45.9 / $0.15 | 46.0 / $0.16 | 47.8 / $0.20 | 49.8 / $0.30 | 56.6 / $3.57 |

How to read it:

- Sonnet at `low`–`medium` costs 27–62% less per task than Opus at `low`. That is the
  range where a Sonnet worker pays.
- At `high`, Sonnet's cost has caught up with Opus at `low` on two of the three charts
  (it is 25% cheaper on coding), and it scores 5–7 points lower on all three.
- Opus `low` and `medium` are nearly the same point on every chart, so start at `low`.
- Fable 5.2 is above Opus 5.6 in cost and below it in score at every matching level. It
  has no worker role.
- Haiku 5.5 is not on these charts. Its guidance comes from Anthropic's
  [effort guide](https://platform.claude.com/docs/en/build-with-claude/effort) (`medium`
  to start; `low` skips searches in long agent prompts) and from public benchmarks of
  November 2026 that put it far below even Sonnet 5.5 on terminal work
  (Terminal-Bench 4.0: ~36% vs ~64% on Vals AI).

## When delegation pays

From Anthropic's [cost and intelligence guide](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence)
(previous-generation models):

- It came out ahead in two situations only: routine work with a long cost tail, and work
  larger than one context window. On the latter, Opus 5.5 with Sonnet 5.5 subagents cost
  about a third less than Opus 5.5 alone, for about the same score. Fable 5.2 as the
  coordinator cost 19% more than Opus 5.5 and scored about the same.
- When work was one dependent chain, or fit in a single context without a long tail, the
  coordinator's model alone at lower effort won in every case measured.

## Limits

These are vendor charts of reasoning-heavy tasks, not of bulk reading. A reading worker's
bill is mostly input tokens, where Sonnet is 2× and Haiku up to 40× cheaper than Opus, so
the charts understate cheap workers on pure reading and are most relevant to briefs that
need thought. Nobody has yet measured this protocol with 5.6-generation models in Claude
Code.
