# REPLAY: one policy change, checked on our own decision logs before it goes live

The policy file says: "replay the change over past decision logs before it goes live". This file
does that for one change. It has four parts: the tool, a check that the tool reproduces what
happened, the change with a prediction written before the replay was run, and the result.

## 1. The tool

```
node eval/replay.ts --policy <policy.yaml> [--split tuning] [--configs D,E] [--out eval/replay/<name>]
```

It needs no keys and calls no model. For every counted trial of a routed configuration in `runs/`,
it rebuilds from Pi's own saved session (`agent/pi/sessions/*.jsonl`) the message list the router
saw before each model call, including Pi's removal of a refused reply before the retry. Then it
runs the plugin's own code on that list:

- `computeFeatures` with the replay's anchor call;
- the rules engine, recomputed, or the llm-judge's recorded answer;
- the switch-cost estimate, with each model's warm prefix taken from the replayed path;
- `decide` with the given policy.

Every call is then priced twice by the same cost model: the recorded path and the replayed path.
The cost model takes each call's prompt and output token counts. It reads from cache the part of
the prompt the serving model still has cached from its own last call within the cache lifetime,
and writes the rest.

What a replay cannot know:

- **The transcript after a changed decision is the recorded one.** Another model would have
  written other code, so a replay shows what the policy decides and what that costs. It does not
  show whether the task would pass.
- **Token counts depend on the provider.** In trial `swjV6Qr` the same context was about 35K tokens
  on NVIDIA and about 58K on Anthropic. A call the replay moves between providers is priced at the
  recorded provider's count.
- **Refusals are assumed away.** A refused call that the replay sends to another tier is assumed to
  succeed, using the usage of the recorded retry. A call the replay moves onto the cheap tier
  could have been refused; such calls are counted ("calls onto cheap").
- **The llm-judge's answers exist only where it was asked.** Where the replay would ask and the run
  did not, there is no advice. These cases are counted ("advice missing").
- **Compaction and sub-tasks are not replayed.** Such trials are skipped and listed. None occurred
  in the tuning runs so far.

## 2. Does the tool reproduce what happened?

Replaying the live policy (1.4.1) over the 15 counted D and E tuning trials logged by
2026-12-07 23:21 UTC reproduced:

- all **175 of 175** decisions (same tier, same effort, same rule text);
- every recomputed signal at every call (19 fields compared, 175 of 175 calls identical).

The trials were recorded under plugin 1.0.0 and 1.0.1 with policy 1.4.0. The later changes (F-10,
F-11, the 1.4.1 text) did not alter any decision on these runs. Output:
[eval/replay/fidelity-1.4.1/README-table.md](eval/replay/fidelity-1.4.1/README-table.md).

The modelled cost of the recorded path is within 4% of what was paid, for D ($0.228 modelled vs
$0.219 paid) and for E ($0.128 vs $0.122). The gap is mostly cache reads that one trial got from
another trial run within five minutes on the same key (KNOWN_GAPS.md, cross-trial cache).

## 3. The change

**Policy 1.5.0-rc1**
([policy/candidates/routing-policy-1.5.0-rc1.yaml](policy/candidates/routing-policy-1.5.0-rc1.yaml)):
one phrase is added to `provider_errors.avoid_tier_for_rest_of_task_when`.

```diff
-  avoid_tier_for_rest_of_task_when: [..., "balance", "402"]
+  avoid_tier_for_rest_of_task_when: [..., "balance", "402", '"title":"too many requests"']
```

**Why.**
- NVIDIA's free API refused 4 calls in the routed tuning runs with
  `429 {"status":429,"title":"Too Many Requests"}`: two in D, two in E. This is the cheap tier,
  shared on one key with config B and the parallel trials.
- Policy 1.4.1 treats this as a passing refusal. The retry moves up to mid, and a later step-down
  can send the task back to the same tier.
- That happened in D, exstruct-113, trial `swjV6Qr`. Refused at call 22, the router moved to mid.
  At call 29 it stepped down to cheap again. At call 33 it was refused again.
- Each return costs a refused call, Pi's wait before the retry (6 s here), and two model switches.
  The step-down at call 29 was the trial's third switch, the most the policy allows. From then
  on, a step-up for quality would have been blocked by the no-switch rule. The refusal at call 33
  forced a fourth switch.

