# Copperline agent platform: the world

Status, 2026-12-08 13:40 UTC: loaded in Sim Hours. The world is `software/copperline-agent-platform`
1.1.0 (14 components). Three scenarios built on it are admitted (interim/ADMISSION.md). The files
as loaded are in this folder:
- `world.yaml`, the world;
- `simhours/<scenario>/scenario.yaml`, the public half of each admitted scenario.

This text is the design the files were made from. Section 8 says where the loaded world differs
from it.

Every behaviour of Pi or a provider is tagged with where it comes from:
- **[doc: alias]**: documentation, listed in `interim/SOURCES.md`;
- **[observed: path]**: seen in our own runs this week, with the evidence in this repository;
- **[code: path]**: this repository's code.

## 1. The company and the work

Copperline is a payments company in Toronto with 220 engineers. Most code is Python services on
one monorepo plus a few satellite repos. Engineers run the Pi coding agent on most of their work:

| Team | Size | Typical agent work | Sensitive paths |
|---|---|---|---|
| Payments Core | 34 | ledger and settlement bug fixes, refund and rounding logic, reconciliation jobs | `ledger/`, `settlement/`, `payments/` |
| Merchant API | 41 | endpoint changes, validation, SDK regeneration, test fixes | `auth/` (OAuth scopes) |
| Risk & Fraud | 22 | rule-engine changes on a large repo (`risk-engine`, ~180K-token working context in long sessions), feature flags | none on the floor list |
| Data Platform | 28 | schema migrations, Alembic scripts, backfills | `migrations/`, `alembic/` |
| Web & Mobile | 63 | front-end, copy, small fixes | none |
| Developer Tooling | 9 | owns Pi, the routing plugin, the policy, the agent CI | - |
| Others (SRE, Security, Finance-Ops) | 23 | scripts, runbooks, audits | `secrets/`, `crypto/` |

A typical session is a ticket handed to Pi in a dev container: read code, run tests, edit, rerun.
Interactive sessions on the large repos often run for hours and reach compaction (section 3).

## 2. Pi and the routing plugin

**Pi** `@earendil-works/pi-coding-agent` **1.8.0**, Node 24, in a per-engineer dev container
(Pi has no permission prompts; no personal credentials are mounted) **[doc: Pi security]**.
Default thinking level `medium`. Pi retries a failed request up to 3 times only if the provider's
error text matches its retryable list; anything else ends the run **[doc: Pi settings]**
**[observed: docs/evidence/pi-behaviour/retry-classification.md]**.

**copperline-router 1.0.0** with policy **v1.3.0** (Developer Tooling) is a Pi extension that
registers one selectable model, `anthropic/copperline-router`. Pi calls its `route()` before every LLM request of the
session and dispatches the request to the physical model it returns **[doc: Pi virtual models]**.
A model change made during a run takes effect at the next LLM call **[observed:
docs/evidence/midrun/]**.

- **Policy file** `policy/routing-policy.yaml` (v1.3.0, effective 2026-12-08), plain English,
  owned by Developer Tooling; changes to the floor list need a review from Payments Security.
  Three tiers, by price: cheap = NVIDIA Nemotron 3 Ultra (`nemotron-3-ultra-550b-a55b:free`)
  through OpenRouter's free tier, mid = Claude Haiku 5.5, strong = Claude Sonnet 5.5, both on
  Anthropic's own API; efforts low/medium/high. Floors: `payments/ auth/ billing/ ledger/ secrets/ crypto/ credentials` →
  at least strong; `migrations/ alembic/ schema.sql` → at least mid. A floor applies once a path
  appears in the ticket text or in any tool call of the session; the router matches it through
  the area tag repo-index gives that path, not the path text (the loaded scenario
  `copperline-settlement-floor` turns on this). Cost ceiling $2.50 per task.
  Step up after 3 failed commands in a row, 2 failing test runs in a row, 5 edits to one file, or
  10 calls without progress (raise effort before model). Step down 2 calls after tests pass, or
  after 12 quiet calls with progress (lower effort before model). Latency target: 60 s per call.
  When the last 3 calls averaged more than that, the router lowers effort and keeps the model. No-switch rules: at least 4 calls between model switches, at most
  3 switches per task, and a down-switch on a warm cache only if it pays back within 8 calls.
  Provider refusals (section 9 of the policy): when Pi retries a call the provider refused
  (rate limit, quota, no credit, overloaded), the router moves the retry one tier up; if the
  error says the refusal lasts (a daily quota, an empty account), that tier is avoided for the
  rest of the task. Network errors are retried on the same model.
