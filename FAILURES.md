# Failures seen in our own runs

Every failure of the plugin seen so far, plus failures of the provider or the harness that
stopped or changed a run. Each is matched to a scenario in `PREDICTIONS.md` where one fits.
Times are UTC. Last updated 2026-12-07 18:05 UTC, before any paid run.

## Plugin and routing

| Id | When | Run / evidence | What happened | Cause | Scenario | Status |
|---|---|---|---|---|---|---|
| F-01 | 2026-12-07 14:21 | Smoke `billing-rules-on`, policy `1.1.0-smoke-free` (`docs/evidence/free-quota-live/`) | OpenRouter refused calls 2 and 4 with `429 … free-models-per-day`. Pi retried; the router's provider-refusal rule fired (`provider_error:at_top`) but had no tier to move to, because the payments floor had the session on the top tier and in the smoke policy every tier is a free model on the same account. Call 4 failed all 3 retries and Pi stopped (the fix was already in, tests pass). | The account's 50 free requests a day were used up (counter 54/50 afterwards). | SCN-02 | Expected behaviour of Pi and the rule. In the real policy the next tier is Haiku 5.5 on Anthropic's API, outside this quota. |
| F-02 | 2026-12-07 | Smoke runs (`docs/evidence/smoke/README.md`) | The receipt and `/route` described the first call of a task as "stayed on". | Wording bug in `receipt.ts`. | - | Fixed ("started on"). |
| F-03 | 2026-12-07 | Smoke `plain-llm-on` | A retry's second record for the same call index was not marked as a retry in `/route`. | Missing label in `receipt.ts`. | - | Fixed ("retry after a failed call"). |
| F-04 | 2026-12-07 | First smoke attempts (`docs/evidence/smoke/README.md`) | Pi refused to select the router model: "No API key found for anthropic". | Pi checks the credentials of the provider a virtual model is listed under; no Anthropic key was set. | - | Fixed: the provider is configurable (`COPPERLINE_VIRTUAL_PROVIDER`; default `anthropic` since policy 1.3.0, `amazon-bedrock` before). |
| F-05 | 2026-12-07 | Offline scoring of the tuning tasks (`eval/tuning-first-call.md`) | The rules engine counted the hard keyword "race" inside "Traceback", so tasks with a stack trace scored the trace twice. | Substring match in `features.ts`. | - | Fixed: keywords match at word starts; unit test added. First-call tiers on the tuning set unchanged (7 strong, 7 mid, 6 cheap). |
| F-06 | 2026-12-07 | Code review (no run affected) | The fallback price entry for `anthropic/claude-haiku-5-5` said an effort change resets the cache; Pi's catalog marks that model as taking per-message effort. | Wrong flag copied into `prices.ts`. | - | Fixed. The entry was never used: Pi's catalog has the model and its flag, and the price lookup reads the catalog first. |

## Provider and harness (not the plugin)

| Id | When | Evidence | What happened | Scenario |
|---|---|---|---|---|
| N-01 | 2026-12-07 | `docs/evidence/harbor/S1-attempt1-install-failed/`, `pi-install-repro.txt` | Harbor's Pi install step failed once inside the task container (`NonZeroAgentExitCodeError`, npm); the same command by hand succeeded. The adapter now retries the install up to 3 times. | - |
| N-02 | 2026-12-07 | `docs/evidence/midrun/README.md` (attempt 2) | A free model on OpenRouter answered `429 … temporarily rate-limited upstream`. | Upstream limit, the decoy in SCN-02 |
| N-03 | 2026-12-07 | `docs/evidence/midrun/README.md` (attempt 1) | MiniMax answered `402 insufficient_balance_error`; Pi does not retry it, so the run ended. MiniMax has since left the pool. | - |
| N-04 | 2026-12-07 | Smoke `plain-llm-on` | The llm-judge call hit a network reset; the engine returned confidence 0 and the policy started the task on the strong tier, as designed. The main call then timed out and Pi retried it. | - |
| N-05 | 2026-12-07 18:06 | `docs/evidence/cache-check/README.md` (attempt 1) | First call to Anthropic refused: `400 invalid_request_error … This API key is not scoped to a workspace, so this request must include the anthropic-workspace-id header …`. Pi does not retry a 400; the run ended after one call, $0 billed. The key is scoped to the organisation, and Pi sends the workspace header only for federation and OAuth logins. | - (not a spend or billing refusal, so not SCN-05) |
