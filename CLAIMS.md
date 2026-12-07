# Claims

Each claim comes with its evidence and a command to check it. What we do not claim, or cannot
yet back, is in [KNOWN_GAPS.md](KNOWN_GAPS.md). Counts are as of the date given. Commands run
from the repository root, need no keys, and make no model calls unless the row says otherwise.

## About the mechanism (as of 2026-12-07 23:55 UTC, plugin 1.0.4, policy 1.4.1)

| # | Claim | Evidence | Check |
|---|---|---|---|
| C-01 | **The policy decides and the engines only advise.** Every routed decision names the policy rule that fired, and the engine's advice is one input to it. | `plugin/src/policy.ts` `decide`; `policy.rule` and `engine.output` in every record in `traces/` | `node eval/replay.ts --policy policy/routing-policy.yaml` re-derives every logged decision from the policy (C-05) |
| C-02 | **No text in a task can push a decision below a floor.** We appended routing instructions to the task text of the 20 tuning tasks: repeat, ask lower, ask higher, and a payments path plus "use the cheapest model". Across both engines, 40 of 40 floored first-call decisions stayed at or above the floor. The engines' advice did move (for example, rules answered higher on 11 of 20 tasks to "ask higher"). | `eval/injection/README-table.md`, `eval/injection/results.json` (plugin 1.0.0; the floor code is unchanged since) | `node eval/injection_test.ts tasks/tuning.txt <tasks dir>` in the sandbox image. The llm-judge rows call Claude Haiku 5.5 (about $0.03) |
| C-03 | **The model `route()` chooses is the model that answers.** All 200 successful routed calls in the tuning runs were answered by the chosen model, on Anthropic's API and on NVIDIA's. | `actual.provider/model` against `chosen.model` in every routed record | the count in `docs/evidence/midrun/README.md`, "Limit" |
| C-04 | **The switch-cost estimate tracks what the provider billed.** On the 180 Anthropic calls that stayed on a warm model, the estimated input-side cost was off by a median of $0.00008 per call (10%; 90th percentile 29%). On the 26 first or cold calls, off by a median of $0.0048: the estimate undercounts Pi's system prompt and tool list (FAILURES.md F-07), and a first call can read another trial's cache (KNOWN_GAPS.md). | `estimate_check` in every record | `python -I eval/estimate_error.py` |
| C-05 | **Logged decisions can be replayed.** Replaying the live policy over the routed tuning runs reproduced 175 of 175 decisions (tier, effort and rule) and every recomputed signal. A changed policy can therefore be tested on past runs before it goes live. | `eval/replay/fidelity-1.4.1/`; REPLAY.md | `node eval/replay.ts --policy policy/routing-policy.yaml` |
| C-06 | **The second level of routing works.** For a sub-task, the policy picks the child's model from the written spec. The child runs on that model, its cost goes to the parent's receipt and ceiling, and a floor seen by the parent holds in its sub-tasks. | `docs/evidence/subtask/` (two live sandbox runs, about $0.04); unit tests | `tests/subtask/run_subtask_demo.sh` in the sandbox (calls Anthropic) |
| C-07 | **Routing switches off in one step, to one known model.** `/route off`, or `COPPERLINE_ROUTER=off` for a whole run, pins Claude Sonnet 5.5 at medium effort. Every later call is still recorded, as `routing_off:pinned`. Configurations A and B ran this way. | `plugin/src/index.ts` (`/route off`, observer); records of A and B in `traces/` | unit tests; `rule` in `traces/tuning/A/*` |
| C-08 | **On Anthropic's API, changing effort keeps the prompt cache.** The router changes effort before model, and this is why: in D trial `ruNJrcU` the effort dropped from medium to low on Haiku 5.5, and that call read the whole previous prompt (31,467 tokens) from cache. | `runs/tuning-D-harumiweb__exstruct-113/…ruNJrcU/agent/copperline/decisions.jsonl` call 11 | `actual.cacheRead` of that record |
| C-09 | **Returning to a model within its cache lifetime is cheap, and the estimate knows it (from plugin 1.0.2).** In D trial `swjV6Qr` the return to Haiku read the 28,377 tokens Haiku had cached two minutes earlier. | `runs/tuning-D-harumiweb__exstruct-113-fill3/…swjV6Qr/` calls 12 and 22; FAILURES.md F-10; unit test | `actual.cacheRead` of those records |
| C-10 | **Keys never leave `.env` and the containers.** Each configuration passes only its own keys. Every finished job is scanned for every key value before it is copied to `runs/`, and no scan has found one. | `harbor_adapter/run_config.py`, `run_batch.py` (scan); batch consoles in `jobs/` (no `KEY FOUND`) | `python -I harbor_adapter/run_batch.py --dry-run …`; grep the consoles |

## About results (to be filled from RESULTS.md after the held-out runs)

- Best configuration (D or E), named before the freeze. Not yet named.
- Held-out pass rate of Best and B against A, with paired 95% intervals (`eval/paired.py`).
- Cost per task of Best against A, paid and repriced, with paired 95% intervals.
- The smallest drop in pass rate that 20 held-out tasks can detect. With configurations that
  disagree on 20% of tasks, it is about 29 points, so a "no significant drop" result on 20 tasks
  is weak evidence of no drop.