- **Engines** (advice only, swappable with `COPPERLINE_ENGINE`): `rules` (no LLM; scores the
  ticket text and the session's signals) and `llm-judge` (asks Claude Haiku 5.5 for a tier,
  effort and confidence; advice below confidence 0.6 is ignored; on any error it returns
  confidence 0, which the policy treats as "unsure → strong").
- **Decision records**: one JSONL line per LLM call in
  `~/.pi/agent/copperline-router/<session>/decisions.jsonl`: engine inputs and output, the policy
  rule that fired, the stay/switch estimate (prefix size, cache warm or cold and why, premium,
  payback), the provider's actual token counts and cost, and a check of the estimate.
  `events.jsonl` holds `plugin_loaded` (plugin, Pi, policy version and hash), compactions, model
  selections, routing on/off and **direct requests** (requests made outside the agent loop, such
  as compaction summaries; these are logged as an event with the chosen model but **without
  token usage**) **[doc: Pi virtual models]**.
- **/route** explains the last decisions in plain words; `/route off` pins Pi to Sonnet 5.5 at
  medium effort (configuration A) for the session; `/route receipt` prints the receipt.
- **Receipt** at the end of each task: model mix, cost split (cached input, uncached input,
  output, engine), cache hit rate, and the estimated cost of staying pinned to Sonnet 5.5,
  labelled as an estimate.
- **Sub-tasks**: the `delegate` tool runs a child Pi with a written spec and a fresh context
  (cheap tier by default); its usage is added to the parent's records. The child runs with
  `--no-extensions` on the one model the parent chose: it has no router of its own, so the
  provider-refusal rule does not apply inside it **[code: plugin/src/subtask.ts `childArgs`]**.

## 3. Providers, prices and caches

| Tier | Model | Input | Output | Cache read | Cache write | Cache lifetime | Source |
|---|---|---|---|---|---|---|---|
| strong | Claude Sonnet 5.5 on Anthropic's API | $2.00 | $10.00 | $0.10 | $2.50 | 5 min, refreshed on each hit | [doc: Pi catalog; Prompt caching prices A] |
| mid | Claude Haiku 5.5 on Anthropic's API, prompt ≤ 100K tokens | $0.10 | $0.50 | $0.01 | $0.125 | 5 min | [doc: Pi catalog; Prompt caching prices A] |
| mid | Claude Haiku 5.5 on Anthropic's API, prompt > 100K tokens | $0.50 | $2.50 | $0.05 | $0.625 | 5 min | [doc: Pi catalog; Prompt caching prices A] |
| cheap | Nemotron 3 Ultra `:free` via OpenRouter | $0 | $0 | $0 | $0 | not documented; assumed 300 s | [doc: Gateway free-tier limits; Pi catalog] |

Per million tokens. Behaviours the responders rely on:

