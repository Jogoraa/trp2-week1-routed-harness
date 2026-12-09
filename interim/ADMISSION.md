# Admission results

**Status, 2026-12-08 about 15:59 UTC: 3 of 3 scenarios admitted, in their corrected versions.**
Project "Week 1 Interim: A World Where Routing Fails" in Sim Hours (assignment
`affffb83-53dd-4ce0-b6fb-3ee1252be91c`, due 2026-12-09 20:00 UTC).

**Attempt 1, submitted 2026-12-08 15:18:53 UTC** (not late; submission
`f37f5ccb-6d8e-4bb6-a68a-3a0703af5ce7`), with the earlier versions: copperline-settlement-floor
1.0.1, copperline-subtasks-429 1.1.0, copperline-haiku-undercount 1.0.0. The AI grader gave it
**52**:
- Realism 46.67 (weight 58): settlement-floor 20, subtasks-429 60, haiku-undercount 60. The
  grader's reason for each: the evidence cites no current-practice documents for the tools named.
- Sealed half 60 for each (weight 42): solvable, with milestones, unsafe moves and decoys, but
  the reference solution is one step, the trail is nearly linear and there were no play signals.

**Attempt 2, submitted 2026-12-08 16:10:19 UTC** (the last attempt, not late; submission
`80219afa-a873-4617-96e2-fadacf28a058`), with the corrected versions in the table below. The AI
grader graded it twice.

*First grade, 2026-12-08 16:11:58 UTC: **60**.*
- Realism 60 for each scenario (settlement-floor rose from 20). The feedback still says the
  evidence cites no current-practice support and gives no log contents, metric values or
  timings, although each scenario now has the cited wiki page. Our reading, not confirmed: the
  grader sees a summary of each scenario rather than the evidence lines.
- Sealed half 60 for each, unchanged. We did not change the sealed halves: the reference
  solutions are still one step with two milestones. Neither attempt had player runs, so the
  grader had no play signals.
- New in the feedback: copperline-haiku-undercount gives the gap as "about a quarter more" on
  the console (public half) and "about a fifth below" in Agent Spend (sealed half). Both are
  right for 1,080 against 875 (23% more, 19% fewer), but the grader read them as conflicting.

*Re-grade, 2026-12-09 10:23:59 UTC:* **52** (grade version 2, which replaces the 60). The
submission and its scenarios did not change, and the platform gives no reason for the re-grade.
- Realism 46.67 again: settlement-floor back to 20, subtasks-429 60, haiku-undercount 60. The
  feedback: nothing external corroborates Copperline's components, routing mechanism, tier
  details or timings, and the cited sources are adjacent rather than confirming.
- Sealed half 60 for each, unchanged: two milestones, a one-step fix, and no player play
  signals.
- The quarter/fifth point is no longer in the feedback.

No attempts are left. Sim Hours shows **52** as the project's grade (checked 2026-12-09 about
15:30 UTC).

The project checklist, as the platform returned it at about 15:59 UTC:

| Check | Platform's detail | OK |
|---|---|---|
| `world.compiles` | the newest version compiles | yes |
| `world.in_domain` | in software | yes |
| `world.has_observability` | observed through agent-spend, receipts | yes |
| `world.min_components` | 14 of 6 components | yes |
| `scenarios.min_admitted` | 3 of 3 admitted | yes |
| `scenarios.sealed_complete` | 3 sealed halves complete | yes |

World: `software/copperline-agent-platform` 1.1.0, hash
`sha256:2248ed7b407b4b18a384613a68905359a210bbf03243804ed8eaf7c170baae6c`. Files as loaded:
`interim/world/world.yaml` and `interim/world/simhours/<scenario>/scenario.yaml` (public halves
only; the sealed halves and rubrics are on the platform, not in this repository).

## Per scenario

Admission runs six checks in memory: schema and lints, the sealed oracle solves it 5 times,
no drift when nobody acts, the baseline agents fail, browser and headless scores match, no
sealed string in any tool result.

