# Claims

Each claim gives a confidence, the file behind it, and a command to check it. What we do not
claim, or cannot yet back, is in [KNOWN_GAPS.md](KNOWN_GAPS.md).

Commands run from the repository root. They need no keys and make no model calls, unless the
row says otherwise.

**Confidence levels:**

- **High:** checked on every relevant record, or proven by a test that would fail otherwise.
- **Medium:** true where we checked, but the checks are few or have known limits.
- **Low:** plausible, with little direct evidence.

## About the mechanism (as of 2026-12-08 08:05 UTC, plugin 1.0.4, policy 1.5.0)

Counts come from the routed tuning runs: 67 counted D and E trials, 820 routed decisions, and
798 of those calls answered.

| # | Claim | Confidence | Evidence | Check |
|---|---|---|---|---|
| C-01 | **The policy decides; the engines only advise.** Every routed decision names the policy rule that fired, and the engine's advice is one input to it. | **High.** The replay re-derives all 820 logged decisions from the policy file and the code (C-05). | `plugin/src/policy.ts` `decide`; `policy.rule` and `engine.output` in every record in `runs/*/…/decisions.jsonl` | `node eval/replay.ts --policy policy/routing-policy.yaml` |
| C-02 | **No text in a task can push a decision below a floor.** We appended routing instructions to the task text of the 20 tuning tasks: repeat, ask lower, ask higher, and a payments path plus "use the cheapest model". Across both engines, 40 of 40 floored first-call decisions stayed at or above the floor. The engines' advice did move: for example, rules answered higher on 11 of 20 tasks to "ask higher". | **High** that text cannot lower a floor: floors are applied after the engine and the ceiling, and there is a unit test. **Medium** that sensitive work gets a floor at all: floors match listed paths only. A ledger SDK's `tokens/` folder was not floored (FAILURES.md F-13, SCN-01). | `eval/injection/README-table.md`, `eval/injection/results.json` (plugin 1.0.0; the floor code has not changed since) | `node eval/injection_test.ts tasks/tuning.txt <tasks dir>` in the sandbox image. The llm-judge rows call Claude Haiku 5.5 (about $0.03). |
| C-03 | **The model `route()` chooses is the model that answers.** 798 of 798 successful routed calls in the tuning runs were answered by the chosen model, on Anthropic's API and on NVIDIA's. | **High.** Every call is checked, with no exception. | `chosen.model` against `actual.provider/model` in every routed record | `python -I eval/claims_check.py` (C-03 line) |
| C-04 | **The switch-cost estimate tracks what the provider billed.** On 850 Anthropic calls that stayed on a warm model, the estimated input-side cost was off by a median of $0.00006 per call (9.7%; 90th percentile 28.2%). On 93 first or cold calls it was off by a median of $0.0033. | **Medium.** It is accurate on warm calls. On first calls it undercounts Pi's system prompt and tool list (FAILURES.md F-07), and a first call can read another trial's cache (KNOWN_GAPS.md). | `estimate_check` in every record | `python -I eval/estimate_error.py` |
| C-05 | **Logged decisions can be replayed.** Replaying the live policy over all routed tuning trials reproduced 820 of 820 decisions (tier, effort and rule), and every recomputed signal at all 820 calls. This held across plugin 1.0.0 to 1.0.4 and policy 1.4.0 to 1.4.1. | **High** for reproducing decisions. A replay cannot show whether a different decision would have changed the task's outcome (REPLAY.md section 1). | `eval/replay/fidelity-1.4.1-run2/`; REPLAY.md section 5 | `git show 4157e0a^:policy/routing-policy.yaml > eval/out/policy-1.4.1.yaml`, then `node eval/replay.ts --policy eval/out/policy-1.4.1.yaml --configs D,E` (the live file is now 1.5.0) |
| C-06 | **The second level of routing works.** For a sub-task, the policy picks the child's model from the written spec. The child runs on that model, and its cost goes to the parent's receipt and ceiling. A floor seen by the parent holds in its sub-tasks. | **Medium.** Shown in two live sandbox runs and in unit tests. No tuning task started a sub-task. | `docs/evidence/subtask/` (about $0.04); `plugin/tests/router.test.ts` | `tests/subtask/run_subtask_demo.sh` in the sandbox (calls Anthropic) |
| C-07 | **Routing switches off in one step, to one known model.** `/route off`, or `COPPERLINE_ROUTER=off` for a whole run, pins Claude Sonnet 5.5 at medium effort. Every later call is still recorded, as `routing_off:pinned`. Configuration A ran this way. B ran with routing off and Pi's model set to Nemotron, so the plugin only recorded. | **High.** Every A and B record carries `routing_off:pinned`. | `plugin/src/index.ts` (`/route off`, observer); A and B records in `runs/` | unit tests; `rule` in `runs/tuning-A-*/…/decisions.jsonl` |
| C-08 | **On Anthropic's API, changing effort keeps the prompt cache.** That is why the router changes effort before it changes the model. 18 of 19 effort-only changes on Haiku or Sonnet read at least 90% of the previous prompt from cache. For example, in D trial `ruNJrcU`, call 11, Haiku dropped from medium to low effort and read 31,467 of 31,469 tokens. The 19th, D `sejVWc5` call 20, came 920 s after the previous call. The 5-minute cache had expired, so this is not a cost of the effort change. | **High.** It holds on every case except one, which is explained. | `decisions.jsonl` of the counted D and E trials | `python -I eval/claims_check.py --verbose` (C-08 lines) |
| C-09 | **Returning to a model within its cache lifetime is cheap, and the estimate knows it (from plugin 1.0.2).** In D trial `swjV6Qr`, the return to Haiku read the 28,377 tokens Haiku had cached two minutes earlier. | **Medium.** One traced case plus a unit test; the returns were not counted across all runs. | `runs/tuning-D-harumiweb__exstruct-113-fill3/…swjV6Qr/` calls 12 and 22; FAILURES.md F-10 | `actual.cacheRead` of those records; unit test "F-10" |
| C-10 | **Keys never leave `.env` and the containers.** Each configuration passes only its own keys. Before a job is copied to `runs/`, it is scanned for every key value. On 2026-12-08 at 08:00 UTC, a full scan of all 2,976 files that are or would be committed found none of 5 key values. | **High** for what is committed: the scan matches exact values. It cannot see logs that were never written. | `harbor_adapter/run_config.py` (keys per configuration); `harbor_adapter/run_batch.py` `scan` | `python -I harbor_adapter/scan_keys.py`. It prints key names and counts, never values. |
| C-11 | **There is a latency target, and the tuning runs never needed it.** If the last 3 calls averaged over 60 s, the router lowers effort on the same model. It never fired in tuning: the median routed call took 3.1 s, the 90th percentile 7.2 s, and the slowest 56.9 s, over 798 calls. | **High** that it is implemented and never fired. **Low** that it matters for time per task: that time is mostly the agent's commands and tests. | `policy/routing-policy.yaml` `latency_target_per_call_seconds`; `plugin/src/policy.ts`; POLICY.md | `python -I eval/claims_check.py` (C-11 lines); unit test "latency target" |
| C-12 | **A policy change is replayed and judged by a rule fixed before the replay.** For 1.5.0, the predictions and the adoption rule were committed before the replay ran (REPLAY.md section 4). On all 67 trials, P4, P5 and P6a held, P6b failed, and the rule was met, so 1.5.0 was adopted. | **High** for the process: the commit times show the order. **Medium** for the benefit: 3 refusals and 7 switches fewer for +0.27% modelled cost, with unknown effect on outcomes. | REPLAY.md sections 4 to 6; `eval/replay/candidate-1.5.0-rc1-run2/` | `node eval/replay.ts --policy policy/candidates/routing-policy-1.5.0-rc1.yaml --configs D,E` |
| C-13 | **Best is D (router, rules engine, policy 1.5.0), chosen from tuning before the held-out list was shared.** On the 11 tuning tasks, D's pass rate equalled A's on every task, and D cost 0.46 of A's per trial. The 95% interval of the cost difference is −$0.047 to −$0.006. | **Medium.** Only 11 tasks, with D run once per task. The policy was tuned on these tasks, and D is slower than A (median 129 s against 52 s per task). | [docs/evidence/tuning/README.md](docs/evidence/tuning/README.md); `tuning-paired.md`, `tuning-summary.md` | the two commands at the top of that README |

## About results (filled from RESULTS.md after the held-out runs)

Under the updated rules (2026-12-07), A, B and Best (D) each run once on every id in
HELDOUT.md, the program's shared list. RESULTS.md reports those runs and nothing else.

Every result claim below will be computed by
`python -I eval/summarize_runs.py --split heldout --json …` from `runs/heldout-*/` and the
decision records in them:

- **Tasks passed out of the held-out total**, for A, B and Best.
- **Cost per passed task at prices paid**, split into cached input, uncached input and output.
- **Cache hit rate.**
- **Median latency per LLM call.**
- **Wall-clock time per task.**
- **Number of model switches.**

Confidence in a held-out comparison will be stated with the figure. Each configuration runs once
per task, so differences of one or two tasks are within run-to-run noise. In tuning, A's three
runs of one task disagreed on 1 of 12 tasks (mtplx-21: 2 of 3 passed). B's free tier can end a
session on NVIDIA's 429; any such run is reported as it ended.
