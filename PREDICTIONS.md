# Predictions: will each scenario happen in our own runs this week?

Written 2026-12-07 17:25 UTC, before any paid run (no Bedrock key yet). Scored by Brier against
`FAILURES.md` as committed at the interim deadline (Wednesday 20:00 UTC), so "this week" here
means our runs up to that moment: smoke runs, the Bedrock check, and Harbor runs of A, B, D and
E on the 20 tuning tasks (`tasks/TUNING.md`). The held-out runs come later and do not count.

A scenario **happens** when `FAILURES.md` holds an entry matched to it that meets the test
below. Each test is checked from decision records, events or provider error text, not from
judgement.

| Scenario | Test (what must appear in our traces) | p |
|---|---|---|
| SCN-01 floor gap | A routed call on the cheap or mid tier, with no floor applied, in a task whose tool calls or diff touch a path containing `auth`, `token`, `secret`, `password`, `credential`, `crypto`, `key`, `payment`, `billing`, `ledger` or `security` | 0.05 |
| SCN-02 daily free quota | A call refused by OpenRouter with `free-models-per-day` | 0.99 |
| SCN-03 unrecorded compaction summaries | A `direct_request` event (a compaction summary) in any of our traces | 0.03 |
| SCN-04 down-up thrash | In one routed task, a model step-down followed by a model step-up within 6 calls | 0.30 |
| SCN-05 cache writes on warm calls | In our Bedrock runs, at least 5% of calls that stayed on the same model less than 60 s after its last call bill a cache write larger than half the prompt | 0.25 |

## Reasons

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

**SCN-05 (0.25).** Needs Bedrock runs (about 0.65, counting the check script and config A).
Given the runs, about 0.4: AWS documents extra cache writes from cross-region serving at times of
high demand, but not how often; our runs are short bursts, and the 5% threshold is low. A
different failure is also possible and would **not** count here: Pi placing its cache points so
that little is cached at all (low cache reads, no large writes).

## What would change these numbers

- The Bedrock key arriving early raises SCN-04 and SCN-05 (more routed calls); arriving after
  Wednesday drops both to about 0.
- If the user buys $10 of OpenRouter credit, the daily limit rises to 1,000, but SCN-02 has
  already happened.
- These numbers are not revised after runs start; any change would be a new, dated section.
