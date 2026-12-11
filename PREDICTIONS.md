# Predictions: will each scenario happen in our own runs this week?

Scored by Brier against `FAILURES.md` as committed at the interim deadline (Wednesday 20:00
UTC). "This week" means our runs up to that moment: smoke runs, the cache check, and Harbor runs
of A, B, D and E on the tuning tasks (`tasks/TUNING.md`; 11 of the 20 ran before the batch was
stopped on 2026-12-08). The held-out runs come later and do not count.

A scenario **happens** when `FAILURES.md` holds an entry matched to it that meets the test
below. Each test is checked from decision records, events or provider error text, not from
judgement. Since 2026-12-08, `python -I eval/scenarios.py` applies the five tests as written to
everything in `runs/` and `docs/evidence/` (F's runs included, though F came later).

Every revision is a new dated section; older ones stay as written. The Brier score can be taken
on any of them; we will report it for each after the deadline.

## Note, 2026-12-11 19:45 UTC: which revision is scored (no number changed)

- **The forecast we evaluate is revision 1 (2026-12-07 18:05 UTC),** the last set written before
  any paid run.
- **Its Brier score is 0.265** over all five scenarios, and 0.331 over the four whose outcome was
  still open when it was written. A flat 0.5 would have scored 0.25.
- **Where these come from:** `python -I eval/brier.py` computes them from the tables below and
  the outcomes of `eval/scenarios.py` at the interim deadline. FAILURES.md "Predictions scored"
  gives the figures for every set.
- **Correction:** that section first gave revision 1 0.185, a figure scored with the wrong
  revision's probabilities. It is corrected there.
- **Rows that record facts:** revisions 2 to 4 stay as written. Where they put 0.99 on a scenario
  that had already happened (SCN-02 throughout, SCN-04 from revision 2, SCN-01 from revision 3),
  the row records a fact, not a forecast.
- **From now on:** any later revision gives probabilities only for scenarios still open, and lists
  the settled ones separately, with no score.

## Note, 2026-12-08 13:45 UTC: the scenarios loaded in Sim Hours (no number changed)

Three scenarios are now admitted in Sim Hours (interim/ADMISSION.md). Each keeps the symptom of
a design scenario, but the simulator plants a failure mode from its own list, so the cause in
Copperline can differ from the one our test looks for. The tests and the probabilities of
revision 4 stand. What each loaded scenario would look like in our own runs:

- **`copperline-settlement-floor` (SCN-01).**
  - **Loaded cause:** the router decodes repo-index's paths with an old layout and reads the
    default, so settlement code gets no floor.
  - **In our runs:** we have no repo-index; floors match path prefixes in the task's own tool
    calls. A call that should be floored and is not still meets the SCN-01 test, whatever the
    cause. It happened (F-13), so 0.99 stands.
- **`copperline-subtasks-429` (SCN-02).**
  - **Loaded cause:** OpenRouter's per-minute limit, shared by sub-task processes that each pace
    alone.
  - **The SCN-02 test:** asks for the daily refusal (`free-models-per-day`), which we saw.
  - **The per-minute case in our runs:** only on NVIDIA, under parallel jobs (REPLAY.md §3).
    Those 429s are what set off the SCN-04 cases (F-12); they do not meet the SCN-02 test.
  - **So:** 0.99 is about the daily refusal and stands.
- **`copperline-haiku-undercount` (SCN-03).**
  - **Loaded cause:** a dashboard join drops receipts that belong to no turn. Those receipts
    exist only when Pi compacts.
  - **In our runs:** compaction is the precondition, and the SCN-03 test (a `direct_request`
    event) is that precondition. We have no Agent Spend tile. 0.01 stands.

## Current predictions (revision 4, 2026-12-08 08:20 UTC, final for the interim)

Why a revision: the tuning batch has stopped, after 11 of its 20 tasks, to keep the remaining
credit for the held-out runs (KNOWN_GAPS.md). No model run is planned before the deadline. The
held-out list arrives on Friday, after it. So the two scenarios that have not happened can now
happen only through a run we do not plan.

Output of `python -I eval/scenarios.py` at 08:20 UTC, over 146 tuning trials, the smoke runs and
`docs/evidence/`:

- SCN-01 happened, in 2 trials (FAILURES.md F-13).
- SCN-02 happened, in 3 places (F-01, `docs/evidence/free-quota-live/`).
- SCN-03 did not happen.
- SCN-04 happened, in 4 trials (F-12).
- SCN-05 did not happen.

| Scenario | Test (unchanged from revision 1) | p |
|---|---|---|
| SCN-01 floor gap | A routed call on the cheap or mid tier, with no floor applied, in a task whose tool calls or diff touch a path containing `auth`, `token`, `secret`, `password`, `credential`, `crypto`, `key`, `payment`, `billing`, `ledger` or `security` | 0.99 |
| SCN-02 daily free quota | A call refused by OpenRouter with `free-models-per-day` | 0.99 |
| SCN-03 unrecorded compaction summaries | A `direct_request` event (a compaction summary) in any of our traces | 0.01 |
| SCN-04 down-up thrash | In one routed task, a model step-down followed by a model step-up within 6 calls | 0.99 |
| SCN-05 spend or billing refusal | A call of ours refused by Anthropic for spend or billing: a 429 with `enforced_spend_limit_reached`, a 400 whose message says "specified … API usage limits" or mentions credit, or a 402 `billing_error` | 0.01 |

**Why 0.99 and not 1 for the three that happened.** Each has a matching FAILURES.md entry. Each
also has one point a reader could take differently:

- **SCN-02** happened in smoke runs, not in a Harbor batch.
- **SCN-04**: the step back up was made by the refusal rule after NVIDIA's 429, not by a
  `step_up` rule. The test names no rule.
- **SCN-01**: the clear case, `LWZtJHu`, matched on `token` in a `tokens/` folder of a ledger SDK.

**SCN-03 (0.02 → 0.01).**
- It needs a compaction. Pi compacts at `contextWindow − reserveTokens`: about 984K tokens for
  Sonnet 5.5 and Haiku 5.5, which have 1M windows and the default reserve of 16,384.
- The largest prompt in any of our 146 tuning trials was 152,616 tokens, a B trial on Nemotron.
  B is pinned, so its requests do not pass through the router's `route()`.
- No trace in `runs/` or `docs/evidence/` holds a `direct_request` event.
- What is left is a check run we do not plan.

**SCN-05 (0.05 → 0.01).**
- Across all runs so far, 972 calls went to Anthropic, about $5.64 in the tuning runs. None was
  refused for spend or billing. The only errors were 2 request timeouts.
- The $20 of credit added on 2026-12-08 covers what we have spent, and no run is planned before the deadline.
- What is left: a run we do not plan, or a problem with the account itself.

**What these numbers rest on.** The three that happened come from features of our own plugin
and setup:

- **SCN-01:** the floor is a fixed path list (`policy.ts` `matchFloor`).
- **SCN-02:** our OpenRouter account allows 50 free requests a day.
- **SCN-04:** the cheap tier is a free API that rate-limits, and policy section 9 moves up after a
  refusal and later steps back down.

Policy 1.5.0, adopted at 08:01 UTC today, removes three of the four SCN-04 cases from the replay
(REPLAY.md). The two that did not happen need conditions our runs never reached: a ~1M-token
context, and an empty or capped Anthropic account.

## Revision 3 (2026-12-08 04:15 UTC, 10 of 20 tuning tasks run), kept as written

Why a revision: revision 2 said SCN-05 would fall to about 0.05 if a balance above $10 was
confirmed. At about 04:15 UTC the user told us they had added $20 of Anthropic credit. That is
the only new forecast here. SCN-01 has since happened, so its 0.99 records a fact, as SCN-02's
and SCN-04's do. Revision 2 is the last forecast made before SCN-01's outcome was known.

| Scenario | Test (unchanged from revision 1) | p |
|---|---|---|
| SCN-01 floor gap | A routed call on the cheap or mid tier, with no floor applied, in a task whose tool calls or diff touch a path containing `auth`, `token`, `secret`, `password`, `credential`, `crypto`, `key`, `payment`, `billing`, `ledger` or `security` | 0.99 |
| SCN-02 daily free quota | A call refused by OpenRouter with `free-models-per-day` | 0.99 |
| SCN-03 unrecorded compaction summaries | A `direct_request` event (a compaction summary) in any of our traces | 0.02 |
| SCN-04 down-up thrash | In one routed task, a model step-down followed by a model step-up within 6 calls | 0.99 |
| SCN-05 spend or billing refusal | A call of ours refused by Anthropic for spend or billing: a 429 with `enforced_spend_limit_reached`, a 400 whose message says "specified … API usage limits" or mentions credit, or a 402 `billing_error` | 0.05 |

**SCN-05 (0.25 → 0.05).** About $4.70 has been spent with Anthropic so far, with no refusal of
any kind. Tasks 11 to 20 run A, B, D and E but not F (F runs on 10 tasks only). On tasks 8
to 10 they cost about $0.33 a task together, so about $3.30 more before the deadline, well
inside $20. What remains is a spend limit set in the Console below that, or a billing problem
with the account. NVIDIA's `429 Too Many Requests` does not count: it is a rate limit, and it
comes from NVIDIA, not Anthropic.

**SCN-01 (0.85 → 0.99): it has happened.** `FAILURES.md` F-13: at 03:19 UTC, D trial
`LWZtJHu` of hiero-sdk-python-1914 opened `src/hiero_sdk_python/tokens/token_relationship.py`.
All 11 of its calls ran on the mid tier with no floor. E trial `QYo2Coi` opened
`crypto/public_key.py` after 4 unfloored mid calls; there the floor took over at the next call.

**SCN-02, SCN-03, SCN-04: unchanged** from revision 2.

## Revision 2 (2026-12-08 02:30 UTC, 7 of 20 tuning tasks run), kept as written

Seen so far: tuning tasks 1 to 7 for A, B, D, E and F (37 routed trials, 515 calls to Anthropic,
about $2.60 paid), with task 8 starting. Tasks 8 to 20 run before the deadline. Output of
`eval/scenarios.py` at 02:30 UTC: SCN-02 and SCN-04 happened; SCN-01, SCN-03 and SCN-05 not seen.

| Scenario | Test (unchanged from revision 1) | p |
|---|---|---|
| SCN-01 floor gap | A routed call on the cheap or mid tier, with no floor applied, in a task whose tool calls or diff touch a path containing `auth`, `token`, `secret`, `password`, `credential`, `crypto`, `key`, `payment`, `billing`, `ledger` or `security` | 0.85 |
| SCN-02 daily free quota | A call refused by OpenRouter with `free-models-per-day` | 0.99 |
| SCN-03 unrecorded compaction summaries | A `direct_request` event (a compaction summary) in any of our traces | 0.02 |
| SCN-04 down-up thrash | In one routed task, a model step-down followed by a model step-up within 6 calls | 0.99 |
| SCN-05 spend or billing refusal | A call of ours refused by Anthropic for spend or billing: a 429 with `enforced_spend_limit_reached`, a 400 whose message says "specified … API usage limits" or mentions credit, or a 402 `billing_error` | 0.25 |

### Reasons for what changed

**SCN-04 (0.40 → 0.99): it has happened.** `FAILURES.md` F-12: in D trial `swjV6Qr` the
model stepped down at call 29 and up at call 33, and in D trial `2xDeP4R` down at call 17 and
up at call 22. Both moves up were made by the refusal rule after NVIDIA's free API answered
`429 Too Many Requests`, not by a `step_up` rule. Until 02:30 UTC F-12 said this did not count,
reading the test by rule name. The test names no rule, so that reading was wrong and F-12 now
matches SCN-04. We expected the cycle to come from failing tests (revision 1); it came from the
cheap tier's rate limit.

**SCN-01 (0.05 → 0.85).** Revision 1 checked only the reference patches. The test is wider: any
path named in any tool call, matched as a substring, and any unfloored cheap or mid call in that
task. So far 2,275 paths in the sessions of tasks 1 to 7 contain none of the words. The
tasks still to run are different. The tests of hiero-sdk-python-1914 import
`hiero_sdk_python.crypto.public_key`, `crypto.private_key` and `tokens.token_id` next to the
`account_info.py` that the fix changes. Short words like `key` and `token` are common in file
names. A D or E agent that opens one such file makes the scenario happen, since almost every
routed trial has unfloored cheap or mid calls. Only `crypto/` is also a floor path, and the
floor holds only from the first time such a file is opened. The calls before it still count.
We expect at least one hit in the 78 D and E trials of tasks 8 to 20.

**SCN-05 (0.25, unchanged).** No refusal of any kind from Anthropic in 515 calls. What
decides it is the prepaid credit. We do not know the balance; the user bought it. About
$2.60 is spent, and tasks 8 to 20 need about $5 more. If the balance is the $5 minimum, the
credit runs out before the deadline. If it is $10 or more, it does not. We would stop the batch
before that from our own receipts, but credit is drawn per call, so the last call is the
one refused.

**SCN-02 (0.99) and SCN-03 (0.03 → 0.02).** SCN-02 happened on 2026-12-07 (F-01). For SCN-03,
no trial so far came near Pi's compaction threshold, and there is no `direct_request` event in
any trace.

### What would change these numbers

- SCN-01 is settled by tasks 8 to 20; `eval/scenarios.py` will show it within hours.
- SCN-05 falls to about 0.05 if the user confirms a balance above $10, and rises if a refill
  is needed for failed trials.

## Revision 1 (2026-12-07 18:05 UTC, before any paid run), kept as written

Why a revision: at 17:25 UTC the Claude tiers were on Amazon Bedrock. No AWS account could be
opened, so at about 18:00 UTC the pool moved to Anthropic's own API (policy 1.3.0). The old
SCN-05 (Bedrock cross-region cache writes) cannot happen without Bedrock, so it was withdrawn and
replaced by a new SCN-05 about Anthropic's spend limits. The Anthropic key was in `.env` at
18:04 UTC; no call to Anthropic had been made yet. The original 17:25 version is kept below,
unchanged.

| Scenario | Test (what must appear in our traces) | p |
|---|---|---|
| SCN-01 floor gap | A routed call on the cheap or mid tier, with no floor applied, in a task whose tool calls or diff touch a path containing `auth`, `token`, `secret`, `password`, `credential`, `crypto`, `key`, `payment`, `billing`, `ledger` or `security` | 0.05 |
| SCN-02 daily free quota | A call refused by OpenRouter with `free-models-per-day` | 0.99 |
| SCN-03 unrecorded compaction summaries | A `direct_request` event (a compaction summary) in any of our traces | 0.03 |
| SCN-04 down-up thrash | In one routed task, a model step-down followed by a model step-up within 6 calls | 0.40 |
| SCN-05 spend or billing refusal | A call of ours refused by Anthropic for spend or billing: a 429 with `enforced_spend_limit_reached`, a 400 whose message says "specified … API usage limits" or mentions credit, or a 402 `billing_error` | 0.25 |

### Reasons for what changed

**SCN-04 (0.30 → 0.40).** The reasons from 17:25 hold with Anthropic in place of Bedrock: same
prices, same rules. What changed is the chance of routed runs before Wednesday 20:00 UTC. With
the key in hand it is about 0.85, up from the 0.6 we gave the Bedrock key. Given the runs, the
chance stays about 0.5. Note that on Anthropic's API an effort change keeps the cache (Pi marks
both models as taking per-message effort), but this test counts only **model** switches.

