# Known gaps

What the plugin, the harness and our evidence do **not** cover, as of 2026-12-07 (draft; updated
as runs finish). Each gap says what it affects and where it is shown.

## The plugin

| Gap | Effect | Shown in |
|---|---|---|
| **Direct requests are logged without usage.** Compaction summaries reach `route()` with `reason: direct` and are recorded as a `direct_request` event with the chosen model but no tokens or cost. | Receipts and any dashboard built on them under-count cost for long sessions that compact. Our tuning runs never compact (about 984K tokens with Pi's defaults), so our results are not affected. | `plugin/src/index.ts` (direct branch); SCN-03 |
| **A delegated sub-task has no router.** The child Pi runs with `--no-extensions` on one model. It gets the parent's avoided tiers only if the parent already saw a refusal. | A provider refusal inside a sub-task is retried on the same model and then ends the sub-task. | `plugin/src/subtask.ts`; SCN-02; unit test "a sub-task started after the parent saw a daily refusal…" |
| **Provider refusals move up a tier, not to another provider.** Section 9 knows tiers, not providers. A refusal that covers a whole provider (Anthropic's monthly spend cap) moves the retry to another model on the same provider. | Under an organisation-wide refusal, routed runs fail the same way pinned runs do, and only work that stays on the cheap tier survives. That can look like a routing win. | SCN-05; policy section 9 |
| **Some refusals never reach the router.** Pi does not retry a 400 (self-set spend limit, an unscoped API key) or Anthropic's 402 `billing_error`, so `route()` is not called again and no fallback is possible. | The run ends at the first refused call. In Harbor the trial scores 0 unless it is flagged. `run_batch.py` flags trials that end on an error for rerun. | `docs/evidence/pi-behaviour/retry-classification.md`; FAILURES.md N-03, N-05 |
| **First-call size estimate is low.** On the first call the switch-cost estimate counts the prompt as characters ÷ 4, which undercounts JSON tool schemas and the provider's own tool-use prompt (about 1,270 estimated against about 2,350 billed). A first call can also read a cache that another task left within 5 minutes, which the estimate treats as cold. | Under $0.003 per task on Sonnet, and the same on every tier, so the first tier chosen does not change. The estimate fields understate first-call cost. | FAILURES.md F-07; `docs/evidence/cache-check/README.md` |
| **Effort changes keeping the cache is taken from Pi's flag.** The estimates assume an effort change keeps the cache on Sonnet 5.5 and Haiku 5.5, because Pi marks them `supportsMidConvoEffort`. | If the flag is wrong, an effort step costs one cache rewrite that the estimate did not count. To be checked against cached token counts after an effort change in the batch runs. | WORLD §3; SOURCES |

## The evaluation

| Gap | Effect |
|---|---|
| **Configuration C (pi-jev-router) was not run.** We have no TypeSafe/Jev credentials. | No comparison with an existing router. |
| **The tuning tasks are all Python.** The held-out window spans Go, Java, Python, Rust and TypeScript. | Tuning choices (keyword lists, thresholds) may not carry over to other languages. Stated again in RESULTS.md. |
| **One sample for B, D, E and F per task; three for A and the best configuration.** As the brief sets. | Per-task differences of one pass are within noise for single samples. |
| **The cheap tier is a free shared endpoint.** NVIDIA's free API sends no rate-limit headers, its limits are not documented on the pages we read, and latency varies from 2 s to over 2 minutes. Connections sometimes time out after about 10.5 s, and one call needed all three of Pi's retries. | B and the cheap-tier parts of D and E depend on NVIDIA's load at run time. A trial that ends on connect errors is rerun, not scored. FAILURES.md N-07. |
| **Trials of one task share Anthropic's cache.** Requests with the same prefix within 5 minutes read each other's cache, and the A repeats of a task start minutes apart. On task 1 the second and third A trials read 3,204 and 4,513 tokens written by the first, and paid $0.0181 and $0.0092 instead of an estimated $0.0257 and $0.0201 alone. | Paid cost favours configurations run several times close together (A, and Best once it is repeated) over those run once. `eval/summarize_runs.py` reports a third figure, standalone (ESTIMATE), that reprices reads from other trials' caches as cache writes; comparisons between configurations use it next to the paid figure. For A it equals the receipt's pinned estimate. |
| **Our cheap tier is not the world's.** Copperline (the world) reaches Nemotron 3 Ultra through OpenRouter; our runs from policy 1.4.0 reach the same model through NVIDIA's API. | SCN-02's mechanism (OpenRouter's daily quota) was observed in our smoke runs, not in the batch. |
| **Costs are computed from Pi's catalog prices × the provider's token counts.** Harbor's `cost_usd` agrees with the receipts. Not yet compared with Anthropic's own usage page. | If Anthropic bills differently, for example minimum cache sizes, both our figures would be off together. |
| **Harbor runs Pi on Node 22** (Harbor's install); our sandbox uses Node 24. Harbor starts Pi with working directory `/` (`plugin_loaded.cwd`). | No difference seen so far. Paths in floors are matched on tool-call text, not on the working directory. |
