# Sources for the world and scenarios

Each mechanism used in `interim/world/` is listed with where it is documented or where we saw
it ourselves. Aliases match the tags in the world and scenario files. Full references at the end.

| Mechanism | Used in | Documented in | Observed in our runs |
|---|---|---|---|
| A virtual model's `route()` runs before every request; reasons `user`, `continuation`, `retry`, `direct`; `direct` requests (e.g. compaction summaries) carry no state | WORLD §2, SCN-03 | Pi virtual models | Smoke runs: one decision per call, `retry` records after network errors (`docs/evidence/smoke/plain-llm-on`) |
| A model change made during a run takes effect at the next LLM call | WORLD §2 | Pi extensions; Pi virtual models | `docs/evidence/midrun/` (setModel mid-run → next request used the new model) |
| Pi retries only errors matching its retryable list; MiniMax's 402 `insufficient_balance_error` matches neither list, so the run ends | WORLD §2–3, SCN-02 | Pi settings ("Network and retries"); Pi retry code | `docs/evidence/pi-behaviour/retry-classification.md`; the 402 itself in `docs/evidence/midrun/README.md` (attempt 1) |
| MiniMax bills from a prepaid account balance | SCN-02 | MiniMax pricing | 402 on 2026-12-07 with an empty balance |
| Cache read/write prices and the 5-minute lifetime; cache write = 1.25× input; Sonnet 5.5 reads 0.05× input; Haiku 5.5 price tier above 100K prompt tokens | WORLD §3, SCN-03, SCN-04 | Prompt caching prices A | Plugin receipts price actual cached/uncached counts with these rates (smoke runs; to be checked against Anthropic usage in the first paid run) |
| A cache belongs to one model; a switch writes the prefix again | WORLD §3, SCN-04 | Prompt caching prices A; Brief ("A switch is not free") | To be measured in configs D/E (decision records `actual.cacheWrite` after `switched_model`) |
| Changing effort invalidates cached messages unless the model takes per-message effort | WORLD §3 | Prompt caching prices A ("What invalidates the cache"); Pi catalog (`supportsMidConvoEffort` on Sonnet 5.5, absent on Haiku 5.5) | Inference; to be checked in our logs |
| Pi drops another model's thinking blocks after a switch | WORLD §3 | Brief (Requirement 5); Prompt caching prices A ("Dropped thinking blocks") | Not yet observed |
| Compaction triggers at `contextWindow − reserveTokens` (default 16384) and keeps ~20K recent tokens | WORLD §3, SCN-03 | Pi compaction | Not yet observed (1M windows; no smoke run reached it) |
| MiniMax-M4 prices; no documented cache lifetime | WORLD §3 | MiniMax pricing; MiniMax caching | - |
| Context windows: Sonnet 5.5, Haiku 5.5, MiniMax models 1M tokens in Pi's catalog | WORLD §6 | Pi catalog | - |
| Floors match path prefixes from a fixed list; rules engine keyword scoring; step-up/down and no-switch rules | SCN-01, SCN-04 | This repository: `policy/routing-policy.yaml`, `plugin/src/policy.ts`, `plugin/src/engines/rules.ts`, `plugin/src/features.ts` | Smoke run `billing-rules-on` (floor held strong against cheap advice) |
| Direct requests are logged without usage | SCN-03 | This repository: `plugin/src/index.ts` (`route()`, direct branch); KNOWN_GAPS.md | - |
| Harbor's Pi install can fail transiently and is reported as `NonZeroAgentExitCodeError` | (world: agent CI) | Harbor source `harbor/agents/installed/pi.py` | `docs/evidence/harbor/S1-attempt1-install-failed/`, `docs/evidence/harbor/pi-install-repro.txt` |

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
- **Pi catalog**: `dist/bundle/chunks/chunk-6FED4JSS.js` in the same package (model entries for
  `claude-sonnet-5-5`, `claude-haiku-5-5`, `MiniMax-M3.1-Flash`).
- **Prompt caching prices A**: Anthropic, Prompt caching,
  https://platform.claude.com/en/docs/build-with-claude/prompt-caching, opened 2026-12-07.
- **Prompt caching prices B**: OpenAI, Prompt caching,
  https://developers.openai.com/api/docs/guides/prompt-caching.md (not used by our pool; cited
  for comparison only).
- **MiniMax pricing**: MiniMax, Pricing / Pay-as-you-go billing,
  https://platform.minimax.io/docs/guides/pricing, opened 2026-12-07.
- **MiniMax caching**: MiniMax, Prompt caching docs on platform.minimax.io, opened 2026-12-07.
- **Harbor source**: `harbor` 0.28.0, `harbor/agents/installed/pi.py`.
