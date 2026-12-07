"""Summarise Harbor runs copied into runs/ (one row per trial, then per configuration).

    python -I eval/summarize_runs.py                 # batch runs: runs/tuning-<config>-<task>
    python -I eval/summarize_runs.py --prefix tuning-A-first --prefix tuning-B-first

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
written are repriced as cache writes. On task 1 this was 3,204 to 4,119+ tokens a call for the
second and third A trials (runs/tuning-A-a2aproject__a2a-python-682_interface).
A trial whose Pi session ended on a provider or network error is reported apart and not counted
in pass rates (it is rerun). A trial with a Harbor exception is counted as reported by Harbor and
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
# USD per million tokens: Pi 1.8.0's catalog, the same figures as plugin/src/prices.ts. Only the
# models with a paid cache matter here; NVIDIA's free endpoint costs 0 either way.
PRICES = {
    "anthropic/claude-sonnet-5-5": [(0, {"cacheRead": 0.1, "cacheWrite": 2.5})],
    "anthropic/claude-haiku-5-5": [(0, {"cacheRead": 0.01, "cacheWrite": 0.125}),
                                   (100_000, {"cacheRead": 0.05, "cacheWrite": 0.625})],
}
CACHE_TTL_S = 300


def load(p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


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
    harbor_cost = ((res.get("agent_result") or {}).get("cost_usd")) or 0.0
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
    cross_tokens, cross_extra = cross_trial_reads(records)
    paid = rec["cost_usd"] if rec else harbor_cost
    sonnet = rec["pinned_estimate"]["cost_usd"] if rec else harbor_cost
    mix = ", ".join(f"{m['model'].split('/')[-1]} {m['calls']}" for m in (rec or {}).get("model_mix", []))
    return {
        "job": job, "config": cfg, "trial": tdir.name, "task": res.get("task_name", "").split("/")[-1],
        "reward": reward, "exception": exc, "ended_on_error": ended_error,
        "cost_paid_usd": round(paid, 6), "cost_at_sonnet_usd_estimate": round(sonnet, 6),
        "cost_standalone_usd_estimate": round(paid + cross_extra, 6),
        "cross_trial_cache_read_tokens": cross_tokens,
        "harbor_cost_usd": round(harbor_cost, 6),
        "calls": (rec or {}).get("calls"), "failed_calls": (rec or {}).get("failed_calls"),
        "model_switches": (rec or {}).get("model_switches"), "effort_changes": (rec or {}).get("effort_changes"),
        "cache_hit_rate": (rec or {}).get("cache_hit_rate"), "model_mix": mix,
        "wall_clock_s": (rec or {}).get("wall_clock_s"),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prefix", action="append", help="job-name prefixes to include (default: batch jobs)")
    ap.add_argument("--json", default=None, help="also write the rows to this file")
    a = ap.parse_args()

    rows = []
    for jdir in sorted((REPO / "runs").iterdir()):
        m = JOB.match(jdir.name)
        if not m or not jdir.is_dir():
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
        flags = "; ".join(x for x in [f"exception {r['exception']}" if r["exception"] else "",
                                       f"ended on error: {r['ended_on_error']}" if r["ended_on_error"] else ""] if x)
        print(f"| {r['config']} | {r['task']} | {r['trial'][-7:]} | {r['reward']} | {r['cost_paid_usd']:.4f} | "
              f"{r['cost_standalone_usd_estimate']:.4f} | {r['cost_at_sonnet_usd_estimate']:.4f} | "
              f"{r['cross_trial_cache_read_tokens']:,} | {r['calls']} ({r['failed_calls']}) | {r['model_switches']} | "
              f"{r['model_mix']} | {flags} |")

    agg = defaultdict(lambda: {"n": 0, "scored": 0, "passed": 0, "paid": 0.0, "standalone": 0.0, "sonnet": 0.0, "errors": 0, "switches": 0})
    for r in rows:
        g = agg[r["config"]]
        g["n"] += 1
        g["paid"] += r["cost_paid_usd"]
        g["sonnet"] += r["cost_at_sonnet_usd_estimate"]
        g["standalone"] += r["cost_standalone_usd_estimate"]
        g["switches"] += r["model_switches"] or 0
        if r["ended_on_error"]:
            g["errors"] += 1
            continue
        g["scored"] += 1
        g["passed"] += 1 if (r["reward"] or 0) >= 1 else 0
    print()
    print("| Config | Trials | Scored | Passed | Pass rate | Paid, total ($) | Paid per scored trial ($) | Paid per pass ($) | Standalone, total ($, ESTIMATE) | At Sonnet 5.5, total ($, ESTIMATE) | Ended on error | Model switches |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for cfg in sorted(agg):
        g = agg[cfg]
        rate = g["passed"] / g["scored"] if g["scored"] else 0
        per = g["paid"] / g["scored"] if g["scored"] else 0
        per_pass = g["paid"] / g["passed"] if g["passed"] else float("nan")
        print(f"| {cfg} | {g['n']} | {g['scored']} | {g['passed']} | {rate:.0%} | {g['paid']:.4f} | {per:.4f} | "
              f"{per_pass:.4f} | {g['standalone']:.4f} | {g['sonnet']:.4f} | {g['errors']} | {g['switches']} |")
    if a.json:
        Path(a.json).write_text(json.dumps(rows, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
