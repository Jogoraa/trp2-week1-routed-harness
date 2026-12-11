# Results: held-out runs

This file reports the runs on the five held-out tasks and nothing else. The tasks are the shared list in
[HELDOUT.md](HELDOUT.md), committed at 2026-12-11 12:21:59 UTC. Tuning runs are reported apart, in
[docs/evidence/tuning/README.md](docs/evidence/tuning/README.md).

- **Configurations.** **A** is Pi pinned to Claude Sonnet 5.5 at medium effort. **B** is Pi pinned
  to Nemotron 3 Ultra on NVIDIA's free API. **Best** is **D**: the router with the rules engine and
  policy 1.5.0, chosen from tuning before the list was shared (CLAIMS.md C-13).
- **Code.** The runs started from commit `0b676ee`, tagged `heldout-run`: plugin 1.0.4,
  policy 1.5.0, Pi 1.8.0, Harbor 0.28.0. Every Best record carries `plugin_version` 1.0.4 and
  `policy_version` 1.5.0 ([traces/INDEX.md](traces/INDEX.md)).
- **When.** Each configuration ran once on each task, one trial at a time. The 15 trials started
  between 12:25 and 17:23 UTC on 2026-12-11.
- **How.** The batch command:
  `python -I harbor_adapter/run_batch.py --split heldout --plan A:1,B:1,D:1 --tasks tasks/heldout.txt --parallel 1 --max-usd 15`.
  Its log is [docs/evidence/heldout/heldout-batch.log](docs/evidence/heldout/heldout-batch.log).
- **Figures.** Every figure below comes from
  `python -I eval/summarize_runs.py --split heldout --json docs/evidence/heldout/heldout-rows.json`, run over
  `runs/heldout-*/`. Its full output is [docs/evidence/heldout/heldout-summary.md](docs/evidence/heldout/heldout-summary.md).
  The decision records are in `traces/heldout/<config>/<task>/`.

## The table

| | A: Sonnet 5.5 pinned | B: Nemotron pinned | Best: D, router |
|---|---|---|---|
| **Tasks passed** | **2 of 5** | **1 of 5** | **2 of 5** |
| Paid in total | $0.2840 | $0.0000 | $0.0534 |
| **Cost per passed task** (paid in total ÷ tasks passed) | **$0.1420** | $0.0000 | **$0.0267** |
| of which cached input | $0.0111 | $0 | $0.0057 |
| of which uncached input (cache writes included) | $0.0784 | $0 | $0.0130 |
| of which output | $0.0525 | $0 | $0.0080 |
| Cache hit rate (cache-read tokens ÷ all prompt tokens) | 78.0% | 93.7% | 86.1% |
| **Median latency per LLM call** (90th percentile) | **2.5 s** (5.9 s) | **5.8 s** (26.1 s) | **3.4 s** (13.3 s) |
| **Wall-clock time per task**, median (90th percentile) | **27 s** (36 s) | **1,608 s** (3,000 s) | **151 s** (845 s) |
| **Model switches**, total over 5 tasks | 0 | 0 | **3** (in 2 tasks) |
| Effort changes on the same model, total | 0 | 0 | 6 |
| LLM calls, total (failed) | 31 (0) | 392 (65) | 106 (1) |

Definitions, from `eval/summarize_runs.py`:

- **Prices paid.** For A and Best this is the plugin's receipt, which matches Harbor's
  `agent_result.cost_usd`. B's calls went to NVIDIA's free endpoint, so it paid $0. Its "cost per
  passed task" is $0, but B is the slowest configuration by far.
- **Cost per passed task** divides the whole spend, failed tasks included, by the number of tasks
  passed. The cached / uncached / output rows split that figure, so they add up to it.
- **Wall-clock time per task** is Harbor's agent execution time, from the agent's start to its
  end. It includes the plugin's own decision time (mean per task: A 15 ms, B 245 ms, Best 49 ms).
  It leaves out building the task's Docker image and running the tests, which are the same for
  every configuration.
- **Switches** count calls answered by a different model from the call before. Changes of effort
  on the same model are counted apart.

## Per task

