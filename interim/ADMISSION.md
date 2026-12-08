# Admission results

**Status, 2026-12-08 13:39 UTC: 3 of 3 scenarios admitted.** Project "Week 1 Interim: A World
Where Routing Fails" in Sim Hours (assignment `affffb83-53dd-4ce0-b6fb-3ee1252be91c`, due
2026-12-09 20:00 UTC).

**Submitted 2026-12-08 15:18:53 UTC** (attempt 1 of 2, not late; submission
`f37f5ccb-6d8e-4bb6-a68a-3a0703af5ce7`). The submission records the world hash and the three
scenario hashes in the table below, with all six checks passed. Grading was queued when we
checked.

The project checklist, as the platform returned it at 13:39 UTC:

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
| `copperline-settlement-floor` (1.0.1) | SCN-01 | `sha256:1adb12954d1795aa0cf22cb89e4bc0321981f478ee94fd90d9a40278a1053ca9` | admitted | 2026-12-08 | none | the fault is injected after the layout beat, not at t=0 (below) |
| `copperline-subtasks-429` (1.1.0) | SCN-02 | `sha256:7d0110a82956f6f84170659cd1d4a510d23f42e19f2c02172479153fe5753247` | admitted | 2026-12-08 | none | run shortened from 6 to 3 virtual hours; world volumes lowered (below) |
| `copperline-haiku-undercount` (1.0.0) | SCN-03 | `sha256:c4f3452cbbd5bf42a355a60de8b4fffdae23d505255599fac3ab13f8b4a48b49` | admitted | 2026-12-08 | none | volume figures rescaled to world 1.1.0 before the first check |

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

## Known text errors in the submitted versions

We reread the three loaded scenarios on 2026-12-08. None of these errors changes a fault, a
fix check, an action or a milestone. Fixed versions are prepared but not loaded:
copperline-settlement-floor 1.0.2, copperline-subtasks-429 1.1.1 and copperline-haiku-undercount
1.0.1. On 2026-12-08 the platform's in-memory check (all six checks) passed
copperline-subtasks-429 1.1.1. It then answered "an admission is already running" for every
request for about 25 minutes, so the other two were not checked. We submitted the admitted
versions instead.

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
