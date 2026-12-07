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

Attempt 1's folder was renamed `attempt1-anthropic-claude-haiku-5-5/`.

## Attempt 2: 2026-12-07 18:18 UTC, new key scoped to a workspace

Both models answered, and caching works through Pi on Anthropic's API. Token counts are as the
provider reported them, from each folder's `trace/decisions.jsonl`:

| Model | Call | Uncached input | Cache read | Cache write | Output | Cost (USD) |
|---|---|---|---|---|---|---|
| `claude-haiku-5-5` | 1 | 4 | 0 | 2,351 | 71 | 0.00033 |
| `claude-haiku-5-5` | 2 | 2 | 2,351 | 80 | 71 | 0.00007 |
| `claude-haiku-5-5` | 3 | 2 | 2,431 | 78 | 5 | 0.00004 |
| `claude-sonnet-5-5` | 1 | 4 | 0 | 2,350 | 139 | 0.00727 |
| `claude-sonnet-5-5` | 2 | 2 | 2,350 | 199 | 5 | 0.00079 |

Sonnet ran both shell commands in one turn, so it made two calls instead of three.

- **Caching works.** Call 1 writes the prefix (Pi's system prompt and tool definitions, about
  2,350 tokens). Each later call reads it back and writes only the new messages. This confirms
  Pi's cache points on Anthropic's API (SOURCES: "Pi Anthropic provider").
- **Prices match the catalog.** Sonnet call 1: 4 × $2/M + 2,350 × $2.50/M (cache write) +
  139 × $10/M = $0.00727. Haiku call 1: 4 × $0.10/M + 2,351 × $0.125/M + 71 × $0.50/M =
  $0.00033. The plugin's receipts use these numbers. They are still to be compared with the
  Claude Console's Usage page, which lags about 30 minutes.
- **The estimate check found a gap (FAILURES.md F-07).** On call 1 the switch-cost estimate
  expected 28 new (uncached or written) input tokens, and the provider billed 2,355 (2,351
  written to the cache, 4 uncached). It counts the messages but not Pi's system prompt and tool
  definitions. From call 2 on, the estimate tracks the cache closely
  (estimated 2,355 cached, 2,351 read). The first call is cold on every tier, so the gap does
  not change which tier is chosen. It does understate the first-call cost in the estimate fields.
- Total spent on attempt 2: $0.0085.

## Attempts 3 and 4: 2026-12-07 18:23–18:28 UTC, checking the F-07 fix (Haiku 5.5)

Attempt 2's folders were renamed `attempt2-…`.

- **Attempt 3** (`attempt3-anthropic-claude-haiku-5-5/`) ran after `features.ts` began counting
  system messages. The first-call estimate was still 28 new tokens. Pi's `context` event, which
  the plugin reads when routing is off, holds the conversation **without** system messages (Pi
  `docs/extensions.md`, "context"). Only `route()` (routing on) sees them.
- **Attempt 4** (`attempt4-anthropic-claude-haiku-5-5/`): on the first observed call, the plugin
  now adds `ctx.getSystemPrompt()` and the active tools' declarations (characters ÷ 4).

| Call | Estimated new input | Billed: uncached + cache write | Cache read |
|---|---|---|---|
| 1 | 1,272 | 4 + 1,039 | **1,310** |
| 2 | 141 | 2 + 199 | 2,349 |

Two further facts from attempt 4:
- **A first call is not always cold on Anthropic.** Call 1 read 1,310 tokens from a cache left by
  attempt 3 about five minutes earlier. The tool definitions come first in the request and were
  identical. The rest of Pi's prompt differs per run, because it names the working directory.
  Tasks run one after another in Harbor can therefore share the tool-definition cache. The
  estimate treats every first call as cold.
- **Characters ÷ 4 undercounts the prompt.** Estimated 1,272 against 2,353 billed in total. Tool
  schemas are denser than 4 characters per token, and the provider adds its own tool-use prompt.
  The gap is about 1,100 tokens, under $0.003 on Sonnet, and it is the same on every tier.

F-07 is therefore partly fixed. The first-call estimate went from 28 to 1,272 against about
2,350; what remains is listed in `FAILURES.md`. Attempts 3 and 4 cost $0.0004 together.

## NVIDIA's API (cheap tier from policy 1.4.0): 2026-12-07 19:10–19:25 UTC

The model is `nvidia/nemotron-3-ultra-550b-a55b` on `integrate.api.nvidia.com`, with a free
NVIDIA Developer Program key. The key was replaced once by the user; both keys worked.

**Direct requests** (Node `fetch` in the sandbox, "Reply with the single word OK.",
`max_tokens` 300):

| When (UTC) | Key | Status | Latency | Usage |
|---|---|---|---|---|
| 19:11 | first | 200 | 39.0 s | 23 prompt, 14 completion (11 reasoning) |
| ~19:24 | second | 200 | **141.0 s** | answered "OK" |
| ~19:24 | second | 200 | 16.7 s | answered "OK" |

- Response headers: `nvcf-reqid`, `nvcf-status: fulfilled`, `x-request-id`, content headers.
  **No rate-limit headers**, so the limits are still unknown (SOURCES: not stated on the pages
  read).
- Latency is high and uneven, worst on the first request after a pause. Harbor gives each
  SWE-rebench task 3,000 s for the agent (`task.toml`), so slow calls can run a pinned-NVIDIA
  trial (config B) out of time.

**Pi run** (`nvidia-nvidia_nemotron-3-ultra-550b-a55b/`, `tests/live/check_cache.sh`,
19:13 UTC, first key):

| Call | Uncached input | Cache read | Output | Duration | Stop |
|---|---|---|---|---|---|
| 1 | 1,563 | 0 | 71 | 78.1 s | toolUse |
| 2 | 1,658 | 0 | 23 | 15.3 s | stop |

- Pi works with the `nvidia` provider. The model ran both commands in one turn, so there were
  two calls.
- No cache reads were reported in these two calls. It costs $0 either way.
  **Corrected 2026-12-07 20:40 UTC:** longer Harbor sessions do report cache reads on NVIDIA's
  endpoint, in steps of whole blocks (8,768, then 13,152, then 17,536 tokens; calls 6, 9 and 15
  of `runs/tuning-E-a2aproject__a2a-python-682_interface`), and never a cache write. Prefix
  caching starts once a prompt is long enough; a 1,600-token prompt was too short.
- Pi's prompt here was about 1,560 tokens against about 2,350 on Anthropic. Tokenizers and tool
  formats differ.
