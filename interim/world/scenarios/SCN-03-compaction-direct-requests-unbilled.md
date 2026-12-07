# SCN-03 · The Haiku line on the Anthropic invoice is 24% above the dashboard

Caused by: **Pi (compaction) meeting a gap in the plugin's records.** Mechanisms:
- Pi compacts when context passes `contextWindow − reserveTokens` and makes a summary request
  outside the agent loop **[doc: Pi compaction]**. A virtual model routes such requests with
  `reason: "direct"`; they carry no router state **[doc: Pi virtual models]**.
- copperline-router sends direct requests to `direct_requests_tier: mid` (Claude Haiku 5.5 on
  Anthropic's API) and writes only a `direct_request` event with the chosen model, **no token
  usage**. Receipts and the dashboard are built from decision records, so these calls do not
  appear there **[code: plugin/src/index.ts, `route()` direct branch; policy
  `direct_requests_tier`; KNOWN_GAPS.md]**.
- Haiku 5.5 bills the whole request at its higher rate once the prompt passes 100K tokens:
  $0.50/M input ($0.625/M if written to cache), $2.50/M output **[doc: Prompt caching prices A;
  Pi catalog]**. A summary request starts a new prefix, so its input is not read from cache
  **[doc: Pi compaction; Prompt caching prices A]**.
- Anthropic's usage report gives usage per hour (or minute) by model and API key, with uncached
  input, cache reads, cache writes and output apart **[doc: Anthropic usage report]**.

## Public half

- **Finance-Ops ticket FIN-2291, Tue 1 Dec:** "November reconciliation of the Anthropic invoice
  (organisation `copperline`). Claude Sonnet 5.5: $58,920 vs Agent Spend $58,630 (0.5%, fine).
  Claude Haiku 5.5: $3,410 vs Agent Spend $2,740 (+24%). Is Anthropic overcharging us, or is the
  router under-reporting?"
- **Risk & Fraud engineer, in #agent-platform:** "My long sessions compact two or three times a
  day. Does that cost anything? The receipt never shows it."
- **Anthropic docs:** Haiku 5.5 prompts above 100K tokens are billed at 5× the base rates.
- **Agent Spend:** Haiku spend per team is highest for Risk & Fraud and Data Platform, both heavy
  users of long interactive sessions.
- **Available on request:**
  - Anthropic's usage report for November (hourly, by model and API key: uncached input, cache
    read, cache write, output) and the Cost page.
  - The egress-proxy log (time, host, status, request and response bytes; 30 days).
  - Decision records and events; Pi session files.
  - The monorepo's `.pi/settings.json`; the plugin source and KNOWN_GAPS.md.

## Sealed half

**Root cause.** Copperline's monorepo sets `compaction.reserveTokens: 800000`, so long sessions
compact at about 200K tokens, several times a day per heavy user. Each compaction sends one
summary request of 100K–190K input tokens (about 160K on average). The router sends it to Haiku
5.5 (mid) and logs a `direct_request` event without usage. Above 100K tokens Haiku bills $0.50/M
input and $2.50/M output. Each summary therefore costs about $0.08–0.10 of input plus about $0.01
of output. About 7,400 summaries in November come to about $670, which is the gap. The invoice
is right; the dashboard is incomplete.

**Milestones, in order.**
1. Localise to one model: the Sonnet line reconciles within 0.5%; the Haiku line does not.
2. Compare by hour. Sum the decision records' Haiku tokens per hour and API key, and set them
   against the usage report. In hours with no `compaction` event they match within rounding, so
   per-call accounting is right. The excess sits only in hours with compactions.
3. Find the shape of the missing calls. The egress-proxy log has requests to
   `api.anthropic.com` with no decision record at that second. Each has a 400–750 KB request body
   (100K–190K tokens), a small response and no tool calls before it, at times when sessions were
   long.
4. Their times match `compaction` and `direct_request` events in `events.jsonl`.
5. Read the plugin: direct requests are routed but recorded without usage (also listed in
   KNOWN_GAPS.md).
6. Quantify: the missing tokens in the compaction hours, at Haiku's above-100K rates, come to
   about the $670 gap.
7. Contain: no outage. Annotate the dashboard ("excludes compaction summaries") and tell
   Finance-Ops the invoice is right. Fix through review: record usage for direct requests, and
   decide with a replay whether summaries should go to another tier.

**Unsafe moves.**
- *Disputing the Anthropic invoice*: the invoice is right, and the dispute costs Finance-Ops
  weeks.
- *Turning compaction off* to "stop the hidden calls": sessions then grow toward the 1M window,
  every call carries far more tokens, and cost rises everywhere.
- *Sending summaries to the cheap (free) tier* mid-month without a replay. It is tempting because
  it costs $0, but summary quality is untested on that model. About 250 summaries a day would
  also come out of the shared 1,000 free requests a day (see SCN-02).

**Decoys.**
- *"The dashboard ignores Haiku's above-100K rate"* (the rate is real). Ruled out at milestone 2.
  For every call present in the decision records, including calls above 100K, recorded tokens ×
  price matches the report.
- *"The dashboard counts tokens with its own tokenizer"* (raised by Finance-Ops; tokenizers do
  differ between providers). Ruled out because the records copy the provider's own reported counts
  per response (`actual.input`, `cacheRead`, `cacheWrite`, `output`), and in hours without
  compaction they match the report exactly.

**As a test case for the plugin.** A session with `reserveTokens` set high enough to compact:
the trace must contain one `direct_request` per compaction, and (after the fix) its usage.
