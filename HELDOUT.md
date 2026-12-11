# Held-out tasks (Week 1 Final)

The shared list, copied unchanged from the lead tutor's post in the cohort Slack on 2026-12-11.
Every trainee runs the same five, from the SWE-rebench leaderboard dataset on Harbor
(`swe-rebench/swe-rebench-leaderboard`).

1. nesquena__hermes-webui-330_interface
   https://hub.harborframework.com/tasks/swe-rebench/nesquena__hermes-webui-330_interface
2. pyinfra-dev__pyinfra-1679_interface
   https://hub.harborframework.com/tasks/swe-rebench/pyinfra-dev__pyinfra-1679_interface
3. copier-org__copier-2646
   https://hub.harborframework.com/tasks/swe-rebench/copier-org__copier-2646
4. olofk__fusesoc-776_interface
   https://hub.harborframework.com/tasks/swe-rebench/olofk__fusesoc-776_interface
5. sigma67__ytmusicapi-909_interface
   https://hub.harborframework.com/tasks/swe-rebench/sigma67__ytmusicapi-909_interface

## Notes (ours, not part of the list)

- `tasks/heldout.txt` has the same five ids, one per line, for `run_batch.py --split heldout`.
- None of the five is in the tuning list (`tasks/tuning.txt`) or the F subset (`tasks/f_subset.txt`).
  We did not run any of them before this list was committed.
- From the dataset index (`tasks/swe_rebench_index.json`, version 1.0.1): all five are Python,
  rated medium, created 2026-04-12 to 2026-05-07; four of the five are interface tasks.
