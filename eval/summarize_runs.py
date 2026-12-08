"""Summarise Harbor runs copied into runs/ (one row per trial, then per configuration).

    python -I eval/summarize_runs.py                 # batch runs: runs/tuning-<config>-<task>
    python -I eval/summarize_runs.py --prefix tuning-A-first --prefix tuning-B-first
    python -I eval/summarize_runs.py --split heldout --json eval/heldout-rows.json

Every cost appears twice, as the brief requires:
  * at the prices paid: the plugin's receipt (`cost_usd`); for F (terminus-2, no plugin) Harbor's
    `agent_result.cost_usd`. For A, B and D the receipt equals Harbor's figure. For E it is higher:
    Harbor counts only Pi's own calls, the receipt adds the llm-judge's calls (`cost_split_usd.engine`,
    $0.0010 of E's $0.0079 on task 1);
  * repriced at Claude Sonnet 5.5's published prices: the receipt's `pinned_estimate`, labelled
    ESTIMATE. It reprices the same calls and token counts; a run pinned to Sonnet would have taken a
    different path. For runs already on Sonnet (A, F) the two figures match.
A third figure, standalone (ESTIMATE), prices each trial as if no other trial had warmed the
provider's cache. Anthropic shares a cache between requests with the same prefix for 5 minutes, so
trials of one task that start within 5 minutes of each other (A x3 above all) read each other's
system prompt, tools and even identical early turns. Cache reads beyond what the trial itself had
sent before are repriced as cache writes. On task 1 this was 3,204 and 4,513 tokens for the second
and third A trials (runs/tuning-A-a2aproject__a2a-python-682_interface).

The second table has the other figures the brief asks for per configuration: cost per passed task
split into cached input, uncached input (cache writes included) and output, plus the llm-judge's
calls; cache hit rate (cache-read tokens / all prompt tokens); latency per LLM call (median and
90th percentile, successful calls); wall-clock per task (Harbor's agent execution, which includes
the plugin's decision time); the plugin's own decision time; and switches.
For F, per-call latency is terminus-2's `api_request_times_msec`; its cost split is derived from
Harbor's token counts at Sonnet 5.5's prices (cache writes cannot be told apart, so they count as
uncached input).

A trial whose Pi session ended on a provider or network error, or where Harbor never started the
agent (for example EnvironmentStartTimeoutError while building the task image), is listed but not
counted in pass rates; run_batch.py runs a replacement (<job>-fill<k>). A trial with a Harbor exception is counted as reported by Harbor and
flagged.
"""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
JOB = re.compile(r"^(tuning|heldout)-([A-Z][0-9]?)-(.+)$")
# Same list as harbor_adapter/run_batch.py ACCOUNT_REFUSAL.
ACCOUNT_REFUSAL = re.compile(r"enforced_spend_limit_reached|usage limits|credit balance|billing_error|"
                             r"insufficient_balance|insufficient credit|payment required|402", re.I)
# USD per million tokens: Pi 1.8.0's catalog, the same figures as plugin/src/prices.ts. Only the
# models with a paid cache matter here; NVIDIA's free endpoint costs 0 either way.
PRICES = {
    "anthropic/claude-sonnet-5-5": [(0, {"input": 2, "output": 10, "cacheRead": 0.1, "cacheWrite": 2.5})],
    "anthropic/claude-haiku-5-5": [(0, {"input": 0.1, "output": 0.5, "cacheRead": 0.01, "cacheWrite": 0.125}),
                                   (100_000, {"input": 0.5, "output": 2.5, "cacheRead": 0.05, "cacheWrite": 0.625})],
}
SONNET = PRICES["anthropic/claude-sonnet-5-5"][0][1]
CACHE_TTL_S = 300


