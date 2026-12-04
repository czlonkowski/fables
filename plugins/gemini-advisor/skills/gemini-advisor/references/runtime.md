# Running the Gemini consult through the Antigravity CLI

Neither Claude Code nor Codex can select a Gemini model for a native sub-agent, so
both hosts start a separate `agy` process. Checked on 2026-12-04 against
Antigravity CLI 1.5.24 (`agy --help`, `agy models`).

## Prerequisites

- `agy` on PATH, signed in, with the Gemini 4 models listed by `agy models`.
- Billing goes to whatever the CLI is configured with (for API billing, a GCP
  project in `~/.gemini/antigravity-cli/settings.json`). `agy usage` may report no
  quota summary on API billing; that is not an error.

## Invoke

Write the completed brief (without the advisor preamble; the script prepends
`advisor.md`) to a task-specific temporary directory, then run from the skill
directory:

```bash
python3 scripts/consult.py \
  --brief "$task_tmp/brief-1.txt" \
  --out "$task_tmp/verdict-1.md" \
  --project "$task_project" \
  --model gemini-4-neon-high
```

`task_project` is the absolute path of the repository the advisor may read; it
becomes the CLI's working directory and workspace. Add `--add-dir <abs path>` for
another readable directory. Use a unique `--out` per interaction.

On success the script writes the verdict to `--out`, a record to
`<out>.json`, and prints a one-line JSON summary: status, `conversation_id`,
duration, token usage, `estimated_cost_usd`, and any `denied_actions`. On
failure it exits nonzero, writes the record, and leaves no verdict file.

Consults are slow: the first live Neon high consult (one 320-word spec file to
read) took 5.8 minutes. Timeouts default to 720 s for `high`, 1,200 s for `xhigh`,
and 480 s for `medium`. In Claude Code the Bash tool's foreground limit is 600 s,
so run every consult with `run_in_background` and wait for its completion notice;
do not poll. Continue independent work meanwhile.

## What the script enforces

- Session-only `--settings` deny rules `write_file(*)`, `command(*)`, `mcp(*)`.
  Verified: denied calls return an error to the model and the turn continues;
  files are untouched. File reads and web page reads stay available.
- Why not `--mode plan`: plan mode writes a plan artifact and replies "plan
  prepared" instead of answering, and a denied write ends the turn with an empty
  response. Why not the default without rules: in print mode it auto-approved a
  file write and `touch` outside the workspace in testing.
- `--disable-slash-commands` so a brief line starting with `/` is not expanded.
- Prompt passed as one argv element (`--print=<text>`), never through shell
  interpolation. `agy -p` does not read the prompt from stdin.
- Model id checked against `agy models` before the paid call; no fallback model.
- Success requires exit 0, `status: SUCCESS`, and a nonempty response.

Not constrained: the CLI can still load global and workspace customizations (for
example `~/.gemini/GEMINI.md`, workspace rules, skills), and it saves the
conversation locally under `~/.gemini/antigravity-cli/` (no ephemeral flag;
`agy conversations clean` prunes them). Keep secrets out of the brief and out of
files the advisor is pointed at.

## Follow-ups

A justified follow-up resumes the same conversation so Gemini keeps the evidence
it already read (billed at the cached rate):

```bash
python3 scripts/consult.py --conversation "$conversation_id" \
  --brief "$task_tmp/followup-2.txt" --out "$task_tmp/verdict-2.md" \
  --project "$task_project" --model gemini-4-neon-medium --no-preamble
```

Send only the new evidence or the specific conflict. It counts as another
interaction within the three-interaction cap.

## Failures

On a model, access, quota, timeout, or empty-response failure: stop, report the
error from the record, and continue the parent task without claiming a review.
Do not retry automatically on a paid route and do not switch to another model or
advisor unless the user asks.
