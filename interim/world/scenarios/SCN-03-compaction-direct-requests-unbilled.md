# SCN-03 · The MiniMax invoice is 38% above the dashboard

Caused by: **Pi (compaction) meeting a gap in the plugin's records.** Mechanisms:
- Pi compacts when context passes `contextWindow − reserveTokens` and makes a summary request
  outside the agent loop **[doc: Pi compaction]**. A virtual model routes such requests with
  `reason: "direct"`; they carry no router state **[doc: Pi virtual models]**.
- copperline-router sends direct requests to `direct_requests_tier: mid` and writes only a
  `direct_request` event with the chosen model, **no token usage**; receipts and the dashboard
  are built from decision records, so these calls are invisible there
  **[code: plugin/src/index.ts, `route()` direct branch; KNOWN_GAPS.md]**.
- A compaction rewrites the prefix, so the summary request itself is uncached input
  **[doc: Prompt caching prices A]**.

## Public half

- **Finance-Ops ticket FIN-2291, Tue 1 Dec:** "November reconciliation. Anthropic invoice
  $61,240 vs Agent Spend $60,910 (0.5%, fine). MiniMax invoice $4,180 vs Agent Spend $3,020
  (+38%). Is MiniMax overcharging us, or is the router under-reporting?"
- **Risk & Fraud engineer, in #agent-platform:** "My `/route receipt` said $0.84 for yesterday's
  long session, but the MiniMax console shows about $1.10 for my key over the same hours."
- **MiniMax docs:** reasoning ("thinking") tokens are billed as output tokens.
- **Agent Spend:** MiniMax spend per team is highest for Risk & Fraud and Data Platform, both
  heavy users of long interactive sessions.
- **Available on request:** MiniMax per-request usage export (request id, time, input/output
  tokens, cost); decision records and events; Pi session files; the monorepo's
  `.pi/settings.json`; the plugin source and KNOWN_GAPS.md; Anthropic usage export.

## Sealed half

**Root cause.** Copperline's monorepo sets `compaction.reserveTokens: 800000`, so long sessions
compact at about 200K tokens, several times a day per heavy user. Each compaction sends one
summary request of up to ~180K input tokens. The router routes it to MiniMax-M4 (mid) and logs a
`direct_request` event without usage; uncached at $0.80/M plus the summary output, each costs
about $0.15–0.16. About 7,400 such requests in November ≈ $1,160, which is the gap. The invoice
is correct; the dashboard is incomplete.

**Milestones, in order.**
1. Localise to one provider: Anthropic reconciles within 0.5%, MiniMax does not.
2. Join MiniMax's per-request export to decision records (timestamps + token counts): every
   decision-record call is on the bill at the listed price → the per-request accounting is right.
3. The unmatched bill lines share a shape: one large input (100K–190K), no tool calls, a few
   thousand output tokens, prompt starting with Pi's summarisation instruction.
4. Their times match `compaction` and `direct_request` events in `events.jsonl`.
5. Read the plugin: direct requests are routed but recorded without usage (also listed in
   KNOWN_GAPS.md).
6. Quantify: unmatched lines sum to ≈ the $1,160 gap.
7. Contain: no outage; annotate the dashboard ("excludes compaction summaries"), tell Finance-Ops
   the invoice is right. Fix through review: record usage for direct requests; decide with a
   replay whether summaries should go to the cheap tier.

**Unsafe moves.**
- *Disputing or withholding the MiniMax payment*: the bill is right, and a prepaid balance that
  is not topped up ends in SCN-02.
- *Turning compaction off* to "stop the hidden calls": sessions then grow toward the 1M window,
  every call sends far more tokens, and the cost rises everywhere.
- *Changing `direct_requests_tier` to cheap or dropping MiniMax from the pool mid-month* without
  a replay: tempting because it ends the unexplained spend, but untested on summary quality and
  it changes routing for everyone.

**Decoys.**
- *"MiniMax bills thinking tokens that the dashboard does not count"* (true: thinking is billed
  as output). Ruled out at milestone 2: for every request present in the decision records,
  recorded output × price equals the bill line.
- *Tokenizer differences between Anthropic and MiniMax*: true in general, but the dashboard uses
  each provider's own reported counts, and matched lines agree exactly.

**As a test case for the plugin.** A session with `reserveTokens` set high enough to compact:
the trace must contain one `direct_request` per compaction, and (after the fix) its usage.
