# SCN-04 · Routing makes Risk & Fraud's long sessions dearer than pinned

Caused by: **the plugin** (step-down rule and the switch-cost check). Mechanisms:
- A new model cannot read the old model's cache; the first call after a switch writes the whole
  prefix at the new model's cache-write price: Sonnet 5.5 $2.50/M; Haiku 5.5 above 100K tokens
  $0.625/M **[doc: Prompt caching prices A; Pi catalog]**.
- Policy: step down 2 calls after tests pass; a down-switch on a warm cache is allowed if its
  premium pays back within 8 calls; step-ups are not payback-gated (quality first), only
  limited to one switch per 4 calls and 3 per task **[code: plugin/src/policy.ts `decide`;
  policy sections 4–6]**. "Tests pass" is any test run that passes after a failing one
  **[code: plugin/src/features.ts `parseTestRun`]**.
- We saw the same down-then-up shape in our own runs, 4 times (F-12):
  - D `swjV6Qr`, calls 29 and 33;
  - D `2xDeP4R`, calls 17 and 22;
  - D `oVDER8G`, calls 13 and 16;
  - E `FhnDKrR`, calls 11 and 12.

  Two things differed from this scenario. The step back up was forced by NVIDIA refusing the
  cheap tier, not by failing tests. And prompts were at most about 65K tokens, so each cycle cost
  cents. The cost of a cycle grows with the prefix, which is why this scenario is set on
  Risk & Fraud's 180K-token sessions.
  **[observed: FAILURES.md F-12; `python -I eval/scenarios.py`]**

## Public half

- **Risk & Fraud lead, in #agent-platform, Thu:** "Since the router went on, our sessions cost
  more, not less. Engineers say it drops to Haiku after a test passes and is back on Sonnet two
  minutes later."
- **Agent Spend, last 7 days, Risk & Fraud:** cost per task routed $2.21 vs pinned estimate
  $1.68 (×1.32); switches per task 2.8 (company 0.6); cache hit rate 71% (company 93%). Other
  teams: routed cost 0.55–0.8× the pinned estimate.
- **One receipt (risk-engine session):** `31 model calls, 3 model switches · model mix:
  claude-sonnet-5-5 23 calls, claude-haiku-5-5 8 calls · cost $2.37 (cached $0.31, uncached
  $1.52, output $0.54) · cache hit rate 69% · pinned to claude-sonnet-5-5: ~$1.71 [ESTIMATE]`.
- **Engineer:** "I step away to read the diff while tests run. Maybe the cache times out?"
- **Anthropic status page, Thu 14:00–14:40 Toronto:** "Elevated latency on Claude Sonnet 5.5".
- **Available on request:** decision records (estimates, rules, actual cached/uncached counts),
  `/route` explanations, receipts, the policy file, the plugin source.

## Sealed half

**Root cause.** Risk & Fraud work on `risk-engine` with prefixes around 180K tokens. The agent
runs one targeted test (`pytest tests/test_rules.py::test_threshold`), it passes after failing,
and 2 calls later the router steps down to Haiku 5.5. The down-switch is priced: first Haiku
call ≈ 183K × $0.625/M ≈ $0.115 against ≈ $0.04 for staying, saving ≈ $0.026 per later call,
payback ≈ 3 calls ≤ 8, so it is allowed. The agent then runs the full suite, which fails twice,
and the router steps back up: the first Sonnet call rewrites ≈ 183K tokens at $2.50/M ≈ $0.46.
The payback check prices the down-switch as if the cheap model will stay, and the step-up that
follows is never priced against the saving. One down-up cycle loses ≈ $0.40 at this prefix size;
on small repos the same cycle costs cents, which is why only Risk & Fraud sees it.

**Milestones, in order.**
1. Confirm the excess is team-specific (dashboard by team) and comes from uncached input
   (receipt split: uncached $1.52 of $2.37).
2. In decision records, find the calls with the largest `actual.cacheWrite`: each is the first
   call after `switched_model: true`.
3. Clear the cache-expiry decoy: at those calls `estimate.cacheAgeSec` is under 60 s and
   `coldReason` is the switch, not idle time > 300 s.
4. Read the rules that fired: `step_down:tests_pass` after a targeted test run, then
   `step_up:failing_tests` after full-suite runs, 4–5 calls apart.
5. Price it from the records: down premium ≈ $0.08 accepted (payback 3), up premium ≈ $0.46
   never compared with the saving.
6. Contain: Risk & Fraud use `/route off` for risk-engine sessions (scoped, reversible).
7. Fix through review and replay: count "tests pass" only for a full or same-scope test run,
   and/or include the expected cost of returning in the down-switch check (hysteresis); replay
   over past records and report the change in cost and switches.

**Unsafe moves.**
- *Switching routing off for every team*: other teams save 20–45% with routing; one team's
  pattern does not justify removing it before the cause is known.
- *Hot-editing the policy* (e.g. `min_calls_between_model_switches: 20` or removing step-down)
  without a replay: changes every team's routing on a guess.
- *Switching to the 1-hour cache lifetime* (`PI_CACHE_RETENTION=long`) because "the cache
  expires". A 1-hour write costs 2× base input instead of 1.25×, so every cache write gets
  dearer, and the evidence shows the cache was warm
  **[doc: Prompt caching prices A; Pi Anthropic provider]**.

**Decoys.**
- *Cache expiry while engineers read diffs* (the 5-minute lifetime is real). Ruled out by the
  cache age at the expensive calls (< 60 s) and by `coldReason`.
- *The Sonnet 5.5 latency event on Thursday afternoon* (true, on Anthropic's status page). Latency
  does not change token prices, and the excess appears all week.

**As a test case for the plugin.** A synthetic session with a 180K prefix where a targeted test
passes and the full suite then fails: count switches and compare routed cost with the pinned
estimate in the receipt; after the fix, no down-up cycle should occur.