| Task | A | B | Best (D) |
|---|---|---|---|
| nesquena__hermes-webui-330_interface | fail, $0.0775, 28 s, 6 calls | fail, $0, 586 s, 44 calls | fail, $0, 563 s, 34 calls, all on Nemotron |
| pyinfra-dev__pyinfra-1679_interface | fail, $0.0392, 19 s, 3 calls | fail, $0, 1,386 s, 87 calls | fail, $0.0117, 104 s, 14 calls, all on Haiku |
| copier-org__copier-2646 | **pass**, $0.0594, 36 s, 10 calls | fail, $0, 3,000 s, 63 calls (time limit) | **pass**, $0.0215, 845 s, 29 calls: Nemotron 20, then Haiku 9 (1 switch) |
| olofk__fusesoc-776_interface | **pass**, $0.0345, 17 s, 4 calls | **pass**, $0, 3,000 s, 52 calls (time limit) | **pass**, $0.0052, 111 s, 13 calls, all on Haiku |
| sigma67__ytmusicapi-909_interface | fail, $0.0734, 27 s, 8 calls | fail, $0, 1,608 s, 146 calls (59 failed) | fail, $0.0149, 151 s, 16 calls: Haiku 14, Nemotron 2 (2 switches) |

Trial ids, rewards and costs per row are in [docs/evidence/heldout/heldout-summary.md](docs/evidence/heldout/heldout-summary.md).
Each trial's Harbor output is in `runs/heldout-<config>-<task>/<trial>/`: `result.json`,
`verifier/test-stdout.txt`, and, for A and Best, `agent/copperline/receipt.txt`.

## What the results say, and what they cannot

- **Best passed exactly the tasks A passed, at about a fifth of A's cost.** It passed `copier` and
  `fusesoc` and failed the other three, as A did. It paid $0.0534 against A's $0.2840, which is
  0.19 of A's spend. The paired difference per task (Best − A) has a mean of −$0.0461. Its 95%
  interval is −$0.0728 to −$0.0195 (t = −4.81, 4 degrees of freedom, `docs/evidence/heldout/heldout-rows.json`).
  Best was cheaper on every one of the five tasks.
- **Five tasks cannot show a pass-rate loss.** The paired outcomes agree on all five tasks, so
  there is no discordant pair. But A passed only 2, so the largest loss possible here was 2 tasks.
  Even 2 of 2 discordant pairs in one direction gives a two-sided exact sign-test p of 0.5. Even
  5 of 5 would give 0.0625. **No pass-rate drop is detectable with this design.** The result is
  "no difference seen on five tasks", not "no loss". In tuning, A's own three runs of one task
  disagreed on 1 of 12 tasks.
- **Best is slower than A.** Its median time per task was 151 s against A's 27 s; the 90th
  percentiles were 845 s and 36 s. The time goes to the free cheap tier: Nemotron's median call
  took 5.8 s in B, against 2.5 s for Sonnet in A. On `copier`, Best spent 20 calls on Nemotron
  before the step-up rule moved it to Haiku.
- **Where the router started.** On its first call the rules engine sent two tasks to the cheap
  tier (`hermes-webui`, `copier`: short task text, score 0). It sent three to mid, which is Haiku
  (`fusesoc`, `pyinfra`, `ytmusicapi`: long task text or several code blocks). No call went to the
  strong tier, Sonnet: no floor matched and no rule asked for it. The rule for each call is in
  `policy.rule` and `policy.because` of each record.
- **The one cost of starting cheap that we can see:** on `hermes-webui` Best stayed on Nemotron for
  all 34 calls and failed. At call 11, after 10 calls without progress, the step-up rule fired.
  The policy raises effort before it changes model (`raise_effort_before_model`), so this first
  step-up only raised Nemotron from medium to high effort. The agent then made progress, so a
  second step-up, which would have changed the model, never came. By call 31 the agent's own test
  run passed (`engine:lower`, "tests now pass"), but the task's hidden tests failed. A failed the
  same task on Sonnet in 6 calls, so we cannot say that moving up would have passed it.
- **Do not read savings off the receipt's "pinned" line.** Each Best receipt also prices its own
  calls at Sonnet 5.5's rates, labelled ESTIMATE: $1.6347 over the five tasks. That figure reprices
  Best's own, longer path (106 calls). A's real runs of the same tasks took 31 calls and cost
  $0.2840. The saving is the difference from A, not from the estimate.
