# Tuning set (committed before any tuning)

Twenty tasks from `swe-rebench/swe-rebench-leaderboard` (Harbor Hub, version 1.0.1, 860 Python tasks), all from windows older than the newest one.
The newest window (15 May - 1 July 2026, 111 tasks) is published as a separate Harbor dataset, `ibragim-badertdinov/swe-rebench-07-2026`, and is reserved for the autograder's held-out draw.

**Selection rule (no hand-picking):** seeded random, one task per repo, created 2026-01-01..2026-05-12, from swe-rebench/swe-rebench-leaderboard 1.0.1. Seed `20261207`. Script: `eval/select_tuning.py`. One task per repository, so the 20 tasks cover 20 codebases.

**Config F subset:** the first 10 tasks in the list below.

Note: the tuning tasks are all Python; the held-out window spans Go, Java, Python, Rust and TypeScript. This shift is disclosed in KNOWN_GAPS.md.

**Update 2026-12-11 (after tuning).** The shared held-out list (HELDOUT.md) did not come from `ibragim-badertdinov/swe-rebench-07-2026`. Its five tasks are from `swe-rebench/swe-rebench-leaderboard`, the dataset above: all Python, created 2026-04-12 to 2026-05-07, none of them in this list. The two lines above are kept as written before tuning; `--split heldout` now points at the leaderboard dataset.

| # | Task | Created | FAIL_TO_PASS tests | Gold patch lines | Interface task | In F subset |
|---|---|---|---|---|---|---|
| 1 | `a2aproject__a2a-python-682_interface` | 2026-02-11 | 2 | 33 | yes | yes |
| 2 | `harumiweb__exstruct-113` | 2026-03-21 | 2 | 262 | no | yes |
| 3 | `huggingface__trl-5135` | 2026-02-20 | 6 | 153 | no | yes |
| 4 | `holoviz__holoviews-6783` | 2026-01-22 | 1 | 21 | no | yes |
| 5 | `careamics__careamics-688` | 2026-01-20 | 2 | 32 | no | yes |
| 6 | `scrapy__scrapy-7255` | 2026-02-13 | 1 | 39 | no | yes |
| 7 | `youssofal__mtplx-21` | 2026-05-07 | 4 | 130 | no | yes |
| 8 | `getmoto__moto-9903` | 2026-03-23 | 2 | 46 | no | yes |
| 9 | `hiero-ledger__hiero-sdk-python-1914_interface` | 2026-03-06 | 12 | 307 | yes | yes |
| 10 | `macbre__sql-metadata-625_interface` | 2026-05-07 | 1 | 27 | yes | yes |
| 11 | `pyjanitor-devs__pyjanitor-1593` | 2026-02-11 | 3 | 330 | no | no |
| 12 | `pytorch__ignite-3532_interface` | 2026-02-12 | 6 | 35 | yes | no |
| 13 | `omni-us__jsonargparse-827` | 2026-01-07 | 2 | 33 | no | no |
| 14 | `sissbruecker__linkding-1291` | 2026-01-25 | 9 | 157 | no | no |
| 15 | `jsonpickle__jsonpickle-588` | 2026-01-12 | 1 | 83 | no | no |
| 16 | `containers__ramalama-2487` | 2026-03-05 | 1 | 79 | yes | no |
| 17 | `koxudaxi__datamodel-code-generator-2993` | 2026-02-14 | 2 | 38 | no | no |
| 18 | `nolar__kopf-1225` | 2026-01-30 | 4 | 34 | no | no |
| 19 | `mempalace__mempalace-1004` | 2026-04-18 | 2 | 68 | no | no |
| 20 | `packit__packit-2684` | 2026-02-10 | 3 | 29 | no | no |

## Tuning log

- **2026-12-07, offline, no model calls.** `eval/score_tasks.ts` ran the rules engine and the
  floors on each task's `instruction.md` (what Pi receives as the first message). Result in
  `eval/tuning-first-call.md`: first calls 7 strong, 7 mid, 6 cheap; no floor fired. It also
  showed the hard keyword "race" matching inside "Traceback" (FAILURES.md F-05); keywords now
  match at word starts. The split stayed 7/7/6.
