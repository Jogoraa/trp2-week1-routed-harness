# The plugin loaded and routing in Harbor runs (Requirement 9)

Harbor **0.28.0**, agent adapter **`harbor_adapter.routed_pi:RoutedPi`** (a subclass of Harbor's
built-in `harbor.agents.installed.pi.Pi` that also uploads the plugin and adds
`--extension /opt/copperline-router/plugin/src/index.ts`), Pi **1.8.0** installed by Harbor's own
install step (`npm install -g @earendil-works/pi-coding-agent@1.8.0`; Harbor installs Node 22 via
nvm, so the plugin runs on Node 22.23.5 in Harbor and Node 24 in our sandbox).

Both runs are mechanics checks on free OpenRouter models with `max_turns=5`; they are not
results and their reward (0) means nothing about the router. Task:
`swe-rebench/holoviz__holoviews-6783` from `swe-rebench/swe-rebench-leaderboard`.

| Folder | Config | What it shows |
|---|---|---|
| `S1-attempt1-install-failed/` | S1 | First attempt: Harbor's Pi install step failed inside the task container (`NonZeroAgentExitCodeError`, npm error; detail truncated by Harbor). |
| `pi-install-repro.txt` | - | The same install command run by hand in the same image (`swerebench/sweb.eval.x86_64.holoviz_1776_holoviews-6783`, Debian 12, Node 22.23.5): succeeded. So the failure was transient; the adapter now retries Harbor's install step up to 3 times and writes `install-attempt-N-failed.txt` for each failure. |
| `S1-plugin-loaded/` | S1: routing off (observer), model `openrouter/nvidia/nemotron-3-ultra-550b-a55b:free` | `copperline/events.jsonl` line 1: `plugin_loaded` with `plugin_version 1.0.0`, `pi_version 1.8.0`, `policy_version 1.0.0`, policy hash, `harbor: harbor-0.28.0/routed-pi`, `config: S1`, `task_id`. Six pinned decision records and a receipt. |
| `S2-routed-in-harbor/` | S2: routing on, engine `rules`, smoke policy (free tiers), model `openrouter/copperline-router` | `plugin_loaded` with `routing: on`; the router model was selected and every call was routed (rule `initial:engine` → strong: the issue text scored 8: long, stack trace, 17 files named). |

Launch commands are in each folder's `launch.txt` (from `harbor_adapter/run_config.py`). The
job folders were scanned for the values of every provider key in the host environment: none
appear.
