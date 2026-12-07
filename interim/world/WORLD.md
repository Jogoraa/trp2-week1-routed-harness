# Copperline agent platform: the world (draft for Sim Hours import)

Status: DRAFT, written 2026-12-07 before the Sim Hours authoring skill was available. The content
below is the source for the worldlet; it is converted to the platform's format with the authoring
skill and loaded with Import & check. Every behaviour of Pi or a provider is tagged with where it
comes from: **[doc: alias]** (documentation, see `interim/SOURCES.md`) or **[observed: path]**
(seen in our own runs this week, evidence in this repository).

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

**copperline-router 1.0.0** with policy **v1.2.0** (Developer Tooling) is a Pi extension that registers one selectable
model, `amazon-bedrock/copperline-router`. Pi calls its `route()` before every LLM request of the
session and dispatches the request to the physical model it returns **[doc: Pi virtual models]**.
A model change made during a run takes effect at the next LLM call **[observed:
docs/evidence/midrun/]**.

- **Policy file** `policy/routing-policy.yaml` (v1.2.0, effective 2026-12-08), plain English,
  owned by Developer Tooling; changes to the floor list need a review from Payments Security.
  Three tiers, by price: cheap = NVIDIA Nemotron 3 Ultra (`nemotron-3-ultra-550b-a55b:free`)
  through OpenRouter's free tier, mid = Claude Haiku 5.5, strong = Claude Sonnet 5.5, both on
  Amazon Bedrock through its `global.` (cross-region) inference profiles; efforts
  low/medium/high. Floors: `payments/ auth/ billing/ ledger/ secrets/ crypto/ credentials` →
  at least strong; `migrations/ alembic/ schema.sql` → at least mid. A floor applies once a path
  appears in the ticket text or in any tool call of the session. Cost ceiling $2.50 per task.
  Step up after 3 failed commands in a row, 2 failing test runs in a row, 5 edits to one file, or
  10 calls without progress (raise effort before model). Step down 2 calls after tests pass
  (lower effort before model). No-switch rules: at least 4 calls between model switches, at most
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
| strong | Claude Sonnet 5.5 on Bedrock (`global.` profile) | $2.00 | $10.00 | $0.10 | $2.50 | 5 min, refreshed on each hit | [doc: Pi catalog; Bedrock prompt caching; Prompt caching prices A] |
| mid | Claude Haiku 5.5 on Bedrock, prompt ≤ 100K tokens | $0.10 | $0.50 | $0.01 | $0.125 | 5 min | [doc: Pi catalog; Bedrock prompt caching; Prompt caching prices A] |
| mid | Claude Haiku 5.5 on Bedrock, prompt > 100K tokens | $0.50 | $2.50 | $0.05 | $0.625 | 5 min | [doc: Pi catalog; Prompt caching prices A] |
| cheap | Nemotron 3 Ultra `:free` via OpenRouter | $0 | $0 | $0 | $0 | not documented; assumed 300 s | [doc: Gateway free-tier limits; Pi catalog] |

Per million tokens. Behaviours the responders rely on:

