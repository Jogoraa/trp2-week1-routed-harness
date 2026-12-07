# Anthropic cache check

`tests/live/check_cache.sh`: a three-call Pi run (plugin as observer, routing off). It prints
the provider's token counts per call; a cache read on calls 2–3 means caching works through Pi.

## Attempt 1: 2026-12-07 18:06 UTC, `anthropic/claude-haiku-5-5`, refused at call 1

`anthropic-claude-haiku-5-5/`: the first call was refused with

```
400 {"type":"error","error":{"type":"invalid_request_error","message":"This API key is not scoped to a workspace, so this request must include the anthropic-workspace-id header with the ID of the workspace to use. Add the header, or use an API key that is scoped to a workspace."},"request_id":"req_011ChnoxNaQCKZQsv3Swd9tK"}
```

- Pi did not retry it (a 400) and the run ended after one call. No tokens were billed (the
  receipt shows $0.0000).
- Cause: the key in `.env` is a Developer API key scoped to the organisation. Anthropic's API
  overview says that with such a key, the caller passes `anthropic-workspace-id` itself.
- Pi 1.8.0 reads `ANTHROPIC_WORKSPACE_ID` only for workload-identity federation and OAuth
  logins (`anthropic-messages-*.js`, `chunk-7CBJINYJ.js`), not for API keys.
- Fix: a key scoped to a workspace, or a `headers` override for the `anthropic` provider.
- This is not a spend or billing refusal, so it does not match SCN-05's test. It is listed in
  `FAILURES.md` as N-05.
