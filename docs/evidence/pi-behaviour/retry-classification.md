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

Reproduce: `node tests/pi-behaviour/retry_classification.mjs <pi package>/dist/bundle/chunks/chunk-KBNQNV33.js`
