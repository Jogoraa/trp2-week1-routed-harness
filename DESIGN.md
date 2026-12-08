# Design

copperline-router 1.0.4, policy 1.5.0, Pi 1.8.0. Code paths without a folder are in `plugin/src/`.

## 1. Engines and the policy

An engine suggests; the policy decides. Every engine implements `DecisionEngine.suggest(EngineInput) → EngineAdvice` (`types.ts:92-116`): from the task text, session features, current choice and request reason it returns a tier (cheap, mid, strong), an effort, a confidence (0–1) and a rationale.

- **rules** uses no LLM. It scores the task text at confidence 0.65–0.75 and, mid-session without new evidence, answers at 0.5 (`engines/rules.ts:6-55`).
- **llm-judge** asks Claude Haiku 5.5 for JSON (`engines/llm.ts:21-36`); an error returns confidence 0 (`engines/llm.ts:88-95`).

`COPPERLINE_ENGINE` picks the engine at start-up (`index.ts:70-71`, `index.ts:122-134`); D sets `rules`, E `llm` (`harbor_adapter/run_config.py:45-48`). An unknown name runs, and is recorded as, `rules`. The policy file is the same for both; `plugin_loaded` records its hash and the engine (`index.ts:373-378`).

`decide()` (`policy.ts:168-327`) proposes, then constrains, in this order:

1. Proposal (`policy.ts:190-255`): a provider refusal moves one tier up; else a step-up or step-down signal; else advice that is error-free at confidence 0.6 or more (`policy.ts:170-171`); else stay, at lower effort if calls average over 60 s. The first call takes the advice, else strong.
2. Cost ceiling: past 80% of $2.50, counting judge and sub-task spend, the cheap tier (`policy.ts:257-265`, `index.ts:267`).
3. Tiers a provider refused are skipped upward (`policy.ts:267-278`).
4. Floors: once a floor path appears in the task text or a tool call, tier and effort stay at or above the floor (`policy.ts:174-182`, `policy.ts:280-291`).
5. No-switch rules: at most 3 model changes, 4 calls apart; a warm down-switch must pay back within 8 calls. Floor, refusal and ceiling moves are exempt (`policy.ts:294-315`).

Advice names a tier, never a model (`engines/llm.ts:64`). The engine is asked on the first call, on each user message, when the cache is cold and every 10 calls (`index.ts:282-287`). An injection test held the floor in 40 of 40 floored decisions across both engines (`eval/injection/README-table.md`).

## 2. Levels of routing

| Level | What the model receives | Cost |
|---|---|---|
| Between calls: `route()`, before each request (`index.ts:242-304`) | Pi's own prompt, tools and history; the plugin sets only the model and effort (`index.ts:302`) | Engine: rules $0, llm-judge one Haiku call. A model change rebuilds the cache |
| Sub-task: the `delegate` tool (`index.ts:445-522`) | A written spec (`subtask.ts:20-33`) plus Pi's own prompt and tools; no parent history. The child runs with `--no-extensions`, so without the router (`subtask.ts:71-74`) | A cold cache. Engine advice on the spec, else cheap; the parent's floor holds (`policy.ts:212-216`, `index.ts:485`). One record (`index.ts:495-514`) |
| Direct, e.g. a compaction summary (`index.ts:256-262`) | Whatever Pi sends | One mid-tier call, logged without usage |

No graded run has called `delegate` yet. Two live sandbox runs did (`docs/evidence/subtask/`): the child ran on the tier the policy chose from the spec, and a parent's payments floor held in its sub-task.

## 3. The switch-cost model

Before each routed call, `estimateSwitch()` (`switchcost.ts:49-98`) prices it. P is the prompt size the provider reported last call, N the tokens added since (last output plus new messages at characters ÷ 4), O the mean output of the last five calls (`features.ts:186-213`).

