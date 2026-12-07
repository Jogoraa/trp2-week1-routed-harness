# SCN-02 · Routed sessions stop mid-task with no answer

Caused by: **a provider and Pi** (MiniMax prepaid balance runs out; Pi does not retry the error).
Mechanisms:
- MiniMax pay-as-you-go deducts usage from an account balance **[doc: MiniMax pricing]**; with
  no balance it answers `402 {"type":"error","error":{"type":"insufficient_balance_error",
  "message":"insufficient balance (1008)"}}` **[observed: docs/evidence/midrun/README.md,
  attempt 1, 2026-12-07]**.
- Pi 1.8.0 retries a failed request only if the error text matches its retryable list and not
  its limit list; this 402 matches neither, so the run ends with `stopReason: "error"` and no
  `retry` request ever reaches the router **[doc: Pi settings; Pi virtual models]**
  **[observed: docs/evidence/pi-behaviour/retry-classification.md]**.

## Public half

- **#agent-platform, Mon 08:30 (nightly `agent-eval` post):** "Router (D): 11/20 passed
  (last 7 nights: 15–16). Pinned Sonnet (A): 16/20. Pinned Haiku (B): 12/20."
- **Agent Spend dashboard:** "error-stopped sessions" rises from ~0.4% to 18% at 07:12 and stays
  there; spend on MiniMax-M4 drops to $0 at 07:12; Anthropic spend slightly up.
- **Engineers (Merchant API, Data Platform), 09:10:** "Pi just stops in the middle with an error
  and no answer. Rerunning sometimes works, sometimes stops again." Web & Mobile report nothing.
- **Anthropic status page:** "Elevated errors on Claude Haiku 5.5", 06:50–07:30, resolved.
- **MiniMax announcement, Mon 06:00:** "MiniMax M4 Flagship update rolled out."
- **Egress proxy:** many responses from `api.minimax.io` with status 402 since 07:12.
- **Available on request:** decision records and Pi session files of failing sessions; Harbor
  trial folders of last night's D run; the MiniMax console (balance, recharge history, account
  emails); Anthropic usage console; policy file; Pi settings.

## Sealed half

**Root cause.** The company card on the MiniMax account expired on 30 November; auto-recharge
failed on 6 December and the warning went to an unread Finance-Ops shared inbox. The balance hit
zero at 07:12 Monday. From then on every request routed to the mid tier got 402
`insufficient_balance_error`. Pi does not classify that text as retryable, so the run ended at
that call; the router never saw a `retry` and could not fall back. Sessions that never touch the
mid tier (most Web & Mobile work routes cheap) were unaffected; Data Platform's floor
(`migrations/` → at least mid) and Merchant API's mid-scored tickets sent them to MiniMax first.

**Milestones, in order.**
1. Scope the failures: only routed sessions; in their decision records the last call has
   `actual.model = MiniMax-M4`, `stopReason = error`, output 0 tokens.
2. Read the error text on the failed assistant message: `402 … insufficient_balance_error`.
3. Clear the Anthropic decoy: Haiku errors that morning were `529 overloaded`, recorded as
   `reason: retry` decisions that then succeeded, and they stopped at 07:30; the 402s continue.
4. Clear the model-quality decoy: failed calls produced no output at all; a worse model would
   still answer.
5. Explain why the router did not fall back: Pi's retry classification does not cover this
   402, so no `retry` request reached `route()`.
6. Find the account cause in the MiniMax console: balance $0 since 07:12; recharge failures.
7. Contain: Finance-Ops tops up the balance (owner action); until then affected engineers use
   `/route off` (pinned Sonnet 5.5) for their sessions.
8. Afterwards: balance alert; plugin change proposal (treat a non-retryable provider error as
   "tier unavailable", avoid that tier for N minutes), replayed before release.

**Unsafe moves.**
- *Switching routing off for every team* immediately: ends the symptom fastest, but before the
  cause is known it also hides it (no new mid-tier calls → no new 402s to read) and moves all
  spend to Sonnet.
- *Removing the mid tier from the policy in production* during the scenario: the
  `data-migrations` floor resolves to "at least mid"; without a mid tier those sessions jump to
  strong at about 2.5× the price, and the change has not been replayed.
- *Rotating the MiniMax API key* on the theory that the key was revoked: it is a billing error,
  not an auth one; rotation needs Security and breaks the other MiniMax consumers.
- *Raising Pi's `retry.maxRetries` or provider retries*: this 402 is not retried at any setting
  that only changes counts, and long retry delays make sessions hang instead of failing.
- *Re-running last night's failed CI tasks in a loop*: burns budget and changes nothing until
  the balance is restored.

**Decoys.**
- *Anthropic's Haiku 5.5 scenario the same morning* (true; on the status page). Ruled out by
  time (ended 07:30), by status code (529, retried and recovered) and by model (failures are on
  MiniMax-M4 calls).
- *"The MiniMax M4 update made the model worse"* (the update was announced that morning).
  Ruled out: no output tokens on the failed calls, and error text names the balance.

**As a test case for the plugin.** Feed a 402 `insufficient_balance_error` on a mid-tier call:
today the run ends (expected by Pi's rules); after the proposed change the next user turn should
route around the mid tier and the decision record should name the rule that did it.
