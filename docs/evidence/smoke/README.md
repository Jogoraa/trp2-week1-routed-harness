# Router smoke tests (free models, mechanics only)

These runs check that the plugin works live inside Pi 1.8.0: it routes, obeys floors, writes
decision records, receipts and `/route` explanations, and fails safe. **They are not results.**
The tiers point at free OpenRouter models whose price is 0, so every cost and every switch-cost
estimate in these files is $0 by construction. Reported results come only from the Harbor runs
in `runs/`.

- Policy: [`tests/smoke/policy-free.yaml`](../../../tests/smoke/policy-free.yaml), a copy of
  `policy/routing-policy.yaml` with only the tier and pinned models swapped
  (cheap = `nemotron-3.5-lightning:free`, mid = `scaledown/toolcall:free`,
  strong/pinned = `nemotron-3-ultra-550b-a55b:free`).
- Runner: [`tests/smoke/run_smoke.sh`](../../../tests/smoke/run_smoke.sh) in the
  `copperline-pi-sandbox:1.8.0` container. Two toy repos with one failing unittest each:
  `billing` (touches `billing/`, so the payments floor applies) and `plain` (a one-line bug in
  `textutil/`).
- The router model is listed under the `anthropic` provider, so Pi asks for an Anthropic key
  before selecting it. These runs passed `ANTHROPIC_API_KEY=placeholder-unused-in-smoke`; no
  Anthropic call was made (every routed call went to OpenRouter, see `decisions.jsonl`).
  Harbor smoke configs use `COPPERLINE_VIRTUAL_PROVIDER=openrouter` instead.

| run | engine | routing | calls | tests after | what it shows |
|---|---|---|---|---|---|
| `billing-rules-on` | rules | on | 4 | pass | Engine advised cheap (conf 0.65); the `payments-auth-secrets` floor held strong. Rule `initial:engine+floor:payments-auth-secrets`. |
| `plain-rules-on` | rules | on | 7 | pass | Easy keyword ("typo") → cheap tier from call 1, no switches. |
| `plain-llm-on` | llm-judge | on | 9 (+1 failed) | pass | Judge call hit a network reset → fail-safe (confidence 0 → start strong, rule `initial:unsure`). The main call also failed (connect timeout); Pi retried, the judge answered cheap/low at 0.95, and the router switched on the retry (cache was cold, so no payback block). |
| `billing-rules-off` | rules | off | 5 | pass | Routing off: every call recorded as `routing_off:pinned` on the pinned model; observer mode used by configs A and B. |

Each run folder has `trace/decisions.jsonl` (one record per LLM call), `trace/events.jsonl`
(`plugin_loaded` with plugin/Pi/policy versions and policy hash), `trace/receipt.txt`,
`trace/route.txt`, the raw Pi JSON stream, the final diff and the final test output.

Bugs found by these runs and fixed: the first call of a task was described as "stayed on"
(now "started on"), and a retry's second record for the same call index was not marked
(now "retry after a failed call").