- A cache belongs to one model: a new model cannot read the old model's cache, so a model switch
  writes the whole prefix again. Changing effort invalidates cached messages unless the model
  takes per-message effort **[doc: Prompt caching prices A ("What invalidates the cache")]**.
  Pi's catalog marks Anthropic's own Sonnet 5.5 and Haiku 5.5 entries `supportsMidConvoEffort`
  but none of the Bedrock entries **[doc: Pi catalog]**, so the world (and the router's estimates) assume an
  effort change resets the cache on both Bedrock models. This is an inference from the flag, to
  be confirmed from the cached token counts in our own runs.
- Bedrock caching: Pi adds cache points to Claude 5 requests on Bedrock **[doc: Pi Bedrock
  provider]**; the lifetime is 5 minutes by default (1 hour optional), reset on each hit; Bedrock
  reports cache reads and writes per response. A cache entry lives on the server that wrote it: a
  request served by another server or Region writes a new entry, and cross-region inference can
  cause more cache writes when demand is high **[doc: Bedrock prompt caching]**.
- Pi drops another model's thinking blocks after a switch **[doc: Brief, Requirement 5]**.
- Compaction: Pi summarises old messages when the context passes `contextWindow − reserveTokens`.
  Copperline sets `reserveTokens: 800000` in the monorepo's `.pi/settings.json` to keep sessions
  near 200K tokens, so long sessions compact several times a day. A compaction rewrites the
  prefix (a cache reset) and makes one **direct** summary request, which the router sends to the
  mid tier (Haiku 5.5) **[doc: Pi compaction; Pi virtual models]**.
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
  model's upstream provider). Claude models are called through Amazon Bedrock
  (`bedrock-runtime.us-east-1.amazonaws.com`, `global.` inference profiles) with a Bedrock API
  key. Both
  go through the corporate egress proxy (which only logs host, status and bytes). API keys come
  from the secrets broker into the container environment.
- **Agent CI (`agent-eval`)**, owned by Developer Tooling: every evening at 17:30 Toronto (22:30 UTC) it runs a fixed set of 20
  SWE-rebench Python tasks through Harbor 0.28.0 with Pi (configurations A, B and the router's
  configuration D) and posts pass rate, cost per passed task and switches to `#agent-platform`.
  A Harbor trial that ends with no patch scores 0 whatever the cause.
- **Cost dashboard "Agent Spend"** (Grafana, owned by Developer Tooling; read daily by
  Finance-Ops and team leads): built from the decision records and receipts shipped every 10
  minutes. Panels: spend per team and model, cost per task (routed vs the pinned estimate), cache
  hit rate, switches per task, error-stopped sessions. Provider invoices arrive in Finance-Ops'
  billing tool and are reconciled against the dashboard monthly.
- **Traces:** decision records and events (above); Pi session files
  (`~/.pi/agent/sessions/`, every assistant message names the physical model that answered);
  Harbor trial folders for CI; AWS Cost Explorer (Bedrock spend by model and usage type) and
  Bedrock model invocation logs (kept 30 days); OpenRouter's console (activity log,
  credits and the free-model daily counter).

## 5. Owners and paging

| Part | Owner | Paged when it breaks |
|---|---|---|
| Pi install, dev containers | Platform (SRE) | `sre-oncall` |
| Routing plugin, policy file, engines, `/route` | Developer Tooling | `tooling-oncall` (primary), Developer Tooling lead (secondary) |
| Floor list in the policy | Payments Security (reviewer) | `appsec-oncall` for floor changes |
| Agent CI and the Agent Spend dashboard | Developer Tooling | `tooling-oncall` |
| Provider accounts (AWS/Bedrock, OpenRouter), credits, invoices | Finance-Ops (billing), Security (keys) | Finance-Ops business hours; `secops-oncall` for keys |
| Code the agents change | the owning team | that team's on-call |

## 6. Where this world simplifies

- Copperline, its people, tickets, dashboards and the dollar figures in the scenarios are
  fictional. Prices, cache behaviour and Pi behaviour are real and cited. None of the world's
  numbers are results; results are only in `RESULTS.md`, traced to `runs/`.

- One monorepo and one dev-container image; real fleets have many.
- Toronto is UTC−5 in December, so OpenRouter's free-model day (a UTC day) starts at 19:00 in
  Toronto.
- All Claude traffic uses Bedrock's `global.` profiles; data-location rules are out of scope.
- The free model's cache lifetime is assumed (300 s); it costs $0 either way.
- The real pool in our runs uses a free-tier OpenRouter account (50 free requests a day);
  Copperline's account is assumed to have bought credit (1,000 a day).
- Token counts differ between providers' tokenizers; the dashboard uses each provider's own counts.
- The `reserveTokens: 800000` setting is a Copperline choice made for this world, not a Pi default
  (the default is 16384, which with 1M-token windows almost never compacts).
