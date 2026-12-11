# copperline-router

copperline-router is a plugin (an extension) for the Pi coding agent that picks a model and a reasoning effort before every LLM call in a Pi session, and for sub-tasks the agent hands off with its `delegate` tool, which runs a fresh Pi process on a written spec. A decision engine gives advice: `rules` uses no LLM, `llm-judge` asks Claude Haiku 5.5. The policy in [`policy/routing-policy.yaml`](policy/routing-policy.yaml) decides, and its floors for sensitive paths hold whatever the engine or the task text says. Before each call the plugin estimates what staying and switching would cost from the prompt size, the age of the cache and the provider's prices; it writes one JSONL record per call and per sub-task with the usage the provider reported, explains itself with `/route`, prints a receipt at the end of each run, and `/route off` pins Pi to one model.

How it works, and its limits: [DESIGN.md](DESIGN.md). The policy in plain words: [POLICY.md](POLICY.md).

**Held-out runs (rules updated 2026-12-07).** On 2026-12-11 the program shared one list of five
SWE-rebench task ids, the same for every trainee. It is committed unchanged as
[`HELDOUT.md`](HELDOUT.md). A (Sonnet 5.5 pinned), B (Nemotron pinned) and Best each ran once on
every id. Best is **D**: the router with the rules engine and policy 1.5.0, chosen from the tuning
runs ([docs/evidence/tuning/README.md](docs/evidence/tuning/README.md)).
[RESULTS.md](RESULTS.md) reports those runs and nothing else. They ran from commit `0b676ee`,
tagged `heldout-run`. In short: A passed 2 of 5 for $0.28, B passed 1 of 5 for $0, and Best passed
the same 2 as A for $0.05. Best was slower: its median time per task was 151 s, against A's 27 s.
The one-page summary for Copperline is [MEMO.md](MEMO.md).

## Pinned versions

| What | Version | Where it is set |
|---|---|---|
| Pi | `@earendil-works/pi-coding-agent` 1.8.0 | Harbor: `--ak version=1.8.0` (`harbor_adapter/run_config.py:31`, `:115`); sandbox: `docker/pi-sandbox/Dockerfile`; unit tests: `plugin/package.json` |
| Harbor | 0.28.0 | the `harbor` command on the host |
| Agent adapter | `harbor_adapter.routed_pi:RoutedPi`, a subclass of Harbor's built-in Pi agent (`harbor.agents.installed.pi.Pi`) | Harbor imports it from `-a harbor_adapter.routed_pi:RoutedPi`; `run_config.py` puts the repository root on `PYTHONPATH` (`run_config.py:125`) |
| Node | 22 in Harbor's task containers (Harbor installs it with nvm; the `plugin_loaded` events show v22.23.5); 24 in the sandbox image (`node:24-bookworm-slim`) | Harbor's Pi install; `docker/pi-sandbox/Dockerfile` |
| Plugin | copperline-router 1.0.4 | `plugin/package.json`, `PLUGIN_VERSION` in `plugin/src/index.ts:40` |
| Policy | 1.5.0 | `policy/routing-policy.yaml:25` |
| Runtime dependency | `yaml` 2.8.1 | `plugin/package-lock.json` |
| Pi's retry settings in Harbor runs | `retry.maxRetries` 6, `retry.baseDelayMs` 5000, `retry.maxAgentDelayMs` 60000 (from 2026-12-08 01:15 UTC; Pi's defaults before: 3, 2000) | `harbor_adapter/routed_pi.py` (`PI_RETRY_SETTINGS`), written to `~/.pi/agent/settings.json` in each task container |

Every run writes a `plugin_loaded` event with the plugin, Pi, Node and policy versions, the policy file's hash, the engine (and the name asked for, `engine_requested`) and the Harbor adapter (`plugin/src/index.ts:373-378`). Examples from Harbor runs: `docs/evidence/harbor/` and every `runs/<job>/<trial>/agent/copperline/events.jsonl`.

## Install

Into Pi 1.8.0, one command (inside the container or machine where Pi runs):

```sh
pi install git:github.com/Jogoraa/trp2-week1-routed-harness
```

This installs `main`. To install exactly what the held-out runs used, add the tag:

```sh
pi install git:github.com/Jogoraa/trp2-week1-routed-harness@heldout-run
```

