# tuning-A-first-holoviews: first paid Harbor run

- **Config A**: Pi 1.8.0 pinned to `anthropic/claude-sonnet-5-5`, default effort, plugin as
  observer (routing off). Task `holoviz__holoviews-6783` (tuning #4). One sample.
- **When**: 2026-12-07 18:20:51–18:26:39 UTC. Harbor 0.28.0, launch command in `launch.txt`.
- **Code**: plugin and policy as in commit `8fa7937` (policy 1.3.0, hash `01d8dd63968ae424` in
  `events.jsonl`). This is visible in the run itself: the first call's `newTokensSinceLastCall`
  is 3,887, which is the task text (15,548 characters) ÷ 4, so the system-prompt estimate added
  later (F-07) was not in it.

## Result

| Reward | Calls | Failed calls | Input (uncached / cache read / cache write) | Output | Cost at prices paid | Agent wall clock |
|---|---|---|---|---|---|---|
| **1.0 (pass)** | 6 | 1 (retried) | 12 / 40,075 / 11,244 | 972 | **$0.0419** | 35 s (trial 5 min 47 s incl. container setup and tests) |

- Harbor's own `cost_usd` for the job is $0.0418615. The plugin's receipt says $0.0419, so the
  two agree.
- Cache hit rate 78.1% (cache reads ÷ all input tokens).
- Repriced at Sonnet 5.5's published prices: the same $0.0419, since this run is on Sonnet 5.5.
  This is the "every cost twice" rule.
- **The receipt's "pinned" estimate in `agent/copperline/receipt.txt` ($0.0636) is wrong.**
  Call 2 first failed (`Request timed out.` after 10.5 s, no usage). The pinned estimate then
  took that empty call as the cached prefix and priced the retry as if nothing were cached.
  Fixed after this run (FAILURES.md F-08). Rebuilt from the same `decisions.jsonl` with the
  fix, the estimate is $0.0418 against $0.0419 actual.
- The timeout is FAILURES.md N-06. Pi's documented idle timeout is 300 s, so it is not that;
  the cause is unknown.

The receipt in this folder is kept as the plugin wrote it.
