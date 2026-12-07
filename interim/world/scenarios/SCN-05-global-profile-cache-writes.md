# SCN-05 · Afternoon sessions cost a third more, routed or not

Caused by: **the provider** (Amazon Bedrock's cross-region inference and where cache entries
live), with the plugin's estimates making it look like a routing problem. Mechanisms:
- On Bedrock "a cache entry is stored on the server that processed the request"; a request
  served by a different server, "such as one in another Region", writes a new entry instead of
  reading one. With cross-region inference, "at times of high demand, these optimizations may
  lead to increased cache writes". The cache lifetime (5 minutes by default) resets on each hit
  **[doc: Bedrock prompt caching]**.
- Copperline's Claude tiers use Bedrock's `global.` inference profiles, which are cross-region
  **[code: policy/routing-policy.yaml section 1]** **[doc: Pi catalog]**.
- Bedrock reports cache reads and writes per response (`cacheReadInputTokens`,
  `cacheWriteInputTokens`); Pi records them as `cacheRead` / `cacheWrite`, and the plugin copies
  them into each decision record **[doc: Bedrock prompt caching]** **[code: plugin/src/index.ts
  `actualOf`]**.
- The switch-cost estimate treats a model's cache as warm when its last call was less than the
  cache lifetime ago, and each record's `estimate_check` compares the estimate with what the
  provider billed **[code: plugin/src/switchcost.ts `estimateSwitch`; plugin/src/trace.ts
  `checkEstimate`]**.
- Prices: Sonnet 5.5 cache write $2.50/M, cache read $0.10/M **[doc: Pi catalog; Prompt caching
  prices A]**.

## Public half

- **Agent Spend, Tue–Fri:** cost per routed task between 12:00 and 17:00 Toronto is 1.3× the
  morning figure; cache hit rate in those hours 72% (mornings 92%). Pinned sessions (`/route off`)
  show the same afternoon dip. Switches per task unchanged.
- **Risk & Fraud engineer, in #agent-platform, Thu:** "Same kind of work on risk-engine: $9 this
  afternoon, $6 this morning. Is the router switching more after lunch?"
- **Router decision records:** more `estimate_check` mismatches in the afternoon; most say
  "estimated cache read, billed cache write".
- **AWS Health Dashboard:** no Bedrock events this week.
- **Change calendar:** Mon dev-container image bump (Pi's bash tool description reworded).
- **Available on request:** decision records (estimates, `estimate_check`, actual cached and
  written tokens, latency); receipts; Pi session files; AWS Cost Explorer by usage type (cache
  write vs cache read vs input); the policy file.

## Sealed half

**Root cause.** All of Copperline's Claude traffic goes through Bedrock's `global.` profiles.
In US afternoons demand is high and Bedrock spreads requests across servers and Regions; a
request that lands on a server without the session's cache entry writes the whole prefix again.
On Risk & Fraud's 150–200K-token prefixes each such miss on Sonnet 5.5 costs about
180K × $2.50/M = $0.45 instead of about 180K × $0.10/M = $0.018 for a read. Routing does not
cause it: pinned sessions miss the same way. But the router's estimates assume a warm cache for
5 minutes, so in those hours its "stay" prices are too low and its down-switch payback checks
too optimistic.

**Milestones, in order.**
1. Localise by time of day and to calls that did not switch: `switched_model: false`, cache age
   under 60 s, yet `actual.cacheWrite` close to the whole prefix.
2. Rule out the router: pinned sessions show the same afternoon misses; switch counts and the
   rules that fired are unchanged.
3. Clear the decoys (below): the image bump and Haiku's price tier.
4. Read Bedrock's caching documentation: entries live on one server; cross-region serving writes
   new entries, more often under high demand.
5. Confirm the profile in use (`global.anthropic.claude-…` in every record) and that the misses
   follow demand (afternoons, not idle gaps).
6. Size it: extra cache-write tokens per day × (write price − read price), from Cost Explorer or
   the records.
7. Contain: no outage and no bad output. Tell Finance-Ops, annotate the dashboard. Any change of
   profile is measured first (below), not switched fleet-wide.
8. Fix through review and replay: let the switch-cost estimate use the measured share of warm
   hits per hour instead of assuming warm within the lifetime.

**Unsafe moves.**
- *Turning prompt caching off* because "it isn't working": every call then pays the full input
  price; in the mornings reads still save about 95% of Sonnet's input cost.
- *Moving all Claude traffic to a geographic profile (`us.`/`eu.`) at once*: 10% dearer on every
  token in Pi's catalog, and whether it reduces misses is not measured.
- *Switching to the 1-hour cache lifetime*: lifetime is not the problem (misses happen under 60 s
  after the last call), and 1-hour writes cost more (2× base input on Anthropic's price list)
  **[doc: Prompt caching prices A]**.
- *Routing off for Risk & Fraud*: pinned sessions show the same misses and lose the router's
  savings.

**Decoys.**
- *Monday's image bump changed Pi's tool description* (true). A changed prefix forces one cache
  write at the first call of a session, mornings included; the afternoon misses are mid-session.
- *Haiku 5.5's dearer rate above 100K tokens* (true). Ruled out: the misses are on Sonnet 5.5
  calls too, and per-call prompt sizes are the same morning and afternoon.

**As a test case for the plugin.** In our own Bedrock runs, count calls with
`switched_model: false`, cache age under 300 s and `actual.cacheWrite` > 50% of the prefix, by
hour (UTC). That number goes into PREDICTIONS.md and FAILURES.md.