The repository root is a Pi package (`package.json`, key `pi.extensions` → `plugin/src/index.ts`).
Pi clones the repository, installs the one runtime dependency (`yaml` 2.8.1), and loads the router in
every session. Pi supplies its own packages (`@earendil-works/pi-coding-agent`, `typebox`) to the
extension, so they are peer dependencies only. Checked on 2026-12-07 in the sandbox image, with a
clone of this repository installed the same way (`npm install --omit=dev --omit=peer`, then
`pi install <path>`). The plugin loaded with only `yaml` in `node_modules`, and found its policy
in the package (`plugin_loaded`: plugin 1.0.4, policy 1.4.1). The `git:` form was checked from
GitHub on 2026-12-08 against `main`, in a fresh container with no keys: Pi installed the package,
accepted `--model copperline-router` and loaded the plugin (`docs/evidence/install/`). To be
repeated with the `heldout-run` tag.

For the unit tests and the type check, on the host: `npm --prefix plugin ci`, then
`npm --prefix plugin test`. This installs `plugin/package-lock.json`: `yaml`, Pi 1.8.0 (types
only), TypeScript and Node types.

We run Pi only inside Docker containers, never on the host. In Harbor runs nothing else is needed: Harbor's Pi agent installs Pi 1.8.0 in each task container (`npm install -g --ignore-scripts @earendil-works/pi-coding-agent@1.8.0`), then `RoutedPi.install()` copies `plugin/src`, `plugin/package.json`, `plugin/node_modules/yaml` and `policy/` to `/opt/copperline-router` and checks the extension file is there (`harbor_adapter/routed_pi.py:71-97`). `RoutedPi.build_cli_flags()` adds `--extension /opt/copperline-router/plugin/src/index.ts` to every Pi command (`routed_pi.py:99-102`).

To run Pi with the plugin by hand, build the sandbox image (Pi 1.8.0 on Node 24) with `docker build -t copperline-pi-sandbox:1.8.0 docker/pi-sandbox`, mount the repository at `/opt/copperline-router`, and load the plugin for one run with `-e /opt/copperline-router/plugin/src/index.ts --provider anthropic --model copperline-router`. [`tests/smoke/run_smoke.sh`](tests/smoke/run_smoke.sh) is a worked example.

## Run on a list of task ids

The held-out runs, in one command. The file has one task id per line, copied from `HELDOUT.md`:

```sh
python -I harbor_adapter/run_batch.py --split heldout --plan A:1,B:1,D:1 --tasks tasks/heldout.txt --parallel 1 --max-usd 15
```