- **B passed `fusesoc` after its time limit.** Harbor stopped the agent at 3,000 s
  (`AgentTimeoutError`) and the tests then passed on the code it had written. Under the held-out
  rule (README, "Held-out runs") a trial counts as it ended, so this is a pass. B's `copier` trial
  hit the same limit and failed.

## Switch decisions (Best)

Best switched model three times. Each record has the stay and switch estimates the policy saw.

- **`copier`, call 21, Nemotron to Haiku 5.5.** This was the second `step_up:calls_without_progress`.
  The first, at call 11, had raised Nemotron's effort to high. After 10 more calls without progress
  the rule moved up a tier. Staying on the free tier was estimated at $0. Switching meant writing
  the 39,750-token prefix to Haiku's cache: estimated $0.0052, a premium a quality step-up is
  allowed to pay (policy section 6). Anthropic billed 55,865 written tokens for that call: $0.0070
  on the input side, against $0.0050 estimated. That is 28% under in tokens. The estimate carries
  the prefix size Nemotron reported, and Anthropic's tokenizer counts the same text as more tokens.
  This is a known gap ("Token counts differ between providers" in KNOWN_GAPS.md; in tuning, 21,389
  estimated against 32,743 billed). Haiku then finished the task in 9 calls, and it passed.
- **`ytmusicapi`, call 13, Haiku to Nemotron** (`step_down:quiet_calls_with_progress`, after 12
  quiet calls with progress). **Call 14**: NVIDIA refused the call with
  `429 {"status":429,"title":"Too Many Requests"}`. Pi retried, and the refusal rule moved the
  retry back to Haiku (`provider_error:move_up`). Under policy 1.5.0, the change REPLAY.md tested,
  this 429's title marks the cheap tier as avoided for the rest of the task. The record says so
  ("the refusal lasts, so cheap is avoided for the rest of the task"). The task ended one call
  later, on Haiku. This down-then-up within 6 calls meets PREDICTIONS.md SCN-04 (FAILURES.md F-14).

## Incidents during the runs

- **Best `copier`, first attempt, 14:52 UTC.** Docker Desktop did not answer Harbor's check, and
  Harbor stopped with "Docker daemon is not running" before creating a trial. No container ran,
  there was no model call, and it cost $0. `run_batch.py` retried it, and the retry is the trial
  reported above. The failed attempt's console is kept as
  `docs/evidence/heldout/heldout-D-copier-org__copier-2646.attempt1-no-result.console.txt` (FAILURES.md N-14).
- **B on NVIDIA's free API.** 65 of B's 392 calls failed. All 59 failures on `ytmusicapi` were
  `429 {"status":429,"title":"Too Many Requests"}`. Pi waited each one out and retried with the
  retry settings in `harbor_adapter/routed_pi.py` (FAILURES.md N-12), and no B session ended on
  an error. Two B trials reached Harbor's 50-minute limit.

## Task validity

We ran Harbor's `oracle` agent once on each id after the runs, with no model and no keys
([docs/evidence/heldout-oracle/](docs/evidence/heldout-oracle/README.md)). It applies the task's
reference solution and runs its tests. The reference solution passed four tasks and **failed
`ytmusicapi-909`**.

That task's tests call YouTube Music's live web API, and three of its 25 tests fail on the
service's answer that day (`KeyError: "Unable to find 'contents' …"`). A's patch failed and passed
the very same tests as the reference solution: 22 passed, the same 3 failed. **So no configuration
could pass `ytmusicapi` on 2026-12-11.** The table still counts it as a fail for all three, as
the rules ask.

On the four tasks that could be passed, the counts are A 2 of 4, B 1 of 4 and Best 2 of 4. The
costs and times above do include `ytmusicapi`'s trials.

## Reproduce

```sh
python -I harbor_adapter/run_batch.py --split heldout --plan A:1,B:1,D:1 --tasks tasks/heldout.txt --parallel 1 --max-usd 15
python -I eval/summarize_runs.py --split heldout --json docs/evidence/heldout/heldout-rows.json
python -I eval/assemble_traces.py
python -I eval/scenarios.py --before 2026-12-12T20:00:00Z
```

A rerun will not give the same rows. The models are sampled, NVIDIA's free endpoint changes with
its load, and at least one task's tests call a live web service (see "Task validity").
