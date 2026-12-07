# Sources for the world and scenarios

Each mechanism used in `interim/world/` is listed with where it is documented or where we saw
it ourselves. Aliases match the tags in the world and scenario files. Full references at the end.
**[code: …]** tags point at this repository.

| Mechanism | Used in | Documented in | Observed in our runs |
|---|---|---|---|
| A virtual model's `route()` runs before every request; reasons `user`, `continuation`, `retry`, `direct`; `direct` requests (e.g. compaction summaries) carry no state | WORLD §2, SCN-03 | Pi virtual models | Smoke runs: one decision per call, `retry` records after errors (`docs/evidence/smoke/plain-llm-on`, `docs/evidence/free-quota-live/billing-rules-on`) |
| A model change made during a run takes effect at the next LLM call | WORLD §2 | Pi extensions; Pi virtual models | `docs/evidence/midrun/` (setModel mid-run → next request used the new model) |
| Pi retries only errors matching its retryable list: 429s and network errors are retried (up to 3 times); MiniMax's 402 `insufficient_balance_error` is not, so that run ends | WORLD §2–3, SCN-02 | Pi settings ("Network and retries"); Pi retry code | `docs/evidence/pi-behaviour/retry-classification.md`; the 402 in `docs/evidence/midrun/README.md` (attempt 1); 429s retried in `docs/evidence/free-quota-live/` |
| OpenRouter free models: 20 requests a minute; 50 or 1,000 a UTC day by credit ever bought; counter in `GET /api/v1/key`; more keys or accounts do not change limits | WORLD §3, SCN-02, SCN-03 | Gateway free-tier limits | Counter read 42/50 and later 54/50 on 2026-12-07 |
| The daily-limit refusal: `429 … free-models-per-day …`, `X-RateLimit-Reset` = next UTC midnight, `limit_source: openrouter_free_tier_daily`; not enforced exactly at the counter | SCN-02 | Gateway free-tier limits (documents only "Rate limit exceeded") | `docs/evidence/free-quota-live/README.md` (verbatim text) |
| Free models can be rate-limited upstream (`429 … rate-limited upstream`) | WORLD §3, SCN-02 | Gateway free-tier limits ("Handling 429 errors") | `docs/evidence/midrun/README.md` (attempt 2) |
| Policy section 9: a refused retry moves one tier up; a lasting refusal avoids that tier for the task | WORLD §2, SCN-02 | This repository: `policy/routing-policy.yaml` §9, `plugin/src/policy.ts` `decide` | Rule `provider_error:at_top` fired live (`docs/evidence/free-quota-live/billing-rules-on`); unit tests use the observed text |
| A delegated sub-task runs a child Pi with `--no-extensions` on one model; it gets the parent's avoided tiers only if the parent already saw a refusal | WORLD §2, SCN-02 | This repository: `plugin/src/subtask.ts` `childArgs`, `plugin/src/index.ts` `delegate` | Not yet observed in a run |
| Claude Sonnet/Haiku 5.5 on Bedrock: `global.` profiles priced as Anthropic's API ($2/$10 and $0.10/$0.50, Haiku $0.50/$2.50 above 100K), `eu.`/`us.` profiles +10% | WORLD §2–3, SCN-03–05 | Pi catalog | To be checked against AWS billing in the first paid run |
| Cache read/write prices and the 5-minute lifetime; write = 1.25× input; Sonnet 5.5 reads 0.05× input | WORLD §3, SCN-03, SCN-04, SCN-05 | Prompt caching prices A; Pi catalog | Plugin receipts price actual cached/written counts with these rates (smoke runs; to be checked against Bedrock usage in the first paid run) |
| Bedrock caching for Claude: 5-minute lifetime (1 hour optional) reset on each hit; cache points needed; reads and writes reported per response; an entry lives on the server that wrote it; cross-region serving writes new entries, more under high demand | WORLD §3, SCN-03, SCN-05 | Bedrock prompt caching | To be measured (`tests/bedrock/check_bedrock.sh`, then configs A/D/E) |
| Pi adds Bedrock cache points for Claude 5 models | WORLD §3 | Pi Bedrock provider (`supportsPromptCaching`) | To be confirmed by `cacheRead` > 0 in `tests/bedrock/check_bedrock.sh` |
| A cache belongs to one model; a switch writes the prefix again | WORLD §3, SCN-04 | Prompt caching prices A; Brief ("A switch is not free") | To be measured in configs D/E (decision records `actual.cacheWrite` after `switched_model`) |
| Changing effort invalidates cached messages unless the model takes per-message effort | WORLD §3 | Prompt caching prices A ("What invalidates the cache"); Pi catalog (`supportsMidConvoEffort` on Anthropic's own Sonnet 5.5 and Haiku 5.5 entries, absent on every Bedrock entry) | Inference; to be checked in our logs |
| The switch-cost estimate treats a cache as warm when the model's last call was less than its lifetime ago; `estimate_check` compares estimate and bill | SCN-05 | This repository: `plugin/src/switchcost.ts` `estimateSwitch`, `plugin/src/trace.ts` `checkEstimate` | Present in every decision record (smoke runs) |
| Pi drops another model's thinking blocks after a switch | WORLD §3 | Brief (Requirement 5); Prompt caching prices A ("Dropped thinking blocks") | Not yet observed |
| Compaction triggers at `contextWindow − reserveTokens` (default 16384) and keeps ~20K recent tokens | WORLD §3, SCN-03 | Pi compaction | Not yet observed (1M windows; no smoke run reached it) |
| Context windows: Sonnet 5.5 and Haiku 5.5 (Anthropic and Bedrock entries) 1M tokens in Pi's catalog | WORLD §6 | Pi catalog | - |
| Floors match path prefixes from a fixed list; rules engine keyword scoring; step-up/down and no-switch rules | SCN-01, SCN-04 | This repository: `policy/routing-policy.yaml`, `plugin/src/policy.ts`, `plugin/src/engines/rules.ts`, `plugin/src/features.ts` | Smoke run `billing-rules-on` (floor held strong against cheap advice) |
| Direct requests are logged without usage | SCN-03 | This repository: `plugin/src/index.ts` (`route()`, direct branch); KNOWN_GAPS.md | - |
| Harbor passes a Bedrock API key and AWS region to the agent container for `amazon-bedrock/…` models | WORLD §4 (agent CI) | Harbor source (`agent_auth_resolution.py`, `PROVIDERS["amazon-bedrock"]`) | To be observed in the first Bedrock Harbor run |
| Harbor's Pi install can fail transiently and is reported as `NonZeroAgentExitCodeError` | WORLD §4 (agent CI) | Harbor source `harbor/agents/installed/pi.py` | `docs/evidence/harbor/S1-attempt1-install-failed/`, `docs/evidence/harbor/pi-install-repro.txt` |

## Full references

- **Brief**: 10 Academy / tenx, *TRP2 Week 1: The Routed Harness*, Google Doc, opened 2026-12-07.
- **Pi extensions**: Pi, Extension API, https://docs.pi.dev/latest/extensions (also
  `docs/extensions.md` in `@earendil-works/pi-coding-agent@1.8.0`), opened 2026-12-07.
