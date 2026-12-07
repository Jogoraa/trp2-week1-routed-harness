# OpenRouter's daily free-model limit, observed live (2026-12-07)

Three router smoke runs (`tests/smoke/run_smoke.sh`, policy `1.1.0-smoke-free`, engine `rules`,
routing on) on the OpenRouter free tier of an account that has bought less than $10 of credit
(limit 50 free-model requests per UTC day). Mechanics checks only; costs are $0 by construction.

| Folder | Model calls (records) | `free_model_daily_requests` after | What happened |
|---|---|---|---|
| `run1-billing-rules-on/` | 4 | not read (43 before) | All calls answered; tests pass. |
| `run2-plain-rules-on/` | 7 | 47 / 50 | All calls answered on `nemotron-3.5-lightning:free`; tests pass. The counter rose by 4 over runs 1 and 2 (11 calls), so not every free call was counted. |
| `billing-rules-on/` | 4 calls + 4 retries | 54 / 50 | Call 2 and call 4 were refused with the daily limit; tests already passed after call 3. |

**The refusal, verbatim** (from `billing-rules-on/trace/decisions.jsonl`, `actual.errorMessage`,
truncated at 500 characters by the plugin):

```
429: {"message":"Rate limit exceeded: free-models-per-day. Add 10 credits to unlock 1000 free model requests per day: https://openrouter.ai/settings/credits?utm_source=api&utm_campaign=free_daily_limit","code":429,"metadata":{"headers":{"X-RateLimit-Limit":"50","X-RateLimit-Remaining":"0","X-RateLimit-Reset":"1796688000000"},"limit_source":"openrouter_free_tier_daily","remedy_hint":"Wait for the daily reset (see X-RateLimit-Reset), or purchase credits to raise your free-model daily limit.", ...
```

What this shows:

- OpenRouter's limits page documents only `"Rate limit exceeded"` for 429s; the real body names
  the limit (`free-models-per-day`, `limit_source: openrouter_free_tier_daily`) and the reset
  (`X-RateLimit-Reset` 1796688000000 ms = 2026-12-08 00:00 UTC, the next UTC midnight).
- Pi 1.8.0 retried the 429 (it matches Pi's retryable list): the retry reached the router as
  `reason: retry` with the error text, and policy section 9 fired (`provider_error:at_top`,
  because the payments floor already had the session on the top tier; in this smoke policy all
  three tiers are free OpenRouter models anyway). Call 4 failed on all three retries and Pi
  stopped (`stopReason: error`).
- The limit is not enforced exactly at the counter: the counter reached 54 with a limit of 50,
  and call 2's retry and call 3 were answered after the first refusal.
- The phrases in `provider_errors.avoid_tier_for_rest_of_task_when` (`per-day`, `daily`, ...)
  match this text, so in the real pool (cheap = free model, mid = Haiku 5.5) the router moves a
  refused cheap call to mid and avoids the cheap tier for the rest of the task. The unit test
  "daily free quota moves up..." now uses this observed text.
