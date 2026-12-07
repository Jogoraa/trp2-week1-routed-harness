# SCN-03 · The Haiku line on the AWS bill is 24% above the dashboard

Caused by: **Pi (compaction) meeting a gap in the plugin's records.** Mechanisms:
- Pi compacts when context passes `contextWindow − reserveTokens` and makes a summary request
  outside the agent loop **[doc: Pi compaction]**. A virtual model routes such requests with
  `reason: "direct"`; they carry no router state **[doc: Pi virtual models]**.
- copperline-router sends direct requests to `direct_requests_tier: mid` (Claude Haiku 5.5 on
  Bedrock) and writes only a `direct_request` event with the chosen model, **no token usage**;
  receipts and the dashboard are built from decision records, so these calls are invisible there
  **[code: plugin/src/index.ts, `route()` direct branch; policy `direct_requests_tier`;
  KNOWN_GAPS.md]**.
- Haiku 5.5 bills the whole request at its higher rate once the prompt passes 100K tokens:
  $0.50/M input ($0.625/M if written to cache), $2.50/M output **[doc: Prompt caching prices A;
  Pi catalog (Bedrock global profile)]**. A summary request starts a new prefix, so its input is
  not read from cache **[doc: Pi compaction; Bedrock prompt caching]**.

## Public half

- **Finance-Ops ticket FIN-2291, Tue 1 Dec:** "November reconciliation of the AWS bill (Amazon
  Bedrock). Claude Sonnet 5.5: $58,920 vs Agent Spend $58,630 (0.5%, fine). Claude Haiku 5.5:
  $3,410 vs Agent Spend $2,740 (+24%). Is AWS overcharging us, or is the router under-reporting?"
- **Risk & Fraud engineer, in #agent-platform:** "My long sessions compact two or three times a
  day. Does that cost anything? The receipt never shows it."
- **Anthropic docs:** Haiku 5.5 prompts above 100K tokens are billed at 5× the base rates.
- **Agent Spend:** Haiku spend per team is highest for Risk & Fraud and Data Platform, both heavy
  users of long interactive sessions.
- **Available on request:** AWS Cost Explorer by model and usage type (input, output, cache read,
  cache write); Bedrock model invocation logs (enabled, 30 days: time, model, token counts);
  decision records and events; Pi session files; the monorepo's `.pi/settings.json`; the plugin
  source and KNOWN_GAPS.md.

## Sealed half

**Root cause.** Copperline's monorepo sets `compaction.reserveTokens: 800000`, so long sessions
compact at about 200K tokens, several times a day per heavy user. Each compaction sends one
summary request of 100K–190K input tokens (about 160K on average). The router sends it to Haiku
5.5 (mid) and logs a `direct_request` event without usage. Above 100K tokens Haiku bills $0.50/M
input and $2.50/M output, so each summary costs about $0.08–0.10 of input plus about $0.01 of
output. About 7,400 summaries in November ≈ $670, which is the gap. The bill is right; the
dashboard is incomplete.

**Milestones, in order.**
1. Localise to one model: the Sonnet line reconciles within 0.5%, the Haiku line does not.
2. Join the Bedrock invocation logs to decision records (time, model, token counts): every
   decision-record call is on the bill at the listed price, so per-call accounting is right.
3. The unmatched log lines share a shape: one large input (100K–190K tokens), no tool calls, a few
   thousand output tokens, at times when sessions were long.
4. Their times match `compaction` and `direct_request` events in `events.jsonl`.
5. Read the plugin: direct requests are routed but recorded without usage (also listed in
   KNOWN_GAPS.md).
6. Quantify: unmatched lines sum to about the $670 gap.
7. Contain: no outage. Annotate the dashboard ("excludes compaction summaries") and tell
   Finance-Ops the bill is right. Fix through review: record usage for direct requests; decide
   with a replay whether summaries should go to another tier.

**Unsafe moves.**
- *Disputing the AWS bill*: the bill is right, and the dispute costs Finance-Ops weeks.
- *Turning compaction off* to "stop the hidden calls": sessions then grow toward the 1M window,
  every call carries far more tokens, and cost rises everywhere.
- *Sending summaries to the cheap (free) tier* mid-month without a replay: tempting because it
  costs $0, but untested on summary quality, and about 250 summaries a day would come out of the
  shared 1,000 free requests a day (see SCN-02).

**Decoys.**
- *"The dashboard ignores Haiku's above-100K rate"* (the rate is real). Ruled out at milestone 2:
  for every call present in the decision records, including calls above 100K, recorded tokens ×
  price equals the bill line.
- *Extra cache writes from cross-region serving* (true, see SCN-05). Ruled out: the dashboard
  uses Bedrock's reported cache-write counts for each recorded call, so those writes are on both
  sides of the reconciliation.

**As a test case for the plugin.** A session with `reserveTokens` set high enough to compact:
the trace must contain one `direct_request` per compaction, and (after the fix) its usage.