It runs A, B and Best (D) once on each id. `--parallel 1` runs them one after another: B and D
then do not share NVIDIA's rate limit, and D does not read the cache A has just written. Each finished job is scanned for keys before it is
copied to `runs/heldout-<config>-<task>/`. A held-out trial is reported as it ended. Two cases are
rerun, and the first try stays listed and flagged:
- the agent never started (Harbor's setup failed);
- Anthropic refused a call for our own account's credit or spend (scenario SCN-05). That would
  say nothing about the configuration.

A rate limit, a timeout or a network error counts as it ended. The figures in RESULTS.md come from:

```sh
python -I eval/summarize_runs.py --split heldout --json docs/evidence/heldout/heldout-rows.json
```

Docker must be running, and the keys come from `.env` (see below).

### One configuration

One configuration on a list of tasks:

```sh
python -I harbor_adapter/run_config.py --config D --tasks tasks/tuning.txt --repeats 1
```

| Flag | Meaning |
|---|---|
| `--config` | `A`, `B`, `D`, `E` or `F` (and the smoke configurations `S1`, `S2`) |
| `--tasks` | a file with one task name per line; lines starting with `#` are skipped |
| `--split` | `tuning` (default; dataset `swe-rebench/swe-rebench-leaderboard`) or `heldout` (the same dataset; the ids come from `HELDOUT.md`) |
| `--repeats` | samples per task (Harbor's `-k`), default 1 |
| `--concurrency` | trials at once (Harbor's `-n`), default 1 |
| `--only` | run only these task names from the list |
| `--job-name` | default `<split>-<config>-<UTC time>` |
| `--dry-run` | print the Harbor command and stop |

`run_config.py` builds and runs `harbor run -d <dataset> -a <agent> -m <model> -k … -n … -o jobs … -i "*<task>" …`, adding `--ak version=1.8.0` and the configuration's settings as `--ae` for the Pi configurations (`run_config.py:103-120`). Output goes to `jobs/<job>/` (git-ignored).

Several configurations over a task list, one Harbor job per task and configuration:

```sh
python -I harbor_adapter/run_batch.py --plan A:3,D:1,E:1,B:1,F:1 --tasks tasks/tuning.txt --max-usd 40
```

`run_batch.py` copies each finished job to `runs/<split>-<config>-<task>/` after checking it for keys, reruns trials where the agent never ran or Pi ended on a provider error (as `-fill<k>`), runs F only on `tasks/f_subset.txt`, and stops before a new task once the batch has cost `--max-usd` (the llm-judge's own calls are not in that figure). Other flags: `--split`, `--only`, `--parallel`, `--task-parallel`, `--keep-images`, `--dry-run`.

## Configurations

As implemented in `harbor_adapter/run_config.py:40-57`. Every Pi configuration loads the plugin and gets `COPPERLINE_CONFIG=<letter>`.

| | Harbor agent | Model selected | Plugin | Keys passed |
|---|---|---|---|---|
| A | `RoutedPi` | `anthropic/claude-sonnet-5-5` | observer (`COPPERLINE_ROUTER=off`): records and receipt, no routing | `ANTHROPIC_API_KEY` |
| B | `RoutedPi` | `nvidia/nvidia/nemotron-3-ultra-550b-a55b` | observer | `NVIDIA_API_KEY` |
| C | pi-jev-router | not run: we have no TypeSafe/Jev credentials (KNOWN_GAPS.md); not in `run_config.py` | - | - |
| D | `RoutedPi` | `anthropic/copperline-router` (the router) | routing on, engine `rules` | `ANTHROPIC_API_KEY`, `NVIDIA_API_KEY` |
| E | `RoutedPi` | `anthropic/copperline-router` | routing on, engine `llm` (llm-judge on `anthropic/claude-haiku-5-5`) | `ANTHROPIC_API_KEY`, `NVIDIA_API_KEY` |
| F | `terminus-2` (Harbor's own) | `anthropic/claude-sonnet-5-5` | none | `ANTHROPIC_API_KEY` |

On the held-out list only A, B and Best (D) run. E and F ran in tuning only; C did not run.

The router's tiers (policy 1.5.0): cheap `nvidia/nvidia/nemotron-3-ultra-550b-a55b` (NVIDIA's free Developer Program API, $0), mid `anthropic/claude-haiku-5-5` ($0.10 in / $0.50 out per million tokens), strong `anthropic/claude-sonnet-5-5` ($2 / $10). `/route off` pins Sonnet 5.5, configuration A's model. `S1` and `S2` run free OpenRouter models with at most 5 turns, to check mechanics only; they are never reported.

## What the engineer sees and controls

All in `plugin/src/index.ts`:

- **`/route`** explains the last five decisions in plain words: which model ran and at what effort, why, the rule that fired, whether the cache was warm, the stay and switch estimates, and the actual cost (`index.ts:439-440`, `receipt.ts:124-145`).
- **`/route receipt`** shows the receipt so far; **`/route policy`** shows the policy version, tiers, pinned model, floors, ceiling, latency target and engine (`index.ts:428-438`).
- **`/route off`** is the switch-off. It selects the policy's pinned model, `anthropic/claude-sonnet-5-5` at medium effort, and logs a `routing_off` event; later calls are recorded as `routing_off:pinned`, and sub-tasks use the pinned model. **`/route on`** selects the router again (`index.ts:412-426`).
- **`COPPERLINE_ROUTER=off`** at start-up does the same for a whole run, as in A and B: the plugin only observes, and if the router model is selected it pins the pinned model (`index.ts:379-382`). The `delegate` tool is then not registered (`index.ts:445`), and `/route on` later does not add it.
- **The receipt.** When each run ends the plugin writes `receipt.txt`, `receipt.json` and `route.txt` (every decision explained) next to the decision records, and shows the receipt in the UI, or on stderr when there is no UI (`index.ts:385-394`). It lists calls, sub-tasks, switches, the model mix, cost split into cached input, uncached input, output and decision engine, the cache hit rate, the cost of the same calls repriced on the pinned model labelled ESTIMATE, and the router's own decision time (`receipt.ts:103-117`).
- **Decision records.** One JSONL line per decision in `decisions.jsonl`: engine inputs and output, the rule that fired and why, the floor, the stay and switch estimates, the provider-reported usage, the estimate check, and `outcome` (`plugin/src/trace.ts:30-61`). The plugin writes `outcome: null`, because Pi exits before Harbor's verifier runs the tests; `eval/assemble_traces.py` fills it in from Harbor's reward when it copies the records to `traces/`. Other events (`plugin_loaded`, `compaction`, `direct_request`, `model_select`, `routing_off`, `routing_on`) go to `events.jsonl`. The folder is `COPPERLINE_TRACE_DIR`; by default `~/.pi/agent/copperline-router/<session id>`, and in Harbor `/logs/agent/copperline`, which Harbor syncs to `jobs/<job>/<trial>/agent/copperline/`.
- In Pi's interactive UI the status line shows `route <model>/<effort> · <rule>` (`index.ts:300`).

Plugin settings, all environment variables (`index.ts:11-19`): `COPPERLINE_ENGINE` (`rules` default, or `llm`; an unknown name runs `rules` and is recorded as `rules`, `index.ts:70-71`), `COPPERLINE_ROUTER` (`on`/`off`), `COPPERLINE_POLICY` (policy file; default `policy/routing-policy.yaml`), `COPPERLINE_VIRTUAL_PROVIDER` (provider the router model is listed under; default `anthropic`), `COPPERLINE_TRACE_DIR`, `COPPERLINE_CONFIG`, `COPPERLINE_TASK_ID`, `COPPERLINE_JUDGE_MODEL` (default `anthropic/claude-haiku-5-5`), and `COPPERLINE_PI_BIN` (the `pi` binary for sub-tasks; default the running Pi).

## Keys and safety

- API keys live only in `.env` at the repository root, which git ignores (`.gitignore`; template in `.env.example`). The plugin never reads `.env`.
- Pi has no permission prompts, so it runs only inside Docker: Harbor's task containers, or the sandbox image.
- `run_config.py` reads `.env` and the host environment and passes on only the keys the configuration lists in `keys`; every other provider key is removed from Harbor's environment, and a missing key stops the run (`run_config.py:59-64`, `:122-138`). Harbor forwards the key of the selected model's provider into the container. `RoutedPi` adds `NVIDIA_API_KEY` and `OPENROUTER_API_KEY` only if they are in Harbor's environment, that is, only when the configuration lists them (`routed_pi.py:41`, `:48-50`).
- `run_batch.py` scans every finished job folder for the value of every provider key; a job with a hit is not copied to `runs/`, and the batch stops (`run_batch.py` `secret_values`, `scan`).
- `python -I harbor_adapter/scan_keys.py` scans every file git tracks or would add, and prints only key names and counts, never a value.

## Where things are

| Path | What |
|---|---|
| `policy/routing-policy.yaml`, `POLICY.md` | The policy file and its plain-words description, with the change log |
| `plugin/src/` | The plugin: `index.ts` (Pi glue, `/route`, the `delegate` tool), `policy.ts`, `engines/rules.ts`, `engines/llm.ts`, `switchcost.ts`, `prices.ts`, `features.ts`, `subtask.ts`, `trace.ts`, `receipt.ts`, `types.ts` |
| `plugin/tests/router.test.ts` | Unit tests (`npm --prefix plugin test`) |
| `harbor_adapter/` | `routed_pi.py` (the adapter), `run_config.py` (one configuration), `run_batch.py` (several), `scan_keys.py` (key scan) |
| `tasks/` | `tuning.txt` (20 tuning tasks), `f_subset.txt` (10 for F), `TUNING.md` (how they were chosen) |
| `runs/` | Harbor output of our runs: per-trial `result.json`, Pi's session and output, and `agent/copperline/` with the decision records, events, receipt and `route.txt`. `runs/PILOTS.md` describes the pilots |
| `traces/`, `eval/assemble_traces.py` | Decision records per trial, `traces/<split>/<config>/<task>/<trial>.jsonl`, with `outcome` filled in from Harbor's verifier, plus each trial's events; `traces/INDEX.md` lists every trial. Written by `python -I eval/assemble_traces.py` from `runs/`, which it does not change |
| `eval/summarize_runs.py`, `eval/paired.py` | Per-trial and per-configuration tables from `runs/`: pass rate, costs paid and repriced at Sonnet 5.5, cache hit rate, latency, switches; and each configuration against A, task by task (tuning) |
| `eval/claims_check.py`, `eval/estimate_error.py`, `eval/scenarios.py` | Recount the figures behind CLAIMS.md, and check the scenario tests of PREDICTIONS.md on our runs |
| `eval/brier.py` | Brier scores for every dated set in PREDICTIONS.md, from its tables and the outcomes of `eval/scenarios.py`: over all the scenarios a set lists, and over only those still open when it was written. `--check FAILURES.md` exits 1 if the published table differs. No keys. |
| `eval/replay.ts`, `eval/replay/`, `REPLAY.md`, `policy/candidates/` | The replay: `node eval/replay.ts --policy <yaml>` re-decides every logged call of the routed runs with the plugin's own code and another policy, from Pi's saved sessions, with no model calls. Policy 1.4.1 reproduced all 820 logged decisions of the tuning runs. `REPLAY.md` has one change, its prediction, the result, and the decision to adopt it as 1.5.0 |
| `eval/injection_test.ts`, `eval/injection/` | The injection test: first-call decisions of both engines on the 20 tuning tasks with routing instructions added to the task text. Results in `eval/injection/README-table.md`: no floored decision went below its floor (40 of 40) |
| `CLAIMS.md`, `FAILURES.md`, `KNOWN_GAPS.md`, `PREDICTIONS.md` | Claims with confidence and evidence, failures seen, known gaps, predictions |
| `docs/evidence/` | `tuning/` (the tuning comparison and why D is Best), `install/` (the install command from GitHub), `subtask/`, `midrun/` (mid-run model change), `harbor/` (the plugin loaded in Harbor), `cache-check/`, `smoke/`, `free-quota-live/`, `pi-behaviour/` |
| `docs/landscape-check-2026-12-07.md` | Routers released since 5 December |
| `docker/pi-sandbox/` | The sandbox image |
| `tests/` | The mid-run probe, smoke runs, the live cache check, Pi's retry classification |

## Credits, and which parts are ours

| Source | What we used | Where |
|---|---|---|
| Pi's subagent example, `examples/extensions/subagent/` in `@earendil-works/pi-coding-agent` 1.8.0 (MIT) | Read, and the starting point for the sub-task runner: start a separate `pi` process in JSON print mode without a session (from `process.execPath` and `process.argv[1]`), and add up its usage from its `message_end` events. Cut down to one child per call | `plugin/src/subtask.ts:54-74` (its header says so, `subtask.ts:8-9`), `plugin/src/index.ts:492-500` |
| Pi's documentation (`docs/virtual-models.md`, `docs/extensions.md`) | Read. The router uses Pi's public extension API as documented: `registerVirtualModel` and `route()`, events, `registerCommand`, `registerTool` | `plugin/src/index.ts` |
| Harbor 0.28.0's Pi agent, `harbor.agents.installed.pi.Pi` | Subclassed. Harbor's install step and Pi command line are used unchanged | `harbor_adapter/routed_pi.py` |
| pi-router 0.7.0 (jiangge, MIT) | Its README was read; it was not installed or run, and no code from it is in this repository. Its quota cooldown was the idea behind policy section 9: a tier whose provider refuses for the day is avoided for the rest of the task | `docs/landscape-check-2026-12-07.md`; our rule: `policy/routing-policy.yaml:156-168`, `plugin/src/policy.ts:190-211`, `:267-278` |
| pi-jev-router | Not forked, installed or run; configuration C was not run. No code from it is in this repository | - |
| Pi's model catalog | Prices and cache lifetimes for the switch-cost estimates | `plugin/src/prices.ts` |
| `yaml` 2.8.1 (ISC) | Parses the policy file | `plugin/src/policy.ts` |

Everything else is ours: the policy and its rules, both engines, the switch-cost model, session features and signals, decision records, receipts, `/route`, the spec format and routing of sub-tasks, the Harbor adapter's additions, the run and evaluation scripts, the tests and the evidence. It was written with coding agents (Claude Code), as the brief allows.
