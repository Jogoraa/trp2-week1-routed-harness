"""Summarise Harbor runs copied into runs/ (one row per trial, then per configuration).

    python -I eval/summarize_runs.py                 # batch runs: runs/tuning-<config>-<task>
    python -I eval/summarize_runs.py --prefix tuning-A-first --prefix tuning-B-first

Every cost appears twice, as the brief requires:
  * at the prices paid: the plugin's receipt (`cost_usd`), which equals Harbor's `cost_usd` for
    Pi runs; for F (terminus-2, no plugin) Harbor's `agent_result.cost_usd`;
  * repriced at Claude Sonnet 5.5's published prices: the receipt's `pinned_estimate`, labelled
    ESTIMATE. It reprices the same calls and token counts; a run pinned to Sonnet would have taken a
    different path. For runs already on Sonnet (A, F) the two figures match.
A trial whose Pi session ended on a provider or network error is reported apart and not counted
in pass rates (it is rerun). A trial with a Harbor exception is counted as reported by Harbor and
flagged.
"""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
JOB = re.compile(r"^(tuning|heldout)-([A-Z][0-9]?)-(.+)$")


def load(p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def trial_row(job: str, cfg: str, tdir: Path) -> dict:
    res = load(tdir / "result.json") or {}
    rewards = (res.get("verifier_result") or {}).get("rewards") or {}
    reward = rewards.get("reward")
    exc = (res.get("exception_info") or {}).get("exception_type")
    harbor_cost = ((res.get("agent_result") or {}).get("cost_usd")) or 0.0
    rec = load(tdir / "agent" / "copperline" / "receipt.json")
    ended_error = None
    dec = tdir / "agent" / "copperline" / "decisions.jsonl"
    if dec.exists():
        lines = [l for l in dec.read_text(encoding="utf-8").splitlines() if l.strip()]
        if lines:
            a = json.loads(lines[-1]).get("actual") or {}
            if a.get("stopReason") == "error":
                ended_error = (a.get("errorMessage") or "")[:100]
    paid = rec["cost_usd"] if rec else harbor_cost
    sonnet = rec["pinned_estimate"]["cost_usd"] if rec else harbor_cost
    mix = ", ".join(f"{m['model'].split('/')[-1]} {m['calls']}" for m in (rec or {}).get("model_mix", []))
    return {
        "job": job, "config": cfg, "trial": tdir.name, "task": res.get("task_name", "").split("/")[-1],
        "reward": reward, "exception": exc, "ended_on_error": ended_error,
        "cost_paid_usd": round(paid, 6), "cost_at_sonnet_usd_estimate": round(sonnet, 6),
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

    print("| Config | Task | Trial | Reward | Paid ($) | At Sonnet 5.5 ($, ESTIMATE) | Calls (failed) | Switches | Model mix | Flags |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        flags = "; ".join(x for x in [f"exception {r['exception']}" if r["exception"] else "",
                                       f"ended on error: {r['ended_on_error']}" if r["ended_on_error"] else ""] if x)
        print(f"| {r['config']} | {r['task']} | {r['trial'][-7:]} | {r['reward']} | {r['cost_paid_usd']:.4f} | "
              f"{r['cost_at_sonnet_usd_estimate']:.4f} | {r['calls']} ({r['failed_calls']}) | {r['model_switches']} | "
              f"{r['model_mix']} | {flags} |")

    agg = defaultdict(lambda: {"n": 0, "scored": 0, "passed": 0, "paid": 0.0, "sonnet": 0.0, "errors": 0, "switches": 0})
    for r in rows:
        g = agg[r["config"]]
        g["n"] += 1
        g["paid"] += r["cost_paid_usd"]
        g["sonnet"] += r["cost_at_sonnet_usd_estimate"]
        g["switches"] += r["model_switches"] or 0
        if r["ended_on_error"]:
            g["errors"] += 1
            continue
        g["scored"] += 1
        g["passed"] += 1 if (r["reward"] or 0) >= 1 else 0
    print()
    print("| Config | Trials | Scored | Passed | Pass rate | Paid, total ($) | Paid per scored trial ($) | Paid per pass ($) | At Sonnet 5.5, total ($, ESTIMATE) | Ended on error | Model switches |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for cfg in sorted(agg):
        g = agg[cfg]
        rate = g["passed"] / g["scored"] if g["scored"] else 0
        per = g["paid"] / g["scored"] if g["scored"] else 0
        per_pass = g["paid"] / g["passed"] if g["passed"] else float("nan")
        print(f"| {cfg} | {g['n']} | {g['scored']} | {g['passed']} | {rate:.0%} | {g['paid']:.4f} | {per:.4f} | "
              f"{per_pass:.4f} | {g['sonnet']:.4f} | {g['errors']} | {g['switches']} |")
    if a.json:
        Path(a.json).write_text(json.dumps(rows, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
