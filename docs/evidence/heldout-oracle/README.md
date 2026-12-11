# Oracle check of the five held-out tasks (2026-12-11, after the held-out runs)

Harbor's `oracle` agent applies each task's reference solution and runs the task's tests. There
is no model and no key. We ran it once on each held-out id, after the A, B and Best runs had
finished, to see which tasks can be passed at all on the day:

```sh
harbor run -d swe-rebench/swe-rebench-leaderboard -a oracle -k 1 -n 1 -o jobs --job-name oracle-heldout-check -y \
  -i "*nesquena__hermes-webui-330_interface" -i "*pyinfra-dev__pyinfra-1679_interface" \
  -i "*copier-org__copier-2646" -i "*olofk__fusesoc-776_interface" -i "*sigma67__ytmusicapi-909_interface"
```

We ran it with every API key unset in its environment. The trials finished between 17:37 and
17:42 UTC.

| Task | Reference solution's reward | Trial (folder here) |
|---|---|---|
| nesquena__hermes-webui-330_interface | 1.0 | `nesquena__hermes-webui-330_inter__4pB26wj` |
| pyinfra-dev__pyinfra-1679_interface | 1.0 | `pyinfra-dev__pyinfra-1679_interf__RiHHYgX` |
| copier-org__copier-2646 | 1.0 | `copier-org__copier-2646__Q2fA2vZ` |
| olofk__fusesoc-776_interface | 1.0 | `olofk__fusesoc-776_interface__FGPAjVd` |
| sigma67__ytmusicapi-909_interface | **0.0** | `sigma67__ytmusicapi-909_interfac__5VhNUUf` |

**`ytmusicapi-909` cannot be passed today, even by its reference solution.** Its tests call
YouTube Music's live web API. Three of its 25 tests fail on the reference solution: two cases of
`test_get_playlist_audiobook` and `test_get_playlist_author`. Each raises `KeyError: "Unable to find
'contents' …"` on the service's current answer, which carries client version `1.20261211…`. The
other 22 pass. A's held-out patch failed and passed exactly the same tests
(`runs/heldout-A-sigma67__ytmusicapi-909_interface/…/verifier/test-stdout.txt`).

Each folder keeps the trial's `result.json`, `test-stdout.txt` and `reward.txt` as Harbor wrote
them. `console.txt` is Harbor's console output. These are not held-out results of any
configuration, and RESULTS.md does not count them as runs.
