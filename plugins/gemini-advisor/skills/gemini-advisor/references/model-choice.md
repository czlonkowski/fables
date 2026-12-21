# Choosing the Gemini model and reasoning level

Billing assumption: pay-as-you-go Gemini API prices (no AI Pro/Ultra plan), so
every token, including thinking tokens, is billed. Data from Artificial Analysis
model pages and Google's Gemini 4 comparison table, checked 2026-12-04.

| Model / level | AA Intelligence | Output tokens to run AA index | Time per AA task | TTFT | Price in / out per 1M |
|---|---|---|---|---|---|
| Neon xhigh | 62 | 283M | 26.4 min | 59 s | $3 / $15 |
| **Neon high (default)** | **60** | **123M** | **15.4 min** | **31 s** | $3 / $15 |
| Neon medium | 55 | 63M | 8.7 min | 26 s | $3 / $15 |
| Neon low | 44 | 28M | 3.9 min | 18 s | $3 / $15 |
| Carbon high | 60 | 205M | 39.2 min | 89 s | $4 / $20 |
| Carbon medium (its default) | 58 | 124M | 32.8 min | 27 s | $4 / $20 |
| Hydrogen xhigh | 54 | 304M | 15.6 min | 44 s | $1.50 / $7.50 |
| Hydrogen high | 51 | 110M | 8.9 min | 18 s | $1.50 / $7.50 |

All have a 1M-token context and a 95% cached-input discount.

## Relative cost of a reasoning-heavy answer

Output tokens to run the index times the output price, normalized to Neon high (=1.0):

- Neon xhigh ≈ 2.3× for +2 points; Neon medium ≈ 0.5× for −5 points.
- Carbon high ≈ 2.2× and Carbon medium ≈ 1.3× for equal or lower scores, and
  2–3× slower. Carbon's edge is long-horizon autonomous work, not a 300-word verdict.
- Hydrogen xhigh ≈ 1.15× for −6 points: dominated. Hydrogen high ≈ 0.45× for −9.

## Routing rule

| Situation | Model id |
|---|---|
| Default consult: architecture, schema, API contract, plan or completion review, automation design | `gemini-4-neon-high` |
| Stuck after 2+ distinct failed attempts; subtle correctness (concurrency, data migration, security, numerical or legal reasoning); the user asks for maximum depth | `gemini-4-neon-xhigh` |
| Narrow reconciliation follow-up that checks one fact or one conflict | `gemini-4-neon-medium` |
| Explicit user request only | `gemini-4-carbon-*`, `gemini-4-hydrogen-*`, other ids |

Never use low levels for a consult: the drop (44 for Neon low) removes the
reason to ask. Never silently downgrade on an access or quota error.

## What one consult costs (estimate)

Measured on agy 1.5.24: each print-mode call carries about 14–15k input tokens of
Antigravity system prompt before the brief. A typical consult is 16–40k input
tokens (brief plus any files the advisor reads) and 3–15k output tokens at high:

- Neon high: about $0.10–0.30 per consult. First live consult (2026-12-04,
  eval-0 architecture fixture): 33.3k input, 7.4k output of which 6.4k thinking,
  $0.21 estimated, 5.8 minutes.
- Neon xhigh: about $0.20–0.60 per consult and roughly twice the wall time.

`scripts/consult.py` records the real usage and an estimated USD cost for every
call; report that figure instead of these ranges once you have it. Follow-ups
that resume the conversation reread earlier context at the cached rate.

## Where Gemini adds value next to Fable and Astra

- Independent lineage: a different model family finds different blind spots
  than the Claude parent. Prefer it when the parent wants a cross-vendor check.
- Price is no longer a reason on its own. Neon is about 2.7× cheaper per token than Fable
  5.2, but Opus 5.6 ($4 / $20), the `fable-advisor` default since 2026-12-21, costs less
  per task for an equal or higher score: on AA Index v5.1 Opus 5.6 at medium scores 59 for
  about $1.91 and Neon's best level 59 for about $7.51 (read from Anthropic's launch
  chart). That chart uses a newer index version than the table above, so do not mix the
  two sets of scores.
- Context and modality: 1M tokens and image/video/audio input make it the right
  advisor when the evidence is a long spec, a large log, or screenshots/diagrams.
- Do not stack advisors on one question (Gemini, then Fable, then Astra) unless the
  user asks for several opinions.
