# Sub-task routing, live (2026-12-07 23:45–23:51 UTC)

Level 2 of the router is the `delegate` tool. The agent hands a written spec to a fresh Pi
process, and the policy picks that process's model. Two live runs in the sandbox image used:

- the live policy (1.4.1) and its real tiers;
- plugin 1.0.4 and the rules engine;
- keys passed into the container only.

```
CASE=plain|billing ENGINE=rules  tests/subtask/run_subtask_demo.sh   (inside copperline-pi-sandbox:1.8.0)
```

Each task asks the agent to delegate the regression test, then fix the bug itself. Each folder
holds:

- the task;
- Pi's JSON output and stderr;
- the decision records (`trace/decisions.jsonl`, with one `level: "subtask"` record);
- the receipt and `route.txt`;
- the final diff and the test result.

| Case | Parent's calls | Sub-task decision | Sub-task run | Tests | Cost |
|---|---|---|---|---|---|
| `plain-rules`: `textutil/words.py` | 5 calls on Haiku 5.5, medium (`initial:engine`, score 1) | `subtask:engine`: the rules engine scored the spec 2 (3 files named; "regression"), so mid, and low effort because the score is under 3 | Child Pi on Haiku 5.5 at low effort, `--no-extensions`: 2 calls, 1 tool call, wrote `tests/test_words.py` with the two cases, $0.0007 | pass | $0.0021 |
| `billing-rules`: `billing/invoice.py` | 4 calls on Sonnet 5.5, medium: the engine said mid, and the floor `payments-auth-secrets` raised it (`initial:engine+floor:payments-auth-secrets`) | `subtask:engine+floor:payments-auth-secrets`: the engine said mid again, and the parent's floor kept the sub-task on strong/medium | Child Pi on Sonnet 5.5: 3 calls, 2 tool calls, wrote `tests/test_invoice.py`, $0.0115 | pass | $0.0336 |

What this shows:

- **The second level of routing works end to end.**
  - The policy decides the child's model from the spec alone, and the child really runs on it.
    Each sub-task record's `actual.model` is the chosen model.
  - The child's cost is added to the parent's receipt and to the spend the cost ceiling counts.
- **A floor seen by the parent holds in its sub-tasks**, even though the sub-task's own text
  would not have triggered it.

Limits:

- These are two small tasks in the sandbox, not graded SWE-rebench runs. No agent in the tuning
  runs has called `delegate` so far.
- Both children ran on the parent's model, so neither run shows a sub-task on a different tier
  from its parent.
