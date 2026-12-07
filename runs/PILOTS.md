# Pilot runs (one task, before the tuning batch)

Task `holoviz__holoviews-6783` (tuning #4), one sample each, Harbor 0.28.0, Pi 1.8.0. These
checked that each configuration works end to end before the batch. They are listed in
RESULTS.md as pilots and are not pooled with the batch runs (`runs/tuning-<config>-<task>`).

| Run | Config | Policy | When (UTC) | Reward | Calls (failed) | Models used | Cost, prices paid | Repriced at Sonnet 5.5 (estimate) | Trial time |
|---|---|---|---|---|---|---|---|---|---|
| `tuning-A-first-holoviews` | A: pinned Sonnet 5.5 | 1.3.0 | 18:20–18:26 | 1.0 | 6 (1) | Sonnet 5.5 | $0.0419 | $0.0419 (same model; the receipt's $0.0636 was bug F-08) | 5 min 47 s |
| `tuning-D-first-holoviews` | D: router, rules engine | 1.4.0 | ~19:25–19:30 | 1.0 | 7 (0) | Sonnet 5.5 only | $0.0548 | $0.0547 | 4 min 54 s |
| `tuning-B-first-holoviews` | B: pinned Nemotron 3 Ultra (NVIDIA, free) | 1.4.0 | ~19:25–19:42 | 1.0 | 58 (5) | Nemotron 3 Ultra | $0.0000 | $0.2662 | 17 min 10 s |

What they show:
- **All three configurations work in Harbor with the real pool.** The plugin loaded in each
  (`plugin_loaded` in `events.jsonl`), and the receipts' costs match Harbor's `cost_usd`.
- **D never left Sonnet on this task.** The rules engine scores the task text as hard (long, a
  stack trace, many files) and starts on strong. The task was solved in 7 calls, before any
  step-down rule could fire. One easy-to-solve hard-looking task says nothing about routing in
  general; the batch covers 20 tasks.
- **B on NVIDIA took 58 calls against 6–7 for Sonnet,** at $0, with 2–24 s per call (mostly
  3–6 s). Repriced at Sonnet's prices, the same calls would have cost about $0.27, more than A's
  actual cost, because B made nine times as many calls.
- **Five B calls hit "Connect Timeout Error"** after about 10.5 s, all on NVIDIA's two front-end
  addresses. Call 32 failed three times and its fourth attempt (Pi's last retry) succeeded. See
  FAILURES.md N-07.