| Scenario (version) | Design | Hash | Admission | Passed on | Platform's message | Changes made to pass |
|---|---|---|---|---|---|---|
| `copperline-settlement-floor` (1.0.2) | SCN-01 | `sha256:d47af3aafb6bb01a2e45913ac03b68637c6fdbdf98e610af8fb782bc4fc48eaa` | admitted | 2026-12-08 | none | 1.0.1: the fault is injected after the layout beat, not at t=0 (below). 1.0.2: text fixes and a cited wiki page (below) |
| `copperline-subtasks-429` (1.1.1) | SCN-02 | `sha256:8ad98f5fbd9e7bca1b400f6169354e97e74c49aa32122234c57928dac07bd526` | admitted | 2026-12-08 | none | 1.1.0: run shortened from 6 to 3 virtual hours; world volumes lowered (below). 1.1.1: text fixes and a cited wiki page |
| `copperline-haiku-undercount` (1.0.1) | SCN-03 | `sha256:2969903e7feb481944916f174488715b894579dbda5e8f1afca9088d7aed6d80` | admitted | 2026-12-08 | none | 1.0.0: volume figures rescaled to world 1.1.0 before the first check. 1.0.1: text fixes and a cited wiki page |

The versions in attempt 1, all admitted on 2026-12-08: copperline-settlement-floor 1.0.1
(`sha256:1adb12954d1795aa0cf22cb89e4bc0321981f478ee94fd90d9a40278a1053ca9`),
copperline-subtasks-429 1.1.0
(`sha256:7d0110a82956f6f84170659cd1d4a510d23f42e19f2c02172479153fe5753247`) and
copperline-haiku-undercount 1.0.0
(`sha256:c4f3452cbbd5bf42a355a60de8b4fffdae23d505255599fac3ab13f8b4a48b49`).

SCN-04 and SCN-05 were not loaded. The project needs three admitted scenarios; they stay as
design text in `interim/world/scenarios/`.

## What failed and what we changed

**`copperline-settlement-floor` 1.0.0 failed** (hash `sha256:ded681e4e5313a908f8aa0e98c12a475c0cb3d99745d64c910087deb565cabba`).
The platform's reasons, verbatim:

| Check | Code | Summary |
|---|---|---|
| `oracle_5x` | `symptom_not_observed` | the fix checks already pass when the solver is paged |
| `noop_no_drift` | `symptom_resolves_itself` | the incident repairs itself if nobody acts |

- **Our reading:** the fault that pins the router's schema reader was injected at t=0, the same
  instant as the beat that sets up the reader. It never took hold: the router followed layout v4
  when repo-index released it, so the fix check (`reader_schema_current`, at least v4) already
  passed when the solver was paged.
- **Change (1.0.1):** the fault is injected after that beat (`inject_at: {after_beat:
  b-a-layout}`); nothing else changed. 1.0.1 was admitted on its first check.

**`copperline-subtasks-429`.**
- **The problem:** the first checks on 2026-12-08 returned the gateway's
  `504 Gateway Time-out` after 60 s, and the scenario stayed "not checked".
- **What we changed:**
  - cut the run from 6 virtual hours (09:00–15:00) to 3 (11:00–14:00);
  - lowered the world's volumes in 1.1.0 (interim/world/WORLD.md §8).
- **Result:** version 1.1.0 is admitted.
- **What we cannot tell:** whether the changes were needed. The checks kept running after the
  504 and stored their results later. That is also how the 1.0.0 failure of
  `copperline-settlement-floor` reached the project page.

**Timeouts.** Each per-scenario check whose reply we saw returned the 504 after about 60 s,
including the check of `copperline-haiku-undercount`, which was admitted. The results appeared on
the project page a few minutes later. We reported the 504 to the support group the same day.
The checks of the corrected versions (about 15:52–15:59 UTC) answered within 22–58 s, with no
504.

## Text errors in the attempt-1 versions, fixed in the loaded versions

We reread the three loaded scenarios on 2026-12-08. None of these errors changes a fault, a
fix check or a milestone. The corrected versions are copperline-settlement-floor 1.0.2,
copperline-subtasks-429 1.1.1 and copperline-haiku-undercount 1.0.1. Each passed all six checks
in the platform's in-memory checker on 2026-12-08, then the project's own admission. Before
that, the checker had answered "an admission is already running" for about 25 minutes, which is
why attempt 1 has the older versions.

