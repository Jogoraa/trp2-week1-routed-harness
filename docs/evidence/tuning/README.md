# Tuning runs, and why D is the Best configuration

Written 2026-12-08 08:05 UTC, before the program shares the held-out list. **These are tuning
runs. They are not results.** RESULTS.md reports only runs on the held-out ids (HELDOUT.md).

## What ran

- The tuning tasks are listed in [tasks/tuning.txt](../../../tasks/tuning.txt) (20 tasks).
- The batch was stopped after 11 tasks had run in every configuration
  (KNOWN_GAPS.md; FAILURES.md N-13).
- A 12th task, jsonargparse-827, ran in A and B only.
- pytorch-ignite (task 12) and tasks 14 to 20 did not run.
- Every trial is in `runs/tuning-<config>-<task>*/`.

Files in this folder, generated from `runs/` with no keys and no model calls:

```
python -I eval/summarize_runs.py --split tuning --json docs/evidence/tuning/tuning-rows.json > docs/evidence/tuning/tuning-summary.md
python -I eval/paired.py docs/evidence/tuning/tuning-rows.json > docs/evidence/tuning/tuning-paired.md
```

- [tuning-summary.md](tuning-summary.md): one row per trial, then the per-configuration figures.
- [tuning-paired.md](tuning-paired.md): each configuration against A, task by task.
- [tuning-rows.json](tuning-rows.json): the rows both tables are computed from.

Counted trials are the ones where the agent ran and Pi's session did not end on a provider error:

- D and E each have 8 trials that are not counted. All 16 hit Harbor's setup timeout
  (`AgentSetupTimeoutError`) at 22:10 and 22:20 on 2026-12-07, so the agent never started. The
  tasks were rerun.
- B has 6 sessions that ended on NVIDIA's 429.
- A has 1 trial that is not counted, for the same setup timeout.

## The comparison (11 tasks run by A, D and E)

From [tuning-paired.md](tuning-paired.md). Each task's pass rate is the share of its counted
trials that passed. A ran 3 times per task; the others ran once, plus reruns of trials that did
not count.

| Config | Pass rate, A | Pass rate, config | Tasks where they differ | Cost per trial vs A, difference (95% CI, t) | Cost ratio to A |
|---|---|---|---|---|---|
| D: router, rules engine | 0.79 | 0.79 | 0 of 11 | −$0.0263 [−0.0468, −0.0057] | 0.46 |
| E: router, llm-judge engine | 0.79 | 0.76 | 1 of 11 | +$0.0014 [−0.0221, +0.0250] | 1.03 |
| B: Nemotron pinned (free) | 0.79 | 0.73 | 3 of 11 | −$0.0498 | 0.00 |

From [tuning-summary.md](tuning-summary.md), over all counted tuning trials:

| Config | Passed / scored | Paid per pass | Cache hit rate | Call latency, median / p90 | Agent time per task, median / p90 | Switches per trial |
|---|---|---|---|---|---|---|
| A | 28 / 35 | $0.0613 | 86.5% | 2.7 / 6.3 s | 52 / 266 s | 0 |
| B | 8 / 12 | $0 | 94.1% | 5.1 / 16.1 s | 710 / 3001 s | 0 |
| D | 26 / 33 | $0.0287 | 86.3% | 3.4 / 6.8 s | 129 / 676 s | 0.59 |
| E | 25 / 33 | $0.0664 | 86.2% | 2.9 / 7.4 s | 188 / 480 s | 0.32 |

## Decision: Best is D

**Best is D**: Pi 1.8.0 with copperline-router 1.0.4, the rules engine, and policy 1.5.0. Its
Harbor definition is `"D"` in [harbor_adapter/run_config.py](../../../harbor_adapter/run_config.py).

**Why D:**

- **Same passes as A, task by task.** On all 11 tasks, D's pass rate equalled A's. E passed less
  on one task.
- **Under half of A's cost.** D's cost was 0.46 of A's per trial. The interval of the difference
  is below zero. E cost slightly more than A, and its interval spans zero.
- **Where E's money goes.**
  - E switched to Sonnet in the middle of a task 4 times: 3 on the judge's advice at call 11,
    and 1 because of a floor.
  - Each of those calls started on a cold Sonnet cache and cost $0.11 to $0.14.
  - D never switched to Sonnet mid-task.
  - The judge's own calls add $0.0008 per pass.
  - The judge adds 6.8 s of decision time per task, against D's 0.3 s.
- **D never failed for lack of a provider.** No D session ended on a provider error. All 16
  of D's NVIDIA refusals moved to Haiku, and the task carried on. B, which has nowhere to move, lost
  6 sessions this way.

**What speaks against D, or limits the evidence:**

- **D is slower than A:**
  - median agent time per task is 129 s against 52 s;
  - Nemotron answers more slowly (B's median call is 5.1 s);
  - refused calls wait for Pi's retry.
- **Small sample.** Eleven tasks, and D and E ran once per task. "0 of 11 tasks differ" cannot
  rule out a drop. If the two configurations disagreed on 20% of tasks, a 20-task paired
  comparison could detect only a drop of about 29 points (tuning-paired.md, last table).
- **The policy changed after these runs.**
  - These D runs used policy 1.4.0 or 1.4.1. Best runs on 1.5.0.
  - The replay over these trials (REPLAY.md) changes 13 of D's 415 decisions.
  - The replay cannot show whether those changes would alter any task's outcome.
- **The policy was tuned on these tasks.** Held-out results may be worse, which is why only
  held-out runs go into RESULTS.md.
