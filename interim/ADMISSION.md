# Admission results

**Status, 2026-12-08 08:24 UTC: not run yet.** No scenario has been through Sim Hours Admission.

## Why not yet

- In Sim Hours, Import & check loads a world and its scenarios. Admission is the automatic check
  that follows, and a baseline agent plays the admitted scenarios.
- Sim Hours is reached from a tenx assignment: you press "Start simulation", and Sim Hours opens
  signed in as you.
- When we checked on 2026-12-08 at about 08:00 UTC, tenx had no Week 1 assignment for this
  account:
  - the Assignments page for week 1 is empty;
  - the module "TRP2 Week 1: The Routed Harness" shows "No assignments available for this module".
- So there was no way to open the Author page, the authoring skill, or Import & check.

## What happens when it opens

1. Put `interim/world/WORLD.md` and the five scenario files into the platform's format with the
   authoring skill on the Author page. Keep the content; change only the form.
2. Load them with Import & check. Fix whatever it rejects and load again.
3. Replace the files in `interim/world/` with the files as loaded.
4. Record each scenario's Admission result below, with the checker's own words. Two kinds of
   change are listed under the result:
   - any change made to pass;
   - any scenario that did not pass.

| Scenario | Admission result | Checker's message | Changes made to pass |
|---|---|---|---|
| SCN-01 A payments fix made on the cheapest model | not run | - | - |
| SCN-02 Sub-tasks fail every afternoon and the Claude bill creeps up | not run | - | - |
| SCN-03 The Haiku line on the invoice is 24% above the dashboard | not run | - | - |
| SCN-04 Routing makes Risk & Fraud's long sessions dearer than pinned | not run | - | - |
| SCN-05 CI says the router beats pinned Sonnet, at a tenth of the cost | not run | - | - |

## Our own check against the brief (this is not the Admission result)

Counted from the files on 2026-12-08. The brief asks for:

- at least three scenarios;
- at least one caused inside the plugin, and at least one caused by Pi or a provider;
- for each scenario: the mechanism named and cited, a public half, and a sealed half with a root
  cause, ordered milestones, unsafe moves and at least one decoy.

| Scenario | Caused by | Public half | Root cause | Milestones | Unsafe moves | Decoys | Rests on our own observation |
|---|---|---|---|---|---|---|---|
| SCN-01 | the plugin (floor list) | yes | yes | 8 | 5 | 2 | yes: FAILURES.md F-13 (`tokens/` unfloored in a ledger SDK) |
| SCN-02 | a provider (OpenRouter's daily free quota), plus a plugin gap (sub-tasks have no fallback) | yes | yes | 8 | 6 | 2 | yes: `docs/evidence/free-quota-live/` (counter 54/50, refusal text) |
| SCN-03 | Pi (compaction), plus a plugin gap (direct requests logged without usage) | yes | yes | 7 | 3 | 2 | no: documented, and the gap is in our code (KNOWN_GAPS.md) |
| SCN-04 | the plugin (step-down and payback check) | yes | yes | 7 | 3 | 2 | yes: FAILURES.md F-12 (4 down-up cycles; the trigger in our runs was a refusal) |
| SCN-05 | a provider (Anthropic's monthly spend cap) | yes | yes | 8 | 5 | 3 | partly: Pi's retry verdict on the documented texts, `docs/evidence/pi-behaviour/` |

Every `[doc: …]` alias in the world and scenario files is listed in `interim/SOURCES.md`. Every
`[observed: …]` and `[code: …]` path exists in this repository. Both were checked by a script
on 2026-12-08.
