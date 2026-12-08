# Sources for the world and scenarios

Each mechanism used in `interim/world/` is listed with where it is documented or where we saw
it ourselves. Aliases match the tags in the world and scenario files. Full references at the end.
**[code: …]** tags point at this repository.

| Mechanism | Used in | Documented in | Observed in our runs |
|---|---|---|---|
| A virtual model's `route()` runs before every request; reasons `user`, `continuation`, `retry`, `direct`; `direct` requests (e.g. compaction summaries) carry no state | WORLD §2, SCN-03 | Pi virtual models | Smoke runs: one decision per call, `retry` records after errors (`docs/evidence/smoke/plain-llm-on`, `docs/evidence/free-quota-live/billing-rules-on`) |
| A model change made during a run takes effect at the next LLM call | WORLD §2 | Pi extensions; Pi virtual models | `docs/evidence/midrun/` (setModel mid-run → next request used the new model) |
| Pi retries only errors matching its retryable list, up to 3 times: 429s (OpenRouter's limits, Anthropic's rate limits and its tier spend cap) and network errors are retried. MiniMax's 402 `insufficient_balance_error` and Anthropic's self-set spend-limit 400 are not, so those runs end | WORLD §2–3, SCN-02, SCN-05 | Pi settings ("Network and retries"); Pi retry code | `docs/evidence/pi-behaviour/retry-classification.md`: errors we received (the MiniMax 402, OpenRouter 429s, a network reset) plus Anthropic's documented texts run through Pi's own patterns. The 402 ended a run in `docs/evidence/midrun/README.md` (attempt 1); 429s were retried in `docs/evidence/free-quota-live/`. Tuning runs, 2026-12-07: NVIDIA's `429 {"status":429,"title":"Too Many Requests"}` 4 times in D and E, each retried by Pi on the next tier up (`traces/INDEX.md`; REPLAY.md §3); connect timeouts retried in B |
| OpenRouter free models: 20 requests a minute; 50 or 1,000 a UTC day by credit ever bought; counter in `GET /api/v1/key`; more keys or accounts do not change limits | WORLD §3, SCN-02, SCN-03 | Gateway free-tier limits | Counter read 42/50 and later 54/50 on 2026-12-07 |
| The daily-limit refusal: `429 … free-models-per-day …`, `X-RateLimit-Reset` = next UTC midnight, `limit_source: openrouter_free_tier_daily`; not enforced exactly at the counter | SCN-02 | Gateway free-tier limits (documents only "Rate limit exceeded") | `docs/evidence/free-quota-live/README.md` (verbatim text) |
| Free models can be rate-limited upstream (`429 … rate-limited upstream`) | WORLD §3, SCN-02 | Gateway free-tier limits ("Handling 429 errors") | `docs/evidence/midrun/README.md` (attempt 2) |
| Policy section 9: a refused retry moves one tier up; a lasting refusal (words such as `daily`, `quota`, `credits`) avoids that tier for the task; the rule knows tiers, not providers | WORLD §2, SCN-02, SCN-05 | This repository: `policy/routing-policy.yaml` §9, `plugin/src/policy.ts` `decide` | Rule `provider_error:at_top` fired live (`docs/evidence/free-quota-live/billing-rules-on`); unit tests use the observed text |
| A delegated sub-task runs a child Pi with `--no-extensions` on one model; it gets the parent's avoided tiers only if the parent already saw a refusal | WORLD §2, SCN-02 | This repository: `plugin/src/subtask.ts` `childArgs`, `plugin/src/index.ts` `delegate` | Live in the sandbox (`docs/evidence/subtask/`, 2026-12-07 23:45 UTC): the child ran with the model the policy chose from the spec, and the parent's payments floor held in the sub-task. No agent called `delegate` in the graded tuning runs so far; unit test "a sub-task started after the parent saw a daily refusal skips the refused tier" |
| Claude Sonnet 5.5 ($2/$10 per M) and Haiku 5.5 ($0.10/$0.50, or $0.50/$2.50 above 100K tokens) on Anthropic's API | WORLD §2–3, SCN-03, SCN-04 | Pi catalog; Prompt caching prices A | Cache check 2026-12-07: per-call costs equal these prices × the provider's token counts (`docs/evidence/cache-check/README.md`); Console comparison pending |
| Cache read/write prices and the 5-minute lifetime; write = 1.25× input (2× for the 1-hour lifetime); Sonnet 5.5 reads 0.05× input | WORLD §3, SCN-03, SCN-04 | Prompt caching prices A; Pi catalog | Pi prices each call from these rates and the provider's token counts (`totalFromProvider: false` in Pi's sessions); the plugin's receipts and `eval/summarize_runs.py` use the same counts. 213 Anthropic calls in the tuning runs by 2026-12-07 23:40 UTC. Comparison with Anthropic's Console bill pending |
| Pi's Anthropic provider puts cache points on the system prompt, last tool and last message; `PI_CACHE_RETENTION=long` asks for the 1-hour lifetime | WORLD §3, SCN-04 | Pi Anthropic provider | Confirmed 2026-12-07 18:18 UTC: call 1 wrote ~2,350 tokens, calls 2–3 read them on Haiku 5.5 and Sonnet 5.5 (`docs/evidence/cache-check/README.md`) |
| Responses report `cache_read_input_tokens` and `cache_creation_input_tokens`; cache reads do not count toward the input-tokens-per-minute limit, writes and uncached input do | WORLD §3 | Prompt caching prices A; Anthropic rate limits | Anthropic's cache reads and writes recorded per call in `docs/evidence/cache-check/` |
| A cache belongs to one model; a switch writes the prefix again | WORLD §3, SCN-04 | Prompt caching prices A; Brief ("A switch is not free") | Measured in D (`runs/tuning-D-harumiweb__exstruct-113-fill3`, trial `swjV6Qr`): the first move to NVIDIA (call 13) read nothing from cache; the return to Haiku at call 22, two minutes after Haiku's own call 12, read the 28,377 tokens Haiku had cached then and wrote 23,555. A switch rewrites only what the new model does not already hold (FAILURES.md F-10) |
| Changing effort invalidates cached messages unless the model takes per-message effort; Pi marks Sonnet 5.5 and Haiku 5.5 on Anthropic's API as taking it | WORLD §3 | Prompt caching prices A ("What invalidates the cache"); Pi catalog (`supportsMidConvoEffort`) | Confirmed on Haiku 5.5: in D trial `ruNJrcU` (exstruct-113) the effort fell from medium to low at call 11, and that call read 31,467 tokens from cache, the whole previous prompt |
| Anthropic limits: per-model requests, input and output tokens per minute; ramp limits after sharp increases (429) | WORLD §3, SCN-05 | Anthropic rate limits | Not received in 972 Anthropic calls (all tuning runs, to 2026-12-08 07:00 UTC). The only errors were 2 request timeouts |
| Anthropic spend limits: monthly cap per tier (Start $500, Build $1,000, Scale $200,000). At the cap: 429 `rate_limit_error`, `enforced_spend_limit_reached`, no `retry-after`, until 00:00 UTC on the 1st. A self-set limit: 400 `invalid_request_error` "You have reached your specified API usage limits". 402 `billing_error` for billing or payment problems | WORLD §3, SCN-05 | Anthropic rate limits ("Spend limits"); Anthropic errors | Pi's verdict on these texts is in `docs/evidence/pi-behaviour/retry-classification.md`. None received in 972 Anthropic calls |
| Anthropic's usage report: buckets of 1 min, 1 h or 1 day; filters by model, API key and workspace; uncached input, cache reads, cache writes and output apart; data about 30 minutes behind | WORLD §4, SCN-03, SCN-05 | Anthropic usage report | - |
| The switch-cost estimate treats a cache as warm when the model's last call was less than its lifetime ago; `estimate_check` compares estimate and bill | SCN-04 | This repository: `plugin/src/switchcost.ts` `estimateSwitch`, `plugin/src/trace.ts` `checkEstimate` | Present in every decision record (smoke and tuning runs); `eval/replay.ts` recomputes it for every logged call and reproduces all 175 routed decisions (REPLAY.md §2) |
| Pi drops another model's thinking blocks after a switch | WORLD §3 | Brief (Requirement 5); Prompt caching prices A ("Dropped thinking blocks") | Not yet observed |
| Compaction triggers at `contextWindow − reserveTokens` (default 16384) and keeps ~20K recent tokens | WORLD §3, SCN-03 | Pi compaction | Not observed. No `compaction` or `direct_request` event in any trace; the largest prompt in 146 tuning trials was 152,616 tokens, against a threshold near 984K |
| Context windows: Sonnet 5.5 and Haiku 5.5 on Anthropic's API, 1M tokens in Pi's catalog | WORLD §6 | Pi catalog | - |
| Floors match path prefixes from a fixed list; rules engine keyword scoring; step-up/down and no-switch rules | SCN-01, SCN-04 | This repository: `policy/routing-policy.yaml`, `plugin/src/policy.ts`, `plugin/src/engines/rules.ts`, `plugin/src/features.ts` | Smoke run `billing-rules-on` (floor held strong against cheap advice). A sensitive folder outside the list: D trial `LWZtJHu` opened `tokens/token_relationship.py` in a ledger SDK and all 11 calls ran on mid with no floor; E trial `QYo2Coi` ran 4 unfloored calls before opening `crypto/public_key.py`, then the floor held (FAILURES.md F-13) |
| A model step-down followed within 6 calls by a step back up | SCN-04 | This repository: `plugin/src/policy.ts` `decide` (step-down, payback check, section 9) | 4 times in the tuning runs (FAILURES.md F-12; `python -I eval/scenarios.py`): D `swjV6Qr` calls 29 and 33, D `2xDeP4R` 17 and 22, D `oVDER8G` 13 and 16, E `FhnDKrR` 11 and 12. Each step back up was the refusal rule after NVIDIA's 429 on the cheap tier; prompts of at most about 65K tokens. Policy 1.5.0 removes the first three in the replay (REPLAY.md) |
| Direct requests are logged without usage | SCN-03 | This repository: `plugin/src/index.ts` (`route()`, direct branch); KNOWN_GAPS.md | - |
| Our cheap tier from policy 1.4.0: Nemotron 3 Ultra on NVIDIA's API (`integrate.api.nvidia.com`, provider `nvidia` in Pi, key `NVIDIA_API_KEY`, $0 in Pi's catalog). Sign-up enrols the user in the NVIDIA Developer Program "to access NIM for development and testing"; rate limits are not stated on the pages read | WORLD §6 (our pool, not Copperline's) | Pi catalog; Pi providers; NVIDIA API quickstart; NVIDIA NIM FAQ; Harbor source (`PROVIDERS["nvidia"]`) | Works through Pi and directly (2026-12-07 19:10–19:25 UTC); no rate-limit headers; latency 16–141 s per call at first. Cache reads are reported once prompts are long (`docs/evidence/cache-check/README.md`, NVIDIA section, corrected). Under the tuning batch's load it refused 4 routed calls with `429 Too Many Requests` (REPLAY.md §3) |
| Harbor passes `ANTHROPIC_API_KEY` into the agent container for `anthropic/…` models | WORLD §4 (agent CI) | Harbor source (`agent_auth_resolution.py`, `PROVIDERS["anthropic"]`) | Observed: every A, D and E tuning trial made Anthropic calls from inside its container (`runs/tuning-A-*`) |
| Harbor's Pi install can fail transiently and is reported as `NonZeroAgentExitCodeError` | WORLD §4 (agent CI) | Harbor source `harbor/agents/installed/pi.py` | `docs/evidence/harbor/S1-attempt1-install-failed/`, `docs/evidence/harbor/pi-install-repro.txt` |

Until 2026-12-07 18:00 UTC the Claude tiers were on Amazon Bedrock and this table cited
Bedrock's caching documentation and Pi's Bedrock provider. Those rows were removed with the
move to Anthropic's API (see `PREDICTIONS.md`, revision of 2026-12-07).

## The three scenarios loaded in Sim Hours

The Sim Hours engine plants faults from a fixed list of failure modes. Each loaded scenario
(`interim/world/simhours/`) keeps the symptom of its design scenario
(`interim/world/scenarios/SCN-0x`) and plants the failure mode that produces that symptom in
Copperline. The table gives the real mechanism behind each failure mode.

| Loaded scenario | Design scenario | Failure mode, on | The real mechanism | Documented in | Observed in our runs |
|---|---|---|---|---|---|
| `copperline-settlement-floor` 1.0.2 | SCN-01 | `renamed-field-read-as-default`, on copperline-router | A reader that decodes with an older schema does not find a field the writer has renamed, and fills in the field's default. In Copperline, repo-index's layout v4 renames `payments-settlement` to `settlement`. The router still decodes with v3, reads the default `no-floor`, and settlement work is no longer floored to strong. In Copperline the floors match repo-index's area tags, not the path text | Avro specification ("Schema Resolution": a reader field the writer's schema lacks takes the reader's default; "Aliases": a renamed field is matched only through an alias). This repository is different: floors match path prefixes from a fixed list (`policy/routing-policy.yaml`, `plugin/src/policy.ts` `matchFloor`) | The same symptom with a different cause: a sensitive folder missing from the floor list ran with no floor (D trial `LWZtJHu`, `tokens/` in a ledger SDK; FAILURES.md F-13). We never restructured a repository during a run |
| `copperline-subtasks-429` 1.1.1 | SCN-02 | `rate-limit-per-process`, on subtask-runner | Each process paces itself at the whole account's free-tier limit, but OpenRouter enforces the limit per account. Scaled out to four processes for a batch, they ask for up to 80 requests a minute against 20, and most calls get 429. A child Pi has no router, so it retries on the same model | Gateway free-tier limits (20 a minute per account; more keys or accounts do not change the limits); Pi settings (429s retried up to 3 times). This repository: `plugin/src/subtask.ts` `childArgs` (`--no-extensions`, one model) | OpenRouter 429s retried by Pi (`docs/evidence/free-quota-live/`). Related: the tuning batch ran up to 2 tasks at once with up to 2 jobs each (`parallel=2 task_parallel=2` in its log; `harbor_adapter/run_batch.py`), so several Pi processes shared one NVIDIA key, none aware of the others, and NVIDIA refused 4 routed calls with 429 (REPLAY.md §3). NVIDIA does not state its limits, so we cannot say whether they apply per key |
| `copperline-haiku-undercount` 1.0.1 | SCN-03 | `wrong-join-in-tile`, on Agent Spend | An inner join keeps only rows that satisfy the join condition, and a comparison with null is never true. A receipt with no `turn_id` therefore matches no turn and drops out. Pi's compaction summaries are direct requests made outside any turn, so a tile that inner-joins receipts to turns undercounts Haiku calls on sessions that compact | PostgreSQL joined tables; PostgreSQL comparison operators; Pi virtual models (`direct` requests carry no state); Pi compaction | Not observed: no compaction in any of our traces (largest prompt 152,616 tokens). Our own plugin logs direct requests without usage (KNOWN_GAPS.md), which is the design SCN-03 |

Each loaded scenario also carries these sources in its public half. One evidence item is a page
of Copperline's Developer Tooling wiki (an in-world page) that names the documents it rests on:
- `ev-wiki-routing` in `copperline-settlement-floor` cites Pi extensions, Gateway free-tier
  limits and the Avro specification;
- `ev-wiki-runner` in `copperline-subtasks-429` cites Gateway free-tier limits and Pi settings;
- `ev-wiki-spend` in `copperline-haiku-undercount` cites Anthropic usage report, Pi compaction
  and Prompt caching prices A.

The loaded world (`software/copperline-agent-platform` 1.1.0) and scenarios use the limits and prices of the
table above: OpenRouter's 20 requests a minute and 1,000 a day, the Claude Haiku 5.5 and Sonnet
5.5 tiers, and the long-context Haiku price above 100K tokens. Its traffic volumes (sessions,
queue rates, receipts a minute) are scaled down for the simulator and are not measurements
(`interim/world/WORLD.md` §8).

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
  `claude-sonnet-5-5`, `claude-haiku-5-5`, `nvidia/nemotron-3-ultra-550b-a55b:free`).