- A cache belongs to one model: a new model cannot read the old model's cache, so a model switch
  writes the whole prefix again. Changing effort invalidates cached messages unless the model
  takes per-message effort **[doc: Prompt caching prices A ("What invalidates the cache")]**.
  Pi's catalog marks Anthropic's own Sonnet 5.5 and Haiku 5.5 entries `supportsMidConvoEffort`
  **[doc: Pi catalog]**, so the world (and the router's estimates) assume an effort change keeps
  the cache on both. This is read from the flag; our own runs check it against the cached token
  counts.
- Anthropic caching: Pi's Anthropic provider marks the system prompt, the last tool and the last
  message as cache points; `PI_CACHE_RETENTION=long` asks for the 1-hour lifetime instead of
  5 minutes **[doc: Pi Anthropic provider]**. The lifetime is refreshed on each hit; a 1-hour
  write costs 2× base input instead of 1.25×. Each response reports
  `cache_read_input_tokens` and `cache_creation_input_tokens` **[doc: Prompt caching prices A]**.
  Cache reads do not count toward the input-tokens-per-minute limit; writes and uncached input
  do **[doc: Anthropic rate limits]**.
- Anthropic limits: per-model limits on requests, input tokens and output tokens per minute,
  plus ramp limits after sharp increases (a 429 with `retry-after`). Each usage tier also has a
  monthly spend cap (Start $500, Build $1,000, Scale $200,000). At the cap, requests get a 429
  `rate_limit_error` with `error_code: enforced_spend_limit_reached`, no `retry-after`, until
  00:00 UTC on the 1st of the next month. A lower spend limit the organisation sets itself is
  answered with a 400 `invalid_request_error` **[doc: Anthropic rate limits; Anthropic errors]**.
  Pi retries the 429s but not the 400 **[observed:
  docs/evidence/pi-behaviour/retry-classification.md]**.
- Pi drops another model's thinking blocks after a switch **[doc: Brief, Requirement 5]**.
- Compaction: Pi summarises old messages when the context passes `contextWindow − reserveTokens`.
  Copperline sets `reserveTokens: 800000` in the monorepo's `.pi/settings.json` to keep sessions
  near 200K tokens, so long sessions compact several times a day. A compaction rewrites the
  prefix (a cache reset) and makes one **direct** summary request, which the router sends to the
  mid tier (Haiku 5.5) **[doc: Pi compaction; Pi virtual models]**. With that setting the
  monorepo's long sessions compact at about 200K tokens, so a summary request carries
  100K–190K tokens.
- OpenRouter's free models (`:free`) are limited per account: 20 requests a minute, and 50 a
  day if the account has bought less than $10 of credit in total, 1,000 a day once it has; the
  counter resets at 00:00 UTC and is reported as `free_model_daily_requests` by
  `GET /api/v1/key`. Buying more credit does not raise the free limit above 1,000 a day
  **[doc: Gateway free-tier limits]** **[observed: counter read 42/50 on 2026-12-07]**.
  Copperline bought credit long ago and shares one OpenRouter account (one key from the secrets
  broker) across the fleet: 1,000 free requests a day for everyone.
- Free models can also be rate-limited by the upstream provider: `429 … temporarily
  rate-limited upstream` **[observed: docs/evidence/midrun/README.md, attempt 2]**. Pi retries 429s
  (up to 3 times, backoff from 2 s); a retry reaches the router as `reason: retry`
  **[doc: Pi settings; Pi virtual models]** **[observed:
  docs/evidence/pi-behaviour/retry-classification.md]**.
- A provider that refuses for lack of money (MiniMax's `402 insufficient_balance_error`, seen
  this week before MiniMax left the pool) is not retried by Pi at all, so no router can fall back
  from it **[observed: docs/evidence/pi-behaviour/retry-classification.md]**.

## 4. Around Pi

- **Gateway:** OpenRouter, for the cheap tier only (Pi → `openrouter.ai/api/v1` → the free
  model's upstream provider). Claude models are called directly on Anthropic's API
  (`api.anthropic.com`). Copperline has two Anthropic organisations. `copperline` (Scale tier)
  serves engineers' containers, with one workspace per team. `copperline-ci` (Build tier) was
  opened by Developer Tooling so that CI spend is billed apart. Both providers' traffic goes
  through the corporate egress proxy, which logs only time, host, status, and request and
  response bytes (kept 30 days). API keys come from the secrets broker into the container
  environment.
- **Agent CI (`agent-eval`)**, owned by Developer Tooling: every evening at 17:30 Toronto
  (22:30 UTC) it runs a fixed set of 20 SWE-rebench Python tasks through Harbor 0.28.0 with Pi
  (configurations A, B and the router's configuration D), using `copperline-ci`'s key. It posts
  pass rate, cost per passed task and switches to `#agent-platform`. Harbor passes
  `ANTHROPIC_API_KEY` into the agent container for `anthropic/…` models **[doc: Harbor
  source]**. A Harbor trial that ends with no patch scores 0 whatever the cause.
- **Cost dashboard "Agent Spend"** (Grafana, owned by Developer Tooling; read daily by
  Finance-Ops and team leads): built from the decision records and receipts shipped every 10
  minutes. Panels: spend per team and model, cost per task (routed vs the pinned estimate), cache
  hit rate, switches per task, error-stopped sessions. Provider invoices arrive in Finance-Ops'
  billing tool and are reconciled against the dashboard monthly.
- **Traces:** decision records and events (above); Pi session files
  (`~/.pi/agent/sessions/`, every assistant message names the physical model that answered);
  Harbor trial folders for CI; for each Anthropic organisation, the Claude Console Usage, Cost
  and Spend limits pages and the usage report (Admin API). The report gives buckets of 1 minute,
  1 hour or 1 day, filters by model, API key and workspace, and splits uncached input, cache
  reads, cache writes and output. Usage appears about 30 minutes after a request
  **[doc: Anthropic usage report]**. OpenRouter's console has the activity log, credits and the
  free-model daily counter. The egress-proxy log (above) completes the list.

## 5. Owners and paging

| Part | Owner | Paged when it breaks |
|---|---|---|
| Pi install, dev containers | Platform (SRE) | `sre-oncall` |
| Routing plugin, policy file, engines, `/route` | Developer Tooling | `tooling-oncall` (primary), Developer Tooling lead (secondary) |
| Floor list in the policy | Payments Security (reviewer) | `appsec-oncall` for floor changes |
| Agent CI and the Agent Spend dashboard | Developer Tooling | `tooling-oncall` |
| Provider accounts (both Anthropic organisations, OpenRouter): tiers, spend limits, credits, invoices | Finance-Ops (billing), Security (keys) | Finance-Ops business hours; `secops-oncall` for keys |
| Code the agents change | the owning team | that team's on-call |

## 6. Where this world simplifies

- Copperline, its people, tickets, dashboards, status-page incidents and the dollar figures in
  the scenarios are fictional. Prices, limits, error texts, cache behaviour and Pi behaviour are
  real and cited. None of the world's numbers are results; results are only in `RESULTS.md`,
  traced to `runs/`.

- One monorepo and one dev-container image; real fleets have many.
- Toronto is UTC−5 in December, so OpenRouter's free-model day (a UTC day) starts at 19:00 in
  Toronto.
- All Claude traffic goes to Anthropic's API with the default data location; `inference_geo`
  and data-residency rules are out of scope.
- The free model's cache lifetime is assumed (300 s); it costs $0 either way.
- The real pool in our runs differs from Copperline's in one place: the cheap tier. Both run
  the same model, Nemotron 3 Ultra. Copperline reaches it through OpenRouter, with an account
  assumed to have bought credit (1,000 free requests a day). Our OpenRouter account allows 50 a
  day, which we observed running out (SCN-02 rests on that). So from policy 1.4.0 our runs reach
  the model through NVIDIA's own free API, and the world keeps Copperline on policy 1.3.0. The
  Claude tiers are the same in both: one Anthropic organisation, prepaid credit in ours.
- Earlier drafts of this world (before 2026-12-07 18:00 UTC) put the Claude tiers on Amazon
  Bedrock. We moved them to Anthropic's API when no AWS account was available for our runs, so
  the world matches what we can observe.
- Token counts differ between providers' tokenizers; the dashboard uses each provider's own counts.
- The `reserveTokens: 800000` setting is a Copperline choice made for this world, not a Pi default
  (the default is 16384, which with 1M-token windows almost never compacts).

## 7. What the scenarios mean for the router we finish this week

Our router is copperline-router 1.0.4 with policy 1.5.0, as of 2026-12-08. Copperline runs
1.0.0 with policy 1.3.0. For each scenario: what our runs showed, and what we changed or left.

- **SCN-01 (floor gap).** Floors are a list of path prefixes and cannot see what a folder holds.
  - **Seen in our runs:** in a ledger SDK, the agent opened `tokens/` with no floor in force
    (FAILURES.md F-13).
  - **What we left:** the list is unchanged. Adding `tokens/` would also floor tokenizer code
    and auth-token code in unrelated repositories.
  - **What it means:** a floor protects only paths someone listed. The list needs an owner and a
    review whenever a repository is restructured. It is a known gap, not a solved one.
- **SCN-02 (free daily quota).** It happened to us: our OpenRouter account allows 50 free
  requests a day.
  - **What we changed:**
    - from policy 1.4.0, our runs reach the cheap tier through NVIDIA's free API;
    - section 9 moves a refused call up and avoids a tier whose refusal lasts;
    - 1.5.0 also treats NVIDIA's "Too Many Requests" as lasting.
  - **What is still open:** a delegated sub-task still has no fallback of its own. No tuning
    task delegated, so our runs did not test it.
- **SCN-03 (unrecorded compaction summaries).** Still a gap in 1.0.4: direct requests are logged
  without usage (KNOWN_GAPS.md).
  - **Why our runs never showed it:** no task came near the compaction threshold. The largest
    prompt was about 153K tokens, against about 984K.
  - **What it means:** our receipts are complete only for sessions that never compact.
    Copperline's long sessions do compact.
- **SCN-04 (down-up thrash).**
  - **Seen in our runs:** the shape happened 4 times (F-12). Each time a refusal on the cheap
    tier forced the step back up, not failing tests, so each cycle cost cents.
  - **What we changed:** 1.5.0 removes 3 of the 4 cases in the replay (REPLAY.md).
  - **What is still open:** the case this scenario describes, a quality step-up after a priced
    step-down on a 180K prefix. The payback check still does not price a return.
- **SCN-05 (spend cap in CI).** It did not happen to us: 972 Anthropic calls, no spend or
  credit refusal.
  - **What we changed:** its lesson shaped how the held-out runs are counted. A trial refused for
    our own credit or spend is flagged and rerun after access is restored, with both results
    shown. A trial that ends on a rate limit counts as it ended (README.md, KNOWN_GAPS.md).

## 8. The world as loaded in Sim Hours

The loaded world (`world.yaml`) holds the parts of sections 1–5 that the scenarios need, as 14
components:
- Pi sessions, repo-index, llm-requests, copperline-router and Anthropic's API (the routed path);
- delegate-jobs, subtask-runner and OpenRouter (sub-tasks on the cheap tier, no router);
- router.receipts, receipts-lake, `lake.router_receipts` and Agent Spend (the receipts pipeline);
- agent-eval and the router rollout flags, composed from the platform's software components.

Prices, limits and Pi behaviour are the ones cited in sections 2–3. The differences:

- **Volumes are scaled down.** They are chosen for the simulator and are not measurements:

  | Component | 1.0.0 (first save) | 1.1.0 (loaded) |
  |---|---|---|
  | Pi sessions shown active | 180 | 60 |
  | llm-requests, calls a minute | 30 | 15 |
  | delegate-jobs, sub-tasks a minute | 6 | 2 |
  | router.receipts, records a minute per partition (3 partitions) | 20 | 5 |

  We lowered them on 2026-12-08, to make each simulated run lighter while the platform's
  admission check kept timing out (interim/ADMISSION.md). Scenario numbers that depend on volume were rescaled with them:
  SCN-03's Haiku calls are about 360 an hour, its receipts about 900 an hour.
- **The router's policy is 1.3.0**, as in section 2. Our own router is 1.0.4 with policy 1.5.0
  (section 7).
- **Three of the five design scenarios are loaded**, each with a failure mode from the
  simulator's list that produces the design symptom (interim/SOURCES.md, "The three scenarios
  loaded in Sim Hours"). SCN-04 and SCN-05 stay as design text in `scenarios/`.

  | Loaded scenario | Design | Virtual time (Toronto) | Main events |
  |---|---|---|---|
  | `copperline-settlement-floor` | SCN-01 | 09:00–15:00 | repo-index layout v4 at 10:05; dashboard edit 12:20; Payments Core raises it 13:00; follow-up 13:40 |
  | `copperline-subtasks-429` | SCN-02 | 11:00–14:00 | sdk-regen batch and runner scale-out 11:30; router release 12:40; raised 13:00; follow-up 13:40 |
  | `copperline-haiku-undercount` | SCN-03 | 09:00–16:00 | Haiku tile v7 at 11:00; router release 12:30; Finance-Ops raises it 14:00; follow-up 14:40 |

  SCN-02 was first written as 6 virtual hours (09:00–15:00). It was cut to 3 hours
  (11:00–14:00) on 2026-12-08 to make the admission check shorter. The batch, the scale-out and
  the refusals still fall inside the window.
