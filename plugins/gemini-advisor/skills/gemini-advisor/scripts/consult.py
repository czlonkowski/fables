#!/usr/bin/env python3
"""Run one read-only Gemini advisor consult through the Antigravity CLI (agy).

Builds the prompt from the advisor preamble plus a brief file, runs `agy` in print
mode with session-only deny rules (no writes, no shell, no MCP), validates the
result, and writes the verdict and a usage/cost record. Exit status is nonzero
on any failure; a failed run never produces a verdict file.
"""

import argparse
import json
import pathlib
import shutil
import subprocess
import sys

SKILL_DIR = pathlib.Path(__file__).resolve().parent.parent
PREAMBLE = SKILL_DIR / "references" / "advisor.md"

# Session-only settings: never saved. Denied tools return an error to the model
# and the turn continues; reads (files, web pages) stay allowed.
DENY_SETTINGS = {"permissions": {"deny": ["write_file(*)", "command(*)", "mcp(*)"]}}

# USD per 1M tokens (Gemini API list prices, checked 2026-12-04). Cached input is
# billed at 5% of the input price. Output tokens from agy include thinking tokens.
PRICES = {
    "gemini-4-neon": (3.00, 15.00),
    "gemini-4-carbon": (4.00, 20.00),
    "gemini-4-hydrogen": (1.50, 7.50),
    "gemini-4-argon": (4.00, 20.00),
}
CACHE_FACTOR = 0.05

DEFAULT_MODEL = "gemini-4-neon-high"
DEFAULT_TIMEOUT = {"xhigh": 1200, "high": 720, "medium": 480}


def family(model):
    for name in PRICES:
        if model.startswith(name):
            return name
    return None


def estimate_cost(model, usage):
    fam = family(model)
    if not fam or not usage:
        return None
    price_in, price_out = PRICES[fam]
    uncached = usage.get("input_tokens", 0)
    cached = usage.get("cache_read_tokens", 0)
    output = usage.get("output_tokens", 0)
    usd = (uncached * price_in + cached * price_in * CACHE_FACTOR + output * price_out) / 1e6
    return round(usd, 4)


def available_models(agy):
    proc = subprocess.run([agy, "models"], capture_output=True, text=True, timeout=60)
    ids = set()
    for line in proc.stdout.splitlines():
        first = line.split("\t", 1)[0].strip()
        if first and not first.endswith("..."):
            ids.add(first)
    return ids


def fail(msg, code=1):
    print(f"gemini-advisor: {msg}", file=sys.stderr)
    sys.exit(code)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--brief", required=True, help="file with the completed briefing packet")
    ap.add_argument("--out", required=True, help="verdict output file (unique per interaction)")
    ap.add_argument("--project", required=True, help="absolute path of the project the advisor may read")
    ap.add_argument("--model", default=DEFAULT_MODEL, help=f"agy model id (default {DEFAULT_MODEL})")
    ap.add_argument("--timeout", type=int, help="wall-clock seconds (default 720 high, 1200 xhigh, 480 medium)")
    ap.add_argument("--conversation", help="resume this agy conversation id for a follow-up")
    ap.add_argument("--add-dir", action="append", default=[], help="extra readable directory")
    ap.add_argument("--no-preamble", action="store_true", help="brief already contains the advisor prompt")
    ap.add_argument("--skip-model-check", action="store_true")
    args = ap.parse_args()

    agy = shutil.which("agy")
    if not agy:
        fail("agy (Antigravity CLI) not found on PATH; install and sign in first", 3)

    project = pathlib.Path(args.project)
    if not project.is_absolute() or not project.is_dir():
        fail(f"--project must be an existing absolute directory: {project}", 2)

    brief = pathlib.Path(args.brief).read_text(encoding="utf-8").strip()
    if not brief:
        fail("brief is empty", 2)
    prompt = brief if args.no_preamble else PREAMBLE.read_text(encoding="utf-8").strip() + "\n\n---\n\n" + brief

    if not args.skip_model_check and args.model not in available_models(agy):
        fail(f"model {args.model!r} is not offered by `agy models` for this account; no fallback attempted", 4)

    level = args.model.rsplit("-", 1)[-1]
    timeout = args.timeout or DEFAULT_TIMEOUT.get(level, 480)

    cmd = [
        agy,
        f"--print={prompt}",
        "--model", args.model,
        "--settings", json.dumps(DENY_SETTINGS),
        "--disable-slash-commands",
        "--output-format", "json",
        "--print-timeout", f"{timeout}s",
    ]
    for extra in args.add_dir:
        cmd += ["--add-dir", extra]
    if args.conversation:
        cmd += ["--conversation", args.conversation]

    try:
        proc = subprocess.run(cmd, cwd=project, capture_output=True, text=True, timeout=timeout + 60)
    except subprocess.TimeoutExpired:
        fail(f"agy did not finish within {timeout + 60}s", 5)

    out = pathlib.Path(args.out)
    record_path = out.with_suffix(out.suffix + ".json")
    raw = proc.stdout.strip()
    try:
        result = json.loads(raw[raw.index("{"):]) if "{" in raw else {}
    except ValueError:
        result = {}

    response = (result.get("response") or "").strip()
    record = {
        "model_requested": args.model,
        "exit_code": proc.returncode,
        "status": result.get("status"),
        "conversation_id": result.get("conversation_id"),
        "duration_seconds": result.get("duration_seconds"),
        "usage": result.get("usage"),
        "estimated_cost_usd": estimate_cost(args.model, result.get("usage")),
        "denied_actions": result.get("denied_actions"),
        "error": result.get("error"),
        "stderr_tail": proc.stderr.strip()[-1500:],
        "prompt_words": len(prompt.split()),
    }
    record_path.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")

    if proc.returncode != 0 or result.get("status") != "SUCCESS" or not response:
        if out.exists():
            out.unlink()
        fail(f"consult failed (exit {proc.returncode}, status {result.get('status')}); see {record_path}", 6)

    out.write_text(response + "\n", encoding="utf-8")
    print(json.dumps({k: record[k] for k in (
        "model_requested", "status", "conversation_id", "duration_seconds",
        "usage", "estimated_cost_usd", "denied_actions")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