**How narrow.** The phrase is the JSON title NVIDIA's API returns, so the change applies to that
refusal only. Anthropic's 429 body (`rate_limit_error`) does not contain it. This matters
because avoiding mid after an Anthropic refusal would push the rest of a task to Sonnet.

## 4. Prediction (written before the change was replayed)

Committed together with this file and the tool, before `eval/replay.ts` was run on the candidate.
The commit time is the evidence.

On the 15 trials logged now (D 8, E 7):

- **P1.** Exactly one trial changes: D `swjV6Qr`.
  - Its first changed decision is call 29, which recorded a step-down to cheap and replays as mid.
  - Calls 29 to 32 stay on mid/medium.
  - The refusal at call 33 does not happen (1 refusal avoided, 2.3 s).
  - Its model switches go from 4 to 2.
- **P2.** No E trial changes. In both E trials with a refusal (`2avDBJM`, `KTqT8bW`), the router
  stayed on mid after the refusal anyway.
- **P3.** The modelled cost of `swjV6Qr` rises by between $0.001 and $0.01. D's modelled total
  rises by less than 5%.

On all D and E tuning trials once the tuning batch is complete:

- **P4.** Only trials with a recorded NVIDIA 429 change. This holds by construction, since the
  change only touches the refusal phrase list. It is a check on the tool.
- **P5.** At most half of the D and E trials with a 429 change. The rest stay on mid after the
  first refusal, as E did so far.
- **P6.** The modelled cost of D and E together rises by less than 2%. Refusals avoided are at
  least the number of changed trials.

**Decision rule, fixed now.** Adopt 1.5.0 for the Best configuration before the Friday freeze if:
- the fidelity check stays at 100% on the full tuning set;
- P4 holds;
- the modelled cost rises by less than 2%.

Otherwise keep 1.4.1. What adopting buys: fewer refused calls, and fewer switches spent on
returns to a refusing tier. What it costs: calls on Haiku that could have been free on Nemotron.
The replay cannot see quality, so the decision rests on refusals, switches and cost.

## 5. Result

### Run 1: the 15 trials the prediction was written on (2026-12-07 23:22 UTC)

Output: [eval/replay/candidate-1.5.0-rc1-run1/README-table.md](eval/replay/candidate-1.5.0-rc1-run1/README-table.md).

| | Predicted | Replayed | Held? |
|---|---|---|---|
| Trials that change | exactly one, D `swjV6Qr` | one, D `swjV6Qr` (14 others: 0 changes) | yes |
| First changed decision | call 29, cheap → mid | call 29: recorded cheap/medium `step_down:tests_pass_for_2_calls`, replayed mid/medium `step_down:tests_pass_for_2_calls+avoid_unavailable` | yes |
| Calls kept on mid | 29 to 32 | 29 to 33 (5 calls taken off cheap) | yes |
| Refusals avoided | 1 (call 33, 2.3 s) | 1 (2.3 s); the retry at call 33 is not needed | yes |
| Model switches in that trial | 4 → 2 | 4 → 2 | yes |
| E trials changed | none | none (90 of 90 decisions as recorded) | yes |
| Modelled cost of `swjV6Qr` | +$0.001 to +$0.01 | $0.0219 → $0.0264 (+$0.0045) | yes |
| D's modelled total | under +5% | $0.2279 → $0.2324 (+2.0%) | yes |

What the numbers mean:

- The extra $0.0045 is five calls on Haiku that were free on Nemotron. The largest part is call
  33, the replacement for the refused call.
- That call is priced with the recorded retry's 65K-token prompt, against a mid cache that holds
  only the 37K tokens of the NVIDIA-counted calls 29 to 32. Because the replay prices calls at
  the recorded provider's token counts (section 1), this overstates the write. With Anthropic's
  counts for calls 29 to 32, the cache would have held about 58K tokens, and call 33 would have
  written about 7K tokens rather than 28K.
- On the other side, the replay prices calls 29 to 32 at NVIDIA's lower counts, which understates
  them. Both effects are under a cent.

### Run 2: all D and E tuning trials

To be run when the tuning batch ends, against P4 to P6 and the decision rule in section 4.