def load(p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def seconds(span: dict | None) -> float | None:
    if not span or not span.get("started_at") or not span.get("finished_at"):
        return None
    a = datetime.fromisoformat(span["started_at"].replace("Z", "+00:00"))
    b = datetime.fromisoformat(span["finished_at"].replace("Z", "+00:00"))
    return (b - a).total_seconds()


def pct(values: list[float], q: float) -> float | None:
    """Nearest-rank percentile (q in 0..100)."""
    if not values:
        return None
    v = sorted(values)
    k = max(0, min(len(v) - 1, int(-(-q * len(v) // 100)) - 1))
    return v[k]


def cross_trial_reads(records: list[dict]) -> tuple[int, float]:
    """Cache-read tokens this trial took from a cache it had not written itself (another trial's),
    and what they would have cost as cache writes instead (USD, extra over what was paid)."""
    own: dict[str, list[tuple[float, int]]] = defaultdict(list)
    tokens, extra = 0, 0.0
    for rec in records:
        a = rec.get("actual") or {}
        if not a or a.get("stopReason") == "error" or "ts" not in rec:
            continue
        model = f"{a.get('provider')}/{str(a.get('model', '')).split('/')[-1]}"
        t = datetime.fromisoformat(rec["ts"].replace("Z", "+00:00")).timestamp()
        mine = max((n for t0, n in own[model] if t - t0 <= CACHE_TTL_S), default=0)
        read, write = a.get("cacheRead") or 0, a.get("cacheWrite") or 0
        cross = max(0, read - mine)
        if cross:
            tokens += cross
            prompt = (a.get("input") or 0) + read + write
            rate = None
            for above, r in PRICES.get(model, []):
                if prompt > above:
                    rate = r
            if rate:
                extra += cross * (rate["cacheWrite"] - rate["cacheRead"]) / 1e6
        # The whole prompt, not only the cached part: NVIDIA's endpoint reports cache reads but
        # never cache writes, so a later read of this prompt is still this trial's own.
        own[model].append((t, (a.get("input") or 0) + read + write))
    return tokens, extra


def trial_row(job: str, cfg: str, tdir: Path) -> dict:
    res = load(tdir / "result.json") or {}
    rewards = (res.get("verifier_result") or {}).get("rewards") or {}
    reward = rewards.get("reward")
    exc = (res.get("exception_info") or {}).get("exception_type")
    ar = res.get("agent_result") or {}
    harbor_cost = ar.get("cost_usd") or 0.0
    rec = load(tdir / "agent" / "copperline" / "receipt.json")
    ended_error = None
    records: list[dict] = []
    dec = tdir / "agent" / "copperline" / "decisions.jsonl"
    if dec.exists():
        records = [json.loads(l) for l in dec.read_text(encoding="utf-8").splitlines() if l.strip()]
        if records:
            a = records[-1].get("actual") or {}
            if a.get("stopReason") == "error":
                ended_error = (a.get("errorMessage") or "")[:100]
    # Harbor's time limit stops the agent wherever it is, including inside Pi's retry wait. Such
    # a trial ran its full time; its reward stands, and it counts (rule from 2026-12-08 04:30 UTC,
    # FAILURES.md N-12). Only a session that Pi itself ended on an error, before the limit, is left out.
    last_call_error = ended_error
    if exc == "AgentTimeoutError":
        ended_error = None
    # Held-out runs are reported as they ended: a session that ended on a provider error counts,
    # with its reward (usually 0). Only a trial whose agent never ran, or one refused for our own
    # account's credit or spend (SCN-05), is rerun; it is still listed, flagged (README.md).
    if job.startswith("heldout-") and not ACCOUNT_REFUSAL.search(ended_error or ""):
        ended_error = None
    cross_tokens, cross_extra = cross_trial_reads(records)

    prompt_tokens = cached_tokens = 0
    latencies_ms: list[float] = []
    if rec:
        paid = rec["cost_usd"]
        sonnet = rec["pinned_estimate"]["cost_usd"]
        split = dict(rec.get("cost_split_usd") or {})
        for r in records:
            a = r.get("actual") or {}
            if not a:
                continue
            prompt_tokens += (a.get("input") or 0) + (a.get("cacheRead") or 0) + (a.get("cacheWrite") or 0)
            cached_tokens += a.get("cacheRead") or 0
            if a.get("stopReason") != "error" and a.get("durationMs") is not None:
                latencies_ms.append(float(a["durationMs"]))
    elif records:
        # The plugin ran but wrote no receipt: Harbor's time limit stopped Pi before its session
        # ended (the receipt is written at the end). Rebuild the receipt's figures from the records.
        # An llm-judge's own calls are not in the records, so for E this misses the engine's cost.
        paid = sum(((r.get("actual") or {}).get("costUsd") or 0.0) for r in records)
        sonnet = 0.0
        split = {"cached_input": 0.0, "uncached_input": 0.0, "output": 0.0, "engine": 0.0}
        for r in records:
            a = r.get("actual") or {}
            if not a:
                continue
            prompt_tokens += (a.get("input") or 0) + (a.get("cacheRead") or 0) + (a.get("cacheWrite") or 0)
            cached_tokens += a.get("cacheRead") or 0
            sonnet += ((a.get("input") or 0) * SONNET["input"] + (a.get("cacheRead") or 0) * SONNET["cacheRead"]
                       + (a.get("cacheWrite") or 0) * SONNET["cacheWrite"] + (a.get("output") or 0) * SONNET["output"]) / 1e6
            if a.get("stopReason") != "error" and a.get("durationMs") is not None:
                latencies_ms.append(float(a["durationMs"]))
        acts = [r for r in records if r.get("actual")]
        mixc: dict[str, int] = defaultdict(int)
        for r in acts:
            mixc[(r.get("chosen") or {}).get("model", "?")] += 1
        rec = {"calls": len(acts), "failed_calls": sum(1 for r in acts if r["actual"].get("stopReason") == "error"),
               "model_switches": sum(1 for r in records if r.get("switched_model")),
               "effort_changes": sum(1 for r in records if r.get("changed_effort")),
               "decide_ms_total": round(sum(r.get("decide_ms") or 0 for r in records), 1),
               "model_mix": [{"model": m, "calls": c} for m, c in mixc.items()], "rebuilt_from_records": True}
    else:  # F: terminus-2 has no plugin; Harbor's counts at Sonnet 5.5's prices
        paid = sonnet = harbor_cost
        prompt_tokens = ar.get("n_input_tokens") or 0
        cached_tokens = ar.get("n_cache_tokens") or 0
        cached = cached_tokens * SONNET["cacheRead"] / 1e6
        output = (ar.get("n_output_tokens") or 0) * SONNET["output"] / 1e6
        split = {"cached_input": cached, "uncached_input": max(0.0, harbor_cost - cached - output),
                 "output": output, "engine": 0.0}
        latencies_ms = [float(x) for x in ((ar.get("metadata") or {}).get("api_request_times_msec") or [])]
    mix = ", ".join(f"{m['model'].split('/')[-1]} {m['calls']}" for m in (rec or {}).get("model_mix", []))
    return {
        "job": job, "config": cfg, "trial": tdir.name, "task": res.get("task_name", "").split("/")[-1],
        "started_at": res.get("started_at"),
        "reward": reward, "exception": exc, "ended_on_error": ended_error, "last_call_error": last_call_error,
        "agent_ran": bool(res.get("agent_execution")),
        "cost_paid_usd": round(paid, 6),
        "cost_standalone_usd_estimate": round(paid + cross_extra, 6),
        "cost_at_sonnet_usd_estimate": round(sonnet, 6),
        "cross_trial_cache_read_tokens": cross_tokens,
        "harbor_cost_usd": round(harbor_cost, 6),
        "cost_split_usd": {k: round(v, 6) for k, v in split.items()},
        "prompt_tokens": prompt_tokens, "cache_read_tokens": cached_tokens,
        "latencies_ms": [round(x) for x in latencies_ms],
        "agent_wall_clock_s": seconds(res.get("agent_execution")),
        "decide_ms_total": (rec or {}).get("decide_ms_total"),
        "calls": (rec or {}).get("calls", len(latencies_ms) or None), "failed_calls": (rec or {}).get("failed_calls"),
        "model_switches": (rec or {}).get("model_switches"), "effort_changes": (rec or {}).get("effort_changes"),
        "cache_hit_rate": (rec or {}).get("cache_hit_rate", round(cached_tokens / prompt_tokens, 4) if prompt_tokens else None),
        "model_mix": mix or "claude-sonnet-5-5 (terminus-2)",
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prefix", action="append", help="job-name prefixes to include (default: batch jobs)")
    ap.add_argument("--split", default=None, choices=["tuning", "heldout"])
    ap.add_argument("--json", default=None, help="also write the rows to this file")
    a = ap.parse_args()

    rows = []
    for jdir in sorted((REPO / "runs").iterdir()):
        m = JOB.match(jdir.name)
        if not m or not jdir.is_dir():
            continue
        if a.split and m.group(1) != a.split:
            continue
        if a.prefix and not any(jdir.name.startswith(p) for p in a.prefix):
            continue
        if not a.prefix and "-first-" in jdir.name:
            continue  # pilots are reported apart (runs/PILOTS.md)
        for tdir in sorted(p for p in jdir.iterdir() if p.is_dir() and (p / "result.json").exists()):
            rows.append(trial_row(jdir.name, m.group(2), tdir))

    print("| Config | Task | Trial | Reward | Paid ($) | Standalone ($, ESTIMATE) | At Sonnet 5.5 ($, ESTIMATE) | Cache read from other trials (tokens) | Calls (failed) | Switches | Model mix | Flags |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        flags = "; ".join(x for x in ["NOT COUNTED: agent never ran" if not r["agent_ran"] else "",
                                       f"exception {r['exception']}" if r["exception"] else "",
                                       f"ended on error: {r['ended_on_error']}" if r["ended_on_error"] else
                                       ("ended on a provider error (held-out: counted as it ended)" if r["last_call_error"] and r["job"].startswith("heldout-")
                                        else "stopped by the time limit during a retry (counted)" if r["last_call_error"] else "")] if x)
        print(f"| {r['config']} | {r['task']} | {r['trial'][-7:]} | {r['reward']} | {r['cost_paid_usd']:.4f} | "
              f"{r['cost_standalone_usd_estimate']:.4f} | {r['cost_at_sonnet_usd_estimate']:.4f} | "
              f"{r['cross_trial_cache_read_tokens']:,} | {r['calls']} ({r['failed_calls']}) | {r['model_switches']} | "
              f"{r['model_mix']} | {flags} |")

    agg: dict[str, dict] = defaultdict(lambda: {
        "n": 0, "scored": 0, "passed": 0, "paid": 0.0, "standalone": 0.0, "sonnet": 0.0, "errors": 0,
        "switches": 0, "split": defaultdict(float), "prompt": 0, "cached": 0, "lat": [], "wall": [], "decide": []})
    for r in rows:
        g = agg[r["config"]]
        g["n"] += 1
        g["paid"] += r["cost_paid_usd"]
        g["sonnet"] += r["cost_at_sonnet_usd_estimate"]
        g["standalone"] += r["cost_standalone_usd_estimate"]
        g["switches"] += r["model_switches"] or 0
        for k, v in r["cost_split_usd"].items():
            g["split"][k] += v
        g["prompt"] += r["prompt_tokens"]
        g["cached"] += r["cache_read_tokens"]
        g["lat"] += r["latencies_ms"]
        if r["agent_wall_clock_s"] is not None:
            g["wall"].append(r["agent_wall_clock_s"])
        if r["decide_ms_total"] is not None:
            g["decide"].append(r["decide_ms_total"])
        if r["ended_on_error"] or not r["agent_ran"]:
            g["errors"] += 1
            continue
        g["scored"] += 1
        g["passed"] += 1 if (r["reward"] or 0) >= 1 else 0

    def f4(x: float | None) -> str:
        return "-" if x is None or x != x else f"{x:.4f}"

    print()
    print("| Config | Trials | Scored | Passed | Pass rate | Paid, total ($) | Paid per scored trial ($) | Paid per pass ($) | Standalone, total ($, ESTIMATE) | At Sonnet 5.5, total ($, ESTIMATE) | Not counted (ended on error, or agent never ran) | Model switches |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for cfg in sorted(agg):
        g = agg[cfg]
        rate = g["passed"] / g["scored"] if g["scored"] else 0
        per = g["paid"] / g["scored"] if g["scored"] else 0
        per_pass = g["paid"] / g["passed"] if g["passed"] else float("nan")
        print(f"| {cfg} | {g['n']} | {g['scored']} | {g['passed']} | {rate:.0%} | {g['paid']:.4f} | {per:.4f} | "
              f"{f4(per_pass)} | {g['standalone']:.4f} | {g['sonnet']:.4f} | {g['errors']} | {g['switches']} |")

    print()
    print("| Config | Per pass: cached input ($) | Per pass: uncached input ($) | Per pass: output ($) | Per pass: llm-judge ($) | Cache hit rate | LLM call latency median / p90 (s) | Agent wall-clock per task median / p90 (s) | Plugin decision time per task, mean (ms) | Switches per trial |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for cfg in sorted(agg):
        g = agg[cfg]
        p = g["passed"] or float("nan")
        s = g["split"]
        hit = g["cached"] / g["prompt"] if g["prompt"] else None
        lat = f"{pct(g['lat'], 50) / 1000:.1f} / {pct(g['lat'], 90) / 1000:.1f}" if g["lat"] else "-"
        wall = f"{pct(g['wall'], 50):.0f} / {pct(g['wall'], 90):.0f}" if g["wall"] else "-"
        decide = f"{sum(g['decide']) / len(g['decide']):.0f}" if g["decide"] else "-"
        print(f"| {cfg} | {f4(s['cached_input'] / p)} | {f4(s['uncached_input'] / p)} | {f4(s['output'] / p)} | "
              f"{f4(s['engine'] / p)} | {'-' if hit is None else f'{hit:.1%}'} | {lat} | {wall} | {decide} | "
              f"{g['switches'] / g['n']:.2f} |")
    if a.json:
        Path(a.json).write_text(json.dumps(rows, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