- **Pi virtual models**: `docs/virtual-models.md` in `@earendil-works/pi-coding-agent@1.8.0`.
- **Pi compaction**: `docs/compaction.md` in the same package.
- **Pi settings**: `docs/settings.md` in the same package, section "Network and retries".
- **Pi security**: `docs/security.md` in the same package.
- **Pi retry code**: `dist/bundle/chunks/chunk-KBNQNV33.js` in the same package
  (`isRetryableAssistantError`, `RETRYABLE_PROVIDER_ERROR_PATTERN`,
  `NON_RETRYABLE_PROVIDER_LIMIT_ERROR_PATTERN`); checked with
  `tests/pi-behaviour/retry_classification.mjs`.
- **Pi catalog**: `dist/bundle/chunks/chunk-6FED4JSS.js` in the same package (entries
  `claude-sonnet-5-5`, `claude-haiku-5-5`, `global.anthropic.claude-sonnet-5-5`,
  `global.anthropic.claude-haiku-5-5`, `eu.anthropic.claude-*-5-5`,
  `nvidia/nemotron-3-ultra-550b-a55b:free`).
- **Pi Bedrock provider**: `dist/bundle/chunks/bedrock-converse-stream.js` in the same package
  (`supportsPromptCaching`, `AWS_BEARER_TOKEN_BEDROCK`).
- **Prompt caching prices A**: Anthropic, Prompt caching,
  https://platform.claude.com/en/docs/build-with-claude/prompt-caching, opened 2026-12-07.
- **Prompt caching prices B**: OpenAI, Prompt caching,
  https://developers.openai.com/api/docs/guides/prompt-caching.md (not used by our pool; cited
  for comparison only).
- **Bedrock prompt caching**: Amazon Bedrock User Guide, Prompt caching for faster model
  inference, https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-caching.html, opened
  2026-12-07.
- **Gateway free-tier limits**: OpenRouter, Credit Limits and Rate Limits,
  https://openrouter.ai/docs/api_reference/limits, opened 2026-12-07 (saved copy outside the
  repository).
- **Harbor source**: `harbor` 0.28.0, `harbor/agents/installed/pi.py`,
  `harbor/agents/agent_auth_resolution.py`.