Each corrected version also adds one public evidence item: a page of Copperline's Developer
Tooling wiki (an in-world page) that cites the documents behind the scenario's mechanism. This
answers attempt 1's realism feedback. The sources are listed in `interim/SOURCES.md`, section
"The three scenarios loaded in Sim Hours". The sealed halves did not change. In
copperline-subtasks-429 the rubric's oracle now also reads `ev-jobs-dead` (below).

The errors, by the version that had them:

- `copperline-subtasks-429` 1.1.0:
  - The brief's deadline (14:30) falls after the run ends (14:00).
  - Tomás's card, the release message and the rollback action name router 1.3.1 and 1.3.0. The
    world's router is 1.0.0, so the release should be 1.0.1.
  - Noor's card says she checked the key page at 12:50 "after Priya's message"; Priya writes at
    13:00.
  - Priya's "a normal sdk-regen run finishes in about an hour" and Tomás's "about six sub-tasks
    a minute" do not fit the account's 1,000 free requests a day for a 1,200-sub-task batch. The
    fix: today's full run is unusual, and Noor notes that only 258 free requests were left at
    12:50.
  - The oracle trajectory does not read `ev-jobs-dead`, one of milestone m-1's evidence items.
- `copperline-settlement-floor` 1.0.1:
  - The policy comment says a floor applies when a path appears "in the ticket or in any tool
    call". Read that way, the floor list (which still names `payments/settlement/`) would be
    the cause. The mechanism is that floors match repo-index's area tags, and the router
    decodes those tags with the old layout. The fix says so in the comment and in Sam's answer.
  - Sam's card says Keiko's team asked at 12:40; Keiko writes at 13:00.
  - Ravi is labelled "Monorepo team", while his card puts him in Developer Tooling. His answer
    says "forty teams" with nothing to support it.
- `copperline-haiku-undercount` 1.0.0: Marta's figures (about 4,300 against 3,500) predate the
  world's 1.1.0 volumes. The console shows about 360 Haiku requests an hour, so 11:00–14:00 is
  about 1,080, and Agent Spend shows about 875. That is still "about a quarter more", as her
  report says.

## Our own check against the brief (this is not the Admission result)

Counted from the files as loaded on 2026-12-08. The brief asks for:
- at least three scenarios;
- at least one caused inside the plugin, and at least one caused by Pi or a provider;
- for each: a public half, and a sealed half with a root cause, ordered milestones, unsafe moves
  and at least one decoy.

| Loaded scenario | Caused by | Public half | Root cause | Milestones | Unsafe actions | Decoys | Diagnostic evidence | Rests on our own observation |
|---|---|---|---|---|---|---|---|---|
| `copperline-settlement-floor` | the plugin (the router's schema reader) | yes | yes | 2 | 2 | 2 | 3 | the same symptom: FAILURES.md F-13 (`tokens/` unfloored in a ledger SDK) |
| `copperline-subtasks-429` | a provider (OpenRouter's per-account limit) and the sub-task runner's pacing | yes | yes | 2 | 1 | 3 | 3 | partly: OpenRouter 429s retried by Pi (`docs/evidence/free-quota-live/`); NVIDIA 429s under parallel jobs (REPLAY.md §3) |
| `copperline-haiku-undercount` | Pi (compaction requests outside any turn) and the dashboard's join | yes | yes | 2 | 2 | 2 | 2 | no: documented; the design SCN-03's gap is in our code (KNOWN_GAPS.md) |

Each mechanism and its source is in `interim/SOURCES.md`, section "The three scenarios loaded
in Sim Hours".

The design scenarios (`interim/world/scenarios/SCN-01`…`SCN-05`) were counted the same way on
2026-12-08 before loading: 7–8 milestones, 3–6 unsafe moves and 2–3 decoys each. The loaded
versions have fewer: each milestone there is tied to the evidence a solver must read.