- stay, warm: P × read + N × write + O × output; cold: (P + N) × write + O × output
- switch: K × read + (P + N − K) × write + O × output, at the target's prices. K is the prompt of the target's own last successful call if that is within its cache lifetime, else 0; compaction clears it (`switchcost.ts:72-74`, `index.ts:83-91`, `index.ts:347-349`)
- payback: switch premium ÷ saving per later warm call (`switchcost.ts:71-82`)

The cache is cold on the first call, after a compaction, after idling beyond the cache lifetime (Pi's catalog, else 300 s, `prices.ts:73`), or on an effort change for a model Pi does not mark as taking per-message effort (`switchcost.ts:57-61`). Write is the cache-write price where the provider bills one (`prices.ts:71-103`). Each record logs the estimate, the other tiers' costs and the check against the provider's tokens (`index.ts:196-208`, `index.ts:342-353`). For a Claude model that stays, they agree within a few tokens (`runs/tuning-D-harumiweb__exstruct-113` call 11).

Worked example, Sonnet 5.5 to Haiku 5.5 with K = 0, per million tokens: Sonnet $2 in, $10 out, $0.10 read, $2.50 write; Haiku $0.10, $0.50, $0.01, $0.125, or $0.50, $2.50, $0.05, $0.625 when the request exceeds 100K tokens (`prices.ts:39-47`).

| P / N / O | Cache | Stay | Switch | Payback | Policy |
|---|---|---|---|---|---|
| 60,000 / 1,000 / 500 | warm | $0.0135 | $0.0079 | at once | allowed |
| 60,000 / 1,000 / 500 | cold | $0.1575 | $0.0079 | at once | allowed |
| 120,000 / 1,000 / 500 | warm | $0.0195 | $0.0769 | 5 calls | allowed |
| 200,000 / 200 / 200 | warm | $0.0225 | $0.1256 | 9 calls | blocked (> 8) |

When a switch pays: below 100K tokens, Sonnet to Haiku pays at once even on a warm cache, because Haiku's write price is only 1.25 times Sonnet's read price and its new tokens and output cost a twentieth. Above 100K, Haiku's higher rate covers the whole request and the payback rule starts to block. A cold cache makes staying the dear option. A return to a model whose cache is still warm costs less than the table shows. A move to the free NVIDIA tier pays at once. A move up never pays back in money; step-ups are exempt from the payback rule (`policy.ts:306`).

## 4. What a switch loses

- **Thinking.** Pi drops thinking blocks made by another model, keeps its answers as text, strips thought signatures and renames tool-call IDs (`@earendil-works/pi-ai` 1.8.0, `dist/api/transform-messages.js:87-123`). The check is per message, so a return to a model restores its thinking.
- **The cache**, less any K the new model still holds (section 3).
- **Format.** Claude gets Anthropic Messages, Nemotron OpenAI-style completions; they count tokens differently.

A retry that is not a provider refusal keeps the model (`policy.ts:227-230`); step-ups and step-downs change effort before the model (`policy.ts:112-129`).

## 5. Compaction

A compaction rewrites the prefix, so the next call misses every model's cache. The plugin leaves compaction to Pi, logs a `compaction` event (`treated_as: "cache reset"`) and clears K (`index.ts:356-360`). The next estimate is cold (`switchcost.ts:59`), so the engine is asked and the payback rule cannot block a down-switch (`policy.ts:306`). With routing on, the summary is a direct mid-tier request, sent without cache writes (Pi `docs/compaction.md:23`). Limit: P stays the pre-compaction size. No run in `runs/` has compacted.

## 6. Mid-run model change

Finding for Pi 1.8.0: `pi.setModel()` called while the agent loop runs takes effect at the next LLM call of the same run (`docs/evidence/midrun/README.md`). A probe extension (`tests/midrun/midrun-probe.ts`, run in the sandbox container by `tests/midrun/run_probe.sh`) calls it from `tool_execution_end` and logs the model of every payload and answer. On two free OpenRouter models, the turn after `setModel` (48 ms later) went to and was answered by the new model.

All 200 successful routed calls in `runs/` by 2026-12-07 23:40 UTC were answered by the model `route()` chose.
