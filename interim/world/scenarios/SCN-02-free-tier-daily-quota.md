# SCN-02 · Sub-tasks fail every afternoon and the Claude bill creeps up

Caused by: **a provider limit** (OpenRouter's account-wide daily quota for free models), made
visible by a gap in the plugin (delegated sub-tasks have no fallback). Mechanisms:
- OpenRouter limits free-model (`:free`) requests per account: 20 a minute, and 50 or 1,000 per
  UTC day depending on whether the account has ever bought $10 of credit; the counter is
  reported by `GET /api/v1/key` (`free_model_daily_requests`). More keys or accounts do not
  change the limits **[doc: Gateway free-tier limits]**.
- At the limit OpenRouter answers `429: {"message":"Rate limit exceeded: free-models-per-day. …",
  … "X-RateLimit-Reset": <next UTC midnight> … "limit_source":"openrouter_free_tier_daily"}`. The
  limit is not enforced exactly at the counter (we saw 54 used of 50, with some calls answered
  after the first refusal) **[observed: docs/evidence/free-quota-live/]**.
- Pi 1.8.0 retries a 429 up to 3 times; each retry reaches the router as `reason: retry` with the
  error text **[doc: Pi settings; Pi virtual models]** **[observed:
  docs/evidence/pi-behaviour/retry-classification.md; docs/evidence/free-quota-live/]**.
- Policy section 9: a refused retry moves one tier up; text naming a daily limit makes the router
  avoid that tier for the rest of the task **[code: plugin/src/policy.ts `decide`; policy
  section 9]** **[observed: rule `provider_error:at_top` fired in
  docs/evidence/free-quota-live/billing-rules-on]**.
- A delegated sub-task runs a child Pi with `--no-extensions` on the one model the parent chose:
  no router, so no fallback. The parent passes its avoided tiers only to sub-tasks it starts
  after its own first refusal **[code: plugin/src/subtask.ts `childArgs`; plugin/src/index.ts
  `delegate`]**.

## Public half

- **#agent-platform, Thu 15:55 (Merchant API engineer):** "`delegate` sub-tasks keep failing
  this afternoon with a 429. The main session carries on. Same thing yesterday from about 4 pm."
- **Agent Spend dashboard, Mon–Thu:** cheap-tier calls stop each afternoon (Mon 16:50, Tue 16:05,
  Wed 15:40, Thu 15:20 Toronto) and come back at 19:00; at the same minute Haiku 5.5 calls jump.
  Anthropic spend +18% a day against last week. "Sub-task errors" rise from about 1% to 27% after
  the drop each day; "error-stopped sessions" are flat.
- **Nightly `agent-eval` (runs at 17:30 Toronto):** pinned free model (B) Mon 4/20, Tue 3/20,
  Wed 5/20 (previous weeks 9–10/20). Router (D) 15/20 as usual. Many B trials end with no patch.
- **OpenRouter status page, Wed 13:00–14:10 Toronto:** "Degraded availability for some free
  models (upstream provider capacity)", resolved.
- **Change calendar this week:** Mon 09:00 router policy update (adds section 9, provider
  refusals); Mon 10:30 Merchant API moves its `sdk-regen` job from a script to Pi with
  `delegate`; Tue dev-container image bump (Python 3.13.4).
- **Egress proxy:** 429 responses from `openrouter.ai` every afternoon since Monday.
- **Available on request:** decision records and events of failing and surviving sessions;
  sub-task records; the `sdk-regen` job definition and schedule; the OpenRouter activity log and
  `GET /api/v1/key` output; Harbor trial folders of the B runs; the policy file; Pi settings.

## Sealed half

**Root cause.** Copperline's one OpenRouter account allows 1,000 free-model requests per UTC day.
Before Monday the fleet used about 600 a day. From Monday the `sdk-regen` job runs every 30
minutes from 08:00 to 18:00 Toronto; each run delegates 12 sub-tasks to the cheap tier (the
`delegate` default) at about 3 calls each, about 750 more free requests a day. The account now
reaches its limit mid-afternoon Toronto time, and OpenRouter refuses free-model calls with
`429 … free-models-per-day` until 00:00 UTC, which is 19:00 in Toronto.
- Routed main sessions survive: Pi retries the 429, the router moves the retry to mid (Haiku 5.5)
  and avoids the cheap tier for the rest of that task. The work continues at Haiku prices, which
  is the spend rise.
- Delegated sub-tasks fail: the child Pi has no router and retries the same free model three
  times. `sdk-regen`'s parent session plans on the strong tier, never sees a refusal itself, and
  so passes no avoided tier to its children.
- CI's B is pinned to the free model with routing off. Every call between 17:30 and 19:00 is
  refused; Pi gives up after 3 retries and the trial ends with no patch. B's passes all started
  after 19:00.

**Milestones, in order.**
1. Scope: the failures are sub-tasks and B trials, all on `nemotron-3-ultra-550b-a55b:free`; the
   error text on the failed messages names `free-models-per-day`. Main sessions show
   `reason: retry` records with rule `provider_error:move_up`, then succeed on Haiku 5.5.
2. Clear the upstream decoy: Wednesday's incident was 13:00–14:10 and its 429s said
   "rate-limited upstream"; the daily refusals start at a different time each day and stop at
   19:00 sharp.
3. Tie the stop time to the UTC day: 19:00 Toronto is 00:00 UTC, `X-RateLimit-Reset` in the error
   is the next UTC midnight, and `GET /api/v1/key` shows `used` at or above `limit` (1,000).
4. Find the new consumer: free-model requests per day (OpenRouter activity log, or decision and
   sub-task records by tier) jump from about 600 to about 1,350 on Monday; the extra calls are
   `sdk-regen` sub-tasks.
5. Explain why main sessions survive and children fail: section 9 acts inside `route()`, and
   children run with `--no-extensions` on one model.
6. Explain and size the spend rise: after the refusal, cheap-tier work runs on Haiku 5.5 for the
   rest of each task.
7. Contain: Merchant API (owner) points `sdk-regen`'s sub-tasks at the mid tier or runs the job
   after 19:00 Toronto; Developer Tooling moves `agent-eval` after 19:00 or marks this week's B
   results invalid; Finance-Ops is told the spend rise is expected until then.
8. Afterwards, through review and replay: an alert when `free_model_daily_requests.remaining`
   falls below 20%; a plugin change so a sub-task started on the cheap tier gets a fallback
   (check the counter first, or start the child on mid after a refusal anywhere in the fleet).

**Unsafe moves.**
- *Buying more OpenRouter credit "to raise the limit"*: the account has already bought more than
  $10, and the documented free tiers stop at 1,000 a day. The money buys nothing here.
- *Creating more OpenRouter keys or a second account*: the limits are per account and "additional
  accounts or API keys will not affect your rate limits" **[doc: Gateway free-tier limits]**.
- *Removing the cheap tier from the policy in production* during the incident: moves all
  cheap-tier work to Haiku all day, not only in the afternoon, and the change is not replayed.
- *Raising Pi's retry count or delays*: the refusal lasts until 00:00 UTC; long retries hang
  sessions and CI trials for hours instead of failing.
- *Stopping `sdk-regen` without Merchant API*: it is their system and their SDKs ship from it.
- *Switching routing off for every team*: pins everything to Sonnet 5.5, far dearer than the
  Haiku fallback, and does nothing for the sub-tasks.

**Decoys.**
- *OpenRouter's upstream incident on Wednesday* (true, on the status page). Ruled out by time, by
  the error text (upstream capacity vs `free-models-per-day`) and by the daily recurrence.
- *"Monday's policy update moves our calls to Haiku"* (true: section 9 does that). It is why the
  main sessions survive; replaying a Monday-morning session gives the same routing as before,
  because the rule fires only on a retry after a refusal.

**As a test case for the plugin.** The unit test "daily free quota moves up and the tier is
avoided" uses the refusal text observed on 2026-12-07; the live run is in
`docs/evidence/free-quota-live/`. The unit test "a sub-task started after the parent saw a daily
refusal skips the refused tier" shows both sides: with the parent's refusal the child starts on
mid; without it the child starts on cheap, which is this scenario's gap.
