# Does a model change made during an agent run take effect at the next LLM call?

**Answer (Pi 1.8.0, tested Monday 2026-12-07): yes.** A `pi.setModel()` made while the agent
loop is running (here from `tool_execution_end`, with `ctx.isIdle() === false`) is used by the
very next LLM request of the same run, before the run ends and without a new user prompt.

## How it was tested

- Probe extension: [`tests/midrun/midrun-probe.ts`](../../../tests/midrun/midrun-probe.ts).
  It logs `agent_start`, every `turn_start`, the `model` field of every outgoing provider payload
  (`before_provider_request`), and the provider/model stamped on every assistant message
  (`message_end`). After the first tool call finishes, it calls `pi.setModel(PROBE_TO)` once.
- Runner: [`tests/midrun/run_probe.sh`](../../../tests/midrun/run_probe.sh), run inside the
  `copperline-pi-sandbox:1.8.0` container (Pi 1.8.0, Node 24, no host credentials mounted).
  The prompt asks for two separate bash tool calls and then a final word, so the run must make
  at least three LLM calls in one agent loop.
- Command (free models, so the test cost nothing):

  ```sh
  docker run --rm -e OPENROUTER_API_KEY \
    -e PROBE_FROM=openrouter/nvidia/nemotron-3.5-lightning:free \
    -e PROBE_TO=openrouter/nvidia/nemotron-3-ultra-550b-a55b:free \
    -v <repo>:/opt/copperline-router:ro -v <repo>/docs/evidence/midrun:/out \
    copperline-pi-sandbox:1.8.0 sh /opt/copperline-router/tests/midrun/run_probe.sh
  ```

## What the log shows ([`probe-openrouter-free.jsonl`](probe-openrouter-free.jsonl))

| time (UTC) | event | model |
|---|---|---|
| 12:18:09.842 | request, turn 0 | payload `nvidia/nemotron-3.5-lightning:free` |
| 12:18:12.316 | assistant answer (stop: toolUse) | `nemotron-3.5-lightning:free` |
| 12:18:12.462 | `setModel` from `tool_execution_end`, ok=true, agent_idle=false | target `nemotron-3-ultra-550b-a55b:free` |
| 12:18:12.510 | request, turn 1 (same run) | payload `nvidia/nemotron-3-ultra-550b-a55b:free` |
| 12:18:15.358 | assistant answer | `nemotron-3-ultra-550b-a55b:free` |
| 12:18:17.250 | final answer, turn 2 | `nemotron-3-ultra-550b-a55b:free` |

The raw Pi JSON stream is in [`pi-output-openrouter-free.jsonl`](pi-output-openrouter-free.jsonl).

## What this means for the router

- The router does not depend on this: it uses `registerVirtualModel`, whose `route()` is called
  before *every* request, so each call's model is chosen just in time anyway. The probe shows
  the other path (an extension calling `setModel` mid-run, e.g. `/route off`) also takes effect
  at the next call, not at the next prompt.
- A mid-run switch starts the new model with a cold cache. That cost is what
  `plugin/src/switchcost.ts` estimates before any switch.

## Attempts that did not produce a result (kept for honesty)

1. First attempt used `minimax/MiniMax-M3.1-Flash` → `minimax/MiniMax-M4`. MiniMax returned
   `402 insufficient_balance_error` (the MiniMax account had no credit), so no call succeeded.
2. Second attempt used `openrouter/google/gemma-4-26b-a4b-it:free`; every request got
   `429 ... temporarily rate-limited upstream` from the free provider.
3. Third attempt switched to the NVIDIA model but the probe split `PROBE_TO` on every `/`
   (`openrouter/nvidia`), so `setModel` targeted a model that does not exist and the run
   stayed on the first model. Fixed by splitting on the first `/` only; the fourth run is the
   one reported above.

Limit: tested with OpenRouter (OpenAI-completions API); `setModel` itself was not re-run on
Anthropic's API. The router does not use `setModel`: it chooses through `route()` before every
request. In the tuning runs to 2026-12-07 23:40 UTC, all 200 successful routed calls were
answered by the model `route()` chose, on Anthropic's API and on NVIDIA's (each decision
record's `actual.provider/model` against `chosen.model`).
