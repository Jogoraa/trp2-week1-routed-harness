# How Pi 1.8.0 classifies provider errors (retry or not)

Checked 2026-12-07 against the published package `@earendil-works/pi-coding-agent@1.8.0`
(`dist/bundle/chunks/chunk-KBNQNV33.js`, functions `isRetryableAssistantError`,
`buildProviderErrorPattern`). Settings: `docs/settings.md` "Network and retries"
(`retry.enabled` true, `retry.maxRetries` 3, provider-level retries 0 by default).

`isRetryableAssistantError(message)`: an assistant message with `stopReason: "error"` is retried
by the agent loop only if its `errorMessage` matches `RETRYABLE_PROVIDER_ERROR_PATTERN` and does
not match `NON_RETRYABLE_PROVIDER_LIMIT_ERROR_PATTERN` (both case-insensitive alternations of
fixed phrases). A retried request reaches a virtual model's `route()` with `reason: "retry"` and
`failed` set (`docs/virtual-models.md`); a request that is not retried ends the run.

Error messages we actually received this week, run through Pi's own patterns:

| Error seen (where) | Pi's verdict | Consequence |
|---|---|---|
| `402 {"type":"error","error":{"type":"insufficient_balance_error","message":"insufficient balance (1008)"}}` (MiniMax, mid-run probe, 2026-12-07) | **neither** list matches → not retried | The run ends with `stopReason: error`. A router never gets a `retry` call, so it cannot fall back to another tier. In Harbor the trial ends with no patch and scores 0, which looks like a model failure, not a billing one. |
| `429: {"message":"Provider returned error","code":429}` (OpenRouter free model, 2026-12-07) | retryable (`429`, `provider returned error`) | Up to 3 agent-level retries with backoff; each reaches `route()` as `retry`. |
| `Connection error.: ... (ECONNRESET)` (OpenRouter, smoke run `plain-llm-on`) | retryable (`ECONNRESET`, `connection error`) | Retried; our router logged a second decision for the same call index (`reason: retry`). |

Later the same day (17:55 UTC):

| Error (where) | Pi's verdict | Consequence |
|---|---|---|
| `429: {"message":"Rate limit exceeded: free-models-per-day. …","code":429}` (OpenRouter daily free quota; received live 14:21 UTC, `docs/evidence/free-quota-live/`) | retryable (`429`, `rate limit`) | Retried; our router's section 9 fires on the retry. |

Anthropic refusals for spend and billing, **not received by us yet**. The texts come from
Anthropic's rate-limits and errors pages (opened 2026-12-07), in the SDK's `<status> <body>` form.
Where a page gives only the status, type and opening words, the rest of the message is ours, as
marked in the script.

| Error | Pi's verdict | Consequence |
|---|---|---|
| Tier spend cap: `429 … rate_limit_error … "You have reached your API usage limits: your organization has crossed its monthly API usage threshold …" … enforced_spend_limit_reached` (body verbatim from the docs) | retryable (`429`, `rate limit`) | Pi retries 3 times, but Anthropic documents that retrying fails until 00:00 UTC on the 1st of the next month. Our router moves the retry up one tier, to the same organisation (SCN-05). |
| Self-set spend limit: `400 … invalid_request_error … "You have reached your specified API usage limits …"` | **neither** → not retried | The run ends at the first refused call, before any router can act. |
| Per-minute rate limit: `429 … rate_limit_error …` (message ours) | retryable | Retried with backoff; Anthropic sends `retry-after` here. |
| Billing problem: `402 … billing_error …` (message from the page's description) | **non-retryable limit** | The run ends; no retry reaches the router. |

For our own runs, a spend limit set in the Claude Console or a billing problem ends Harbor trials
with no patch, which scores 0. Any such trial is listed in `FAILURES.md`, marked invalid and rerun
(see SCN-05 and `PREDICTIONS.md`).

Reproduce: `node tests/pi-behaviour/retry_classification.mjs <pi package>/dist/bundle/chunks/chunk-KBNQNV33.js`
