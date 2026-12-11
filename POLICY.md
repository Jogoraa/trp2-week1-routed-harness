# The routing policy

The policy is [`policy/routing-policy.yaml`](policy/routing-policy.yaml). It is written to be
read by anyone at Copperline: each section says in plain words what it does, and the values sit
under the words. The plugin loads it at start-up, rejects a file that does not validate
(`plugin/src/policy.ts` `validatePolicy`), and writes the version and a hash of the file into
every trace (`plugin_loaded` in `events.jsonl`).

## What it decides, in order

The decision engine (rules or llm-judge) gives **advice**: a tier, an effort and a confidence. The
router asks it at the start of a task, at each new message from the engineer, whenever the cache
has gone cold, and every 10 calls (section 6); in between, the last choice stands unless a rule
below fires. The policy decides, in this order (`plugin/src/policy.ts` `decide`):

1. **A proposal.** On the first call, the engine's advice (if its confidence is at least 0.6;
   otherwise the strong tier). Later, in this priority: a **provider refusal** (section 9) moves
   the retry one tier up, and if the error text says the refusal lasts, that tier is avoided for
   the rest of the task; a **step up** (section 4) after 3 failed commands in a row, 2 failing test
   runs, 5 edits to one file or 10 calls without progress; a **step down** (section 5) 2 calls
   after tests pass or after 12 quiet calls with progress; else the engine's advice, if it is
   confident; else stay, lowering effort if the last 3 calls averaged over 60 s. Effort changes
   before the model does.
2. **Cost ceiling** (section 2): $2.50 per task. Once 80% of it is spent, the proposal becomes
   the cheapest tier. Spend counts the model calls, and from plugin 1.0.3 also the llm-judge's
   calls and sub-tasks. It is a soft ceiling: nothing stops a task at $2.50, and a floor wins
   over it.
3. **Refused tiers** a provider turned down for the rest of the task are skipped, upward.
4. **Floors** (section 3). Payments, auth, billing, ledger, secrets, crypto and credentials work
   runs on the strong tier at least; migrations on mid at least. A floor applies once a matching
   path appears in the task or in any tool call, and it stays for the task. Floors are applied
   after the engine and the ceiling, so nothing goes below them: not the engine, not the cost
   ceiling, not text in the task.
5. **No-switch rules** (section 6) can keep the current model: at least 4 calls between model
   switches and at most 3 per task; a down-switch on a warm cache must pay back its cache rebuild
   within 8 calls, estimated before switching and logged. They never block a move made by a
   floor, a provider refusal or (from plugin 1.0.3) the cost ceiling, nor (from plugin 1.0.5)
   any move off a model below the floor, whichever rule proposed it.
6. **The floor again**, on the final choice: a model the no-switch rules kept is raised to the
   floor's effort. Nothing changes the choice after this, so a floor binds the call that is sent.
   Up to plugin 1.0.4 a no-switch rule could keep a call below a floor that appeared on that
   call, when the engine or a step-up had already proposed the floor's tier (FAILURES.md F-15).

**Latency target: 60 seconds per model call** (`latency_target_per_call_seconds`). When no other
rule fires and the last 3 calls averaged more than 60 seconds, the router lowers effort by one
step and keeps the model, so the prompt cache stays valid. It never changes the model for speed,
and it does nothing at low effort. Unit test: "latency target" in `plugin/tests/router.test.ts`.
It has not fired in a real run. In the 798 routed tuning calls the median call took 3.1 s, the
90th percentile 7.2 s and the slowest 56.9 s. Time per task is mostly the agent's own work
(commands, tests), which this target does not cover.

Sub-tasks (section 7) start in a fresh context, which is a cold cache anyway. The engine's
advice on the spec sets their tier; with no confident advice they start on the cheap tier. The
rules engine always answers with confidence 0.65 or more on a task text, so in practice the
cheap default applies only when the llm-judge fails. The parent's floor carries over. Requests
outside the agent loop, such as compaction summaries, go to mid (section 8).

## Change log

Every change bumps `version`. Times are UTC (commit times).

| Version | When | Tiers (cheap / mid / strong) | Why |
|---|---|---|---|
| 1.0.0 | 2026-12-07 11:41 (`c2fa7ca`) | Claude Haiku 5.5 / MiniMax-M4 / Claude Sonnet 5.5 | First version, written before any tuning run. |
| 1.1.0 | 2026-12-07 14:25 (`2b93ba7`) | Nemotron 3 Ultra (OpenRouter `:free`) / Claude Haiku 5.5 / Claude Sonnet 5.5 | MiniMax refused for lack of balance (`402`), which Pi does not retry (FAILURES.md N-03). The cheapest tier became a free model, and section 9 (provider refusals) was added after OpenRouter's daily free quota refused a smoke run (F-01). |
| 1.2.0 | 2026-12-07 14:46 (`057f2d9`) | Nemotron 3 Ultra (OpenRouter `:free`) / Claude Haiku 5.5 on Bedrock / Claude Sonnet 5.5 on Bedrock | Planned move of the Claude tiers to Amazon Bedrock. No run ever used it: no AWS account could be opened. |
| 1.3.0 | 2026-12-07 18:06 (`0d9adfd`) | Nemotron 3 Ultra (OpenRouter `:free`) / Claude Haiku 5.5 / Claude Sonnet 5.5, both on Anthropic's API | Claude tiers on Anthropic's own API. Used by the cache check and the first config-A Harbor run (pinned, so the tiers did not matter there). |
| 1.4.0 | 2026-12-07 18:41 (`54710df`) | Nemotron 3 Ultra on **NVIDIA's API** (free, NVIDIA Developer Program) / Claude Haiku 5.5 / Claude Sonnet 5.5 | OpenRouter allows 50 free requests a day on our account, and one task takes 20–60 calls, so B, D and E could not run on it. Same model, different host. |
| 1.4.1 | 2026-12-07 23:05 | unchanged | No decision changes. The header now states the order the code applies (floors after the engine and the ceiling, which the old header put first) and when the engine is asked. Two keys the plugin never read were removed: `no_switch.stay_on_tool_followups` and `subtasks.max_turns` (a sub-task is limited by a 20-minute timeout instead). Found in a design review of the code against this file. |
| 1.5.0 | 2026-12-08 08:01 | unchanged | NVIDIA's rate-limit refusal (`429` with `"title":"Too Many Requests"`) now avoids the cheap tier for the rest of the task, like a daily quota (section 9). With 1.4.1, 3 of the 4 tuning tasks that stepped back down to the tier that had refused them were refused again (FAILURES.md F-12, SCN-04). Replayed over all 67 D and E tuning trials before going live: 15 decisions change in 4 trials, with 3 refused calls and 7 model switches fewer, and modelled cost +0.27%. The decision rule written before the replay was met (REPLAY.md sections 4 to 6). Anthropic's 429 does not match, so a refusal on mid still never bans mid. |

**Replay.** The policy header asks for each change to be replayed over past decision logs. Up
to 1.4.0 there were no routed decision logs from paid runs to replay: only smoke runs on free
models with a separate smoke policy (`tests/smoke/policy-free.yaml`), and pinned runs, which the
tiers do not affect. From 1.4.0 on, every change is replayed over the tuning runs' decision
records before it is used.

**What every version kept:** Claude Sonnet 5.5 is the strong tier and the pinned model
(configuration A). The values of the floors, ceiling, step and no-switch rules are unchanged since
1.0.0; only the models, section 9 and (1.4.1) the wording and two unused keys changed. Plugin
1.0.3 changed how the code applies the ceiling (see above and FAILURES.md F-11), not the policy.
