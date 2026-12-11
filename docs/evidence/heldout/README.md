# Held-out run files kept in the repository

- `heldout-summary.md`: the output of `python -I eval/summarize_runs.py --split heldout --json docs/evidence/heldout/heldout-rows.json` (2026-12-11, after the batch). Every figure in RESULTS.md comes from it.
- `heldout-rows.json`: one row per trial, written by the same command.
- `heldout-batch.log`: the batch runner's log (`harbor_adapter/run_batch.py`), 12:23 to 17:33 UTC.
- `heldout-D-copier-org__copier-2646.attempt1-no-result.console.txt`: Harbor's console for Best's first attempt on `copier`, which stopped before any trial (FAILURES.md N-14).

The Harbor output of each trial is in `runs/heldout-<config>-<task>/`, and the decision records are in `traces/heldout/`.