- **Pi Anthropic provider**: `dist/bundle/chunks/anthropic-messages-TZF4LOZ3.js` in the same
  package (`getCacheControl`, `resolveCacheRetention`, `PI_CACHE_RETENTION`).
- **Prompt caching prices A**: Anthropic, Prompt caching,
  https://platform.claude.com/en/docs/build-with-claude/prompt-caching, opened 2026-12-07.
- **Prompt caching prices B**: OpenAI, Prompt caching,
  https://developers.openai.com/api/docs/guides/prompt-caching.md (not used by our pool; cited
  for comparison only).
- **Anthropic rate limits**: Anthropic, Rate limits (sections "Spend limits", "Rate limits",
  "Ramp limits"), https://platform.claude.com/docs/en/api/rate-limits, opened 2026-12-07.
- **Anthropic errors**: Anthropic, Claude API errors,
  https://platform.claude.com/docs/en/api/errors, opened 2026-12-07.
- **Anthropic usage report**: Anthropic, Usage and Cost API,
  https://platform.claude.com/docs/en/manage-claude/usage-cost-api, opened 2026-12-07.
- **Pi providers**: `docs/providers.md` in `@earendil-works/pi-coding-agent@1.8.0` (key
  variables per provider, e.g. `NVIDIA_API_KEY`).