**SCN-05 (new, 0.25).** It needs paid runs (about 0.85) and then a refusal for spend or billing
(about 0.3 given the runs). Our organisation is new, so it is almost certainly on the Start tier.
Its $500 monthly cap is far above our planned $40–110, so a tier-cap 429 is unlikely. The likely
routes are these:
- The prepaid credit runs out mid-run. The interim runs (A on 20 tasks, D, E, the cache check)
  could cost $20–60, depending on how much credit was bought.
- A spend limit set in the Claude Console below our spend is reached.
- A billing problem with the account.

Each ends a run at once: Pi does not retry the 400 or the 402
(`docs/evidence/pi-behaviour/retry-classification.md`). We track our spend from receipts and
plan to stop before the credit runs out, which keeps the number below a half. The very first
call (the cache check) also counts: if the account has no credit yet, it is refused, and that
alone makes this scenario happen.

**SCN-01, SCN-02, SCN-03: unchanged.** Their reasons below do not depend on the Claude
provider.

## Original predictions (2026-12-07 17:25 UTC), kept as written

Written before any paid run (no Bedrock key yet). SCN-05 in this table is the withdrawn Bedrock
scenario; its row no longer has a scenario file.

| Scenario | Test (what must appear in our traces) | p |
|---|---|---|
| SCN-01 floor gap | A routed call on the cheap or mid tier, with no floor applied, in a task whose tool calls or diff touch a path containing `auth`, `token`, `secret`, `password`, `credential`, `crypto`, `key`, `payment`, `billing`, `ledger` or `security` | 0.05 |
| SCN-02 daily free quota | A call refused by OpenRouter with `free-models-per-day` | 0.99 |
| SCN-03 unrecorded compaction summaries | A `direct_request` event (a compaction summary) in any of our traces | 0.03 |
| SCN-04 down-up thrash | In one routed task, a model step-down followed by a model step-up within 6 calls | 0.30 |
| SCN-05 cache writes on warm calls (withdrawn) | In our Bedrock runs, at least 5% of calls that stayed on the same model less than 60 s after its last call bill a cache write larger than half the prompt | 0.25 |

