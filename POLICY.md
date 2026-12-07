# The routing policy

The policy is [`policy/routing-policy.yaml`](policy/routing-policy.yaml). It is written to be
read by anyone at Copperline: each section says in plain words what it does, and the values sit
under the words. The plugin loads it at start-up, rejects a file that does not validate
(`plugin/src/policy.ts` `validatePolicy`), and writes the version and a hash of the file into
every trace (`plugin_loaded` in `events.jsonl`).

## What it decides, in order

Before every model call the decision engine (rules or llm-judge) gives **advice**. The policy
decides, in this order:

1. **Floors** (section 3). Payments, auth, billing, ledger, secrets, crypto and credentials work
   runs on the strong tier at least. Migrations run on mid at least. A floor applies once a
   matching path appears in the task or in any tool call, and it stays for the task. Nothing can
   go below it: not the engine, not the cost ceiling, not text in the task.
2. **Cost ceiling** (section 2): $2.50 per task. At 80% of it the router stops stepping up and
   moves to the cheapest tier the floors allow.
3. **Step up / step down** (sections 4–5). Step up after 3 failed commands in a row, 2 failing
   test runs, 5 edits to one file, or 10 calls without progress. Step down 2 calls after tests
   pass, or after 12 quiet calls with progress. Effort changes before the model does.
4. **No-switch rules** (section 6):
   - at least 4 calls between model switches, and at most 3 per task;
   - a down-switch on a warm cache must pay back its cache rebuild within 8 calls, estimated
     before switching and logged;
   - engine advice below confidence 0.6 is ignored.
5. **Provider refusals** (section 9). When Pi retries a call the provider refused, the retry
   moves one tier up. If the error text says the refusal lasts, that tier is avoided for the rest
   of the task.

Sub-tasks start on the cheap tier by default (section 7), in a fresh context, which is a cold
cache anyway. Requests outside the agent loop, such as compaction summaries, go to mid
(section 8).

## Change log

Every change bumps `version`. Times are UTC (commit times).

| Version | When | Tiers (cheap / mid / strong) | Why |
|---|---|---|---|
| 1.0.0 | 2026-12-07 11:41 (`c2fa7ca`) | Claude Haiku 5.5 / MiniMax-M4 / Claude Sonnet 5.5 | First version, written before any tuning run. |
| 1.1.0 | 2026-12-07 14:25 (`2b93ba7`) | Nemotron 3 Ultra (OpenRouter `:free`) / Claude Haiku 5.5 / Claude Sonnet 5.5 | MiniMax refused for lack of balance (`402`), which Pi does not retry (FAILURES.md N-03). The cheapest tier became a free model, and section 9 (provider refusals) was added after OpenRouter's daily free quota refused a smoke run (F-01). |
| 1.2.0 | 2026-12-07 14:46 (`057f2d9`) | Nemotron 3 Ultra (OpenRouter `:free`) / Claude Haiku 5.5 on Bedrock / Claude Sonnet 5.5 on Bedrock | Planned move of the Claude tiers to Amazon Bedrock. No run ever used it: no AWS account could be opened. |
| 1.3.0 | 2026-12-07 18:06 (`0d9adfd`) | Nemotron 3 Ultra (OpenRouter `:free`) / Claude Haiku 5.5 / Claude Sonnet 5.5, both on Anthropic's API | Claude tiers on Anthropic's own API. Used by the cache check and the first config-A Harbor run (pinned, so the tiers did not matter there). |
| 1.4.0 | 2026-12-07 (this commit) | Nemotron 3 Ultra on **NVIDIA's API** (free, NVIDIA Developer Program) / Claude Haiku 5.5 / Claude Sonnet 5.5 | OpenRouter allows 50 free requests a day on our account, and one task takes 20–60 calls, so B, D and E could not run on it. Same model, different host. |

**Replay.** The policy header asks for each change to be replayed over past decision logs. Up
to 1.4.0 there were no routed decision logs from paid runs to replay: only smoke runs on free
models with a separate smoke policy (`tests/smoke/policy-free.yaml`), and pinned runs, which the
tiers do not affect. From 1.4.0 on, every change is replayed over the tuning runs' decision
records before it is used.

**What every version kept:** Claude Sonnet 5.5 is the strong tier and the pinned model
(configuration A). The floors, ceiling, step and no-switch rules are unchanged since 1.0.0;
only the models and section 9 changed.