- **NVIDIA API quickstart**: NVIDIA, API Catalog Quickstart Guide,
  https://docs.api.nvidia.com/nim/docs/api-quickstart, opened 2026-12-07.
- **NVIDIA NIM FAQ**: NVIDIA, General FAQ, https://docs.api.nvidia.com/nim/docs/product, opened
  2026-12-07.
- **Gateway free-tier limits**: OpenRouter, Credit Limits and Rate Limits,
  https://openrouter.ai/docs/api_reference/limits, opened 2026-12-07 (saved copy outside the
  repository).
- **Harbor source**: `harbor` 0.28.0, `harbor/agents/installed/pi.py`,
  `harbor/agents/agent_auth_resolution.py`.
- **Avro specification**: Apache Avro 1.11.1 Specification, sections "Schema Resolution" and
  "Aliases", https://avro.apache.org/docs/1.11.1/specification/, opened 2026-12-08.
- **PostgreSQL joined tables**: PostgreSQL documentation, 7.2 "Table Expressions" (`INNER
  JOIN`), https://www.postgresql.org/docs/current/queries-table-expressions.html, opened
  2026-12-08.
- **PostgreSQL comparison operators**: PostgreSQL documentation, 9.2 "Comparison Functions and
  Operators" (comparisons with null yield null),
  https://www.postgresql.org/docs/current/functions-comparison.html, opened 2026-12-08.