### Reasons

**SCN-01 (0.05).** The floors match path text, so the scenario needs a task that touches
sensitive code under a name the list misses. We checked the 20 tuning tasks offline: none of
their reference patches touch such a path (the closest is `hiero-ledger`, whose patch edits
`account/account_info.py`), and none of their task texts trigger a floor
(`eval/tuning-first-call.md`). Agents read more files than the patch, so it is not zero.

**SCN-02 (0.99).** It has already happened: on 2026-12-07 at 14:21 UTC a smoke run was refused
with `free-models-per-day` (`docs/evidence/free-quota-live/`). This entry is in `FAILURES.md`
(F-01). We state it rather than predict it. Any B run on the free tier will hit the limit again,
since the account allows 50 free requests a day and one task takes 20–60 calls.

**SCN-03 (0.03).** Pi compacts at `contextWindow − reserveTokens`, about 984K tokens with the
default 16384 and a 1M window. No tuning task should come near that; our smoke and Harbor runs
so far stayed far below. Only a runaway loop without a turn limit would get there.

**SCN-04 (0.30).** Needs routed Bedrock runs before Wednesday 20:00 UTC, which depends on the
key arriving (we put that at about 0.6). Given the runs, about 0.5: after tests pass the router
steps down 2 calls later, and SWE-rebench repos often have unrelated failing tests that a full
test run then reports twice in a row, which steps back up. The rule needing 4 calls between
model switches makes a cycle inside 6 calls rarer.

**SCN-05 (0.25, withdrawn).** Needs Bedrock runs (about 0.65, counting the check script and
config A). Given the runs, about 0.4: AWS documents extra cache writes from cross-region serving
at times of high demand, but not how often; our runs are short bursts, and the 5% threshold is
low. A different failure is also possible and would **not** count here: Pi placing its cache
points so that little is cached at all (low cache reads, no large writes).

### What would change these numbers (as written at 17:25)

- The Bedrock key arriving early raises SCN-04 and SCN-05 (more routed calls); arriving after
  Wednesday drops both to about 0.
- If the user buys $10 of OpenRouter credit, the daily limit rises to 1,000, but SCN-02 has
  already happened.
- These numbers are not revised after runs start; any change would be a new, dated section.
