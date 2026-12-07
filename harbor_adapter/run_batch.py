"""Run several configurations over a task list, one task at a time.

    python -I harbor_adapter/run_batch.py --plan A:3,D:1,E:1,B:1,F:1 --tasks tasks/tuning.txt --max-usd 40
    python -I harbor_adapter/run_batch.py --plan A:3 --tasks tasks/tuning.txt --only getmoto__moto-9903 --dry-run

For each task, every configuration in --plan runs as its own Harbor job (via run_config.py, so the
same key rules apply). Configurations of one task run in parallel up to --parallel jobs, and up to
--task-parallel tasks are in flight at once (B on NVIDIA's free endpoint can take most of Harbor's
3,000 s, and the other jobs of its task finish long before). When a task is done:
  * each job folder is scanned for the values of every provider key (from .env and the host
    environment). A clean job is copied to runs/<job>; a job with a hit is NOT copied and the batch
    stops.
  * the task's base image (swerebench/...) is removed, unless --keep-images. Harbor already
    removes the image it builds on top. SWE-rebench images are about 5 GB each and Docker's disk
    here has limited room.
F runs only on the tasks in tasks/f_subset.txt (the brief: F on 10 tuning tasks).
A job whose runs/<job>/result.json exists is skipped, so a stopped batch can be started again; a
jobs/<job> folder left by a stopped batch is moved aside (<job>.interrupted-<stamp>) first.
--max-usd stops the batch before starting a task once the cost of this batch's finished jobs
(Harbor's cost_usd, prices paid) reaches the limit.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TASK_CACHE = Path.home() / ".cache" / "harbor" / "tasks" / "packages" / "swe-rebench"
KEY_NAMES = ("ANTHROPIC_API_KEY", "OPENROUTER_API_KEY", "NVIDIA_API_KEY", "NVIDIA_NIM_API_KEY",
             "MINIMAX_API_KEY", "OPENAI_API_KEY", "AWS_BEARER_TOKEN_BEDROCK", "AWS_SECRET_ACCESS_KEY")


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def read_list(path: Path) -> list[str]:
    return [t.strip() for t in path.read_text(encoding="utf-8").splitlines() if t.strip() and not t.startswith("#")]


def secret_values() -> dict[str, str]:
    vals: dict[str, str] = {}
    env_file = REPO / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                v = v.strip().strip('"')
                if len(v) >= 12:
                    vals[k.strip()] = v
    for k in KEY_NAMES:
        v = os.environ.get(k, "")
        if len(v) >= 12:
            vals.setdefault(f"{k} (environment)", v)
    return vals


def scan(folder: Path, vals: dict[str, str]) -> list[str]:
    hits = []
    for p in folder.rglob("*"):
        if p.is_file():
            text = p.read_bytes().decode("utf-8", "ignore")
            hits += [f"{k} in {p.relative_to(REPO)}" for k, v in vals.items() if v in text]
    return hits


def base_image(task: str) -> str | None:
    for d in sorted(TASK_CACHE.glob(f"{task}/*/environment/Dockerfile")):
        for line in d.read_text(encoding="utf-8").splitlines():
            if line.startswith("FROM "):
                return line.split()[1]
    return None


def job_cost(job_dir: Path) -> tuple[float, str]:
    try:
        r = json.loads((job_dir / "result.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return 0.0, "no result.json"
    s = r.get("stats", {})
    rewards = []
    for ev in s.get("evals", {}).values():
        for value, trials in ev.get("reward_stats", {}).get("reward", {}).items():
            rewards += [value] * len(trials)
    errors = s.get("n_errored_trials", 0)
    return float(s.get("cost_usd") or 0.0), f"rewards {sorted(rewards)} errors {errors}"


def ended_on_error(job_dir: Path) -> list[str]:
    """Trials whose Pi session ended on a provider or network error (last record stopReason
    "error"). Their reward says nothing about the model: they are rerun, not scored as failures."""
    out = []
    for dec in job_dir.glob("*/agent/copperline/decisions.jsonl"):
        lines = [l for l in dec.read_text(encoding="utf-8").splitlines() if l.strip()]
        if lines:
            actual = json.loads(lines[-1]).get("actual") or {}
            if actual.get("stopReason") == "error":
                out.append(f"{dec.parents[2].name}: {(actual.get('errorMessage') or '')[:120]}")
    return out


def run_job(cfg: str, repeats: int, task: str, split: str, tasks_file: str, log) -> tuple[str, int]:
    job = f"{split}-{cfg}-{task}"
    if (REPO / "runs" / job / "result.json").exists():
        log(f"skip {job} (already in runs/)")
        return job, 0
    cmd = [sys.executable, "-I", str(REPO / "harbor_adapter" / "run_config.py"), "--config", cfg,
           "--tasks", tasks_file, "--split", split, "--only", task, "--repeats", str(repeats),
           "--concurrency", str(min(repeats, 2)), "--job-name", job]
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}
    (REPO / "jobs").mkdir(exist_ok=True)
    if (REPO / "jobs" / job).exists():
        stale = REPO / "jobs" / f"{job}.interrupted-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"
        (REPO / "jobs" / job).rename(stale)
        log(f"{job}: moved a folder left by a stopped batch to {stale.name}")
    # A job that ends without result.json never ran a trial (e.g. an SSL error while Harbor fetched
    # the dataset manifest, 2026-12-07). Retry it; keep each failed attempt's console and folder.
    code = 1
    for attempt in range(1, 4):
        console = REPO / "jobs" / f"{job}.console.txt"
        with open(console, "w", encoding="utf-8") as out:
            code = subprocess.call(cmd, stdout=out, stderr=subprocess.STDOUT, env=env, cwd=str(REPO))
        if (REPO / "jobs" / job / "result.json").exists():
            break
        shutil.copy2(console, REPO / "jobs" / f"{job}.attempt{attempt}-no-result.console.txt")
        if (REPO / "jobs" / job).exists():
            (REPO / "jobs" / job).rename(REPO / "jobs" / f"{job}.attempt{attempt}-no-result")
        log(f"{job}: attempt {attempt} produced no result.json (exit {code}); retrying" if attempt < 3
            else f"{job}: no result.json after 3 attempts (exit {code})")
    return job, code


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True, help="CONFIG:REPEATS,... e.g. A:3,D:1,E:1,B:1,F:1")
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--split", default="tuning", choices=["tuning", "heldout"])
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--f-subset", default="tasks/f_subset.txt")
    ap.add_argument("--parallel", type=int, default=2, help="jobs of one task running at once")
    ap.add_argument("--task-parallel", type=int, default=1, help="tasks in flight at once")
    ap.add_argument("--max-usd", type=float, default=40.0)
    ap.add_argument("--keep-images", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    plan = [(c.split(":")[0], int(c.split(":")[1]) if ":" in c else 1) for c in a.plan.split(",")]
    tasks = read_list(REPO / a.tasks)
    if a.only:
        tasks = [t for t in tasks if t in set(a.only)]
    f_subset = set(read_list(REPO / a.f_subset)) if (REPO / a.f_subset).exists() else set()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    log_path = REPO / "jobs" / f"batch-{stamp}.log"
    (REPO / "jobs").mkdir(exist_ok=True)

    lock = threading.Lock()

    def log(msg: str) -> None:
        line = f"{now()}  {msg}"
        with lock:
            print(line, flush=True)
            with open(log_path, "a", encoding="utf-8") as fh:
                fh.write(line + "\n")

    log(f"batch plan={a.plan} tasks={len(tasks)} split={a.split} parallel={a.parallel} "
        f"task_parallel={a.task_parallel} max_usd={a.max_usd}")
    state = {"spent": 0.0, "stop": 0}
    vals = secret_values()

    def do_task(i: int, task: str) -> None:
        with lock:
            if state["stop"]:
                return
            if state["spent"] >= a.max_usd:
                state["stop"] = 4
                stop_msg = f"STOP: spent ${state['spent']:.2f} >= max ${a.max_usd:.2f} before task {task}"
            else:
                stop_msg = ""
        if stop_msg:
            log(stop_msg)
            return
        jobs = [(c, n) for c, n in plan if c != "F" or task in f_subset]
        log(f"task {i}/{len(tasks)} {task}: {', '.join(f'{c}x{n}' for c, n in jobs)}")
        if a.dry_run:
            return
        with ThreadPoolExecutor(max_workers=max(1, a.parallel)) as pool:
            results = list(pool.map(lambda cn: run_job(cn[0], cn[1], task, a.split, a.tasks, log), jobs))
        for job, code in results:
            src, dst = REPO / "jobs" / job, REPO / "runs" / job
            if dst.exists() or not src.exists():
                continue
            cost, summary = job_cost(src)
            hits = scan(src, vals)
            if hits:
                with lock:
                    state["stop"] = 5
                log(f"KEY FOUND in {job}: {hits[:3]} - not copied; batch stopped")
                return
            shutil.copytree(src, dst)
            for suffix in ("launch.txt", "console.txt"):
                f = REPO / "jobs" / f"{job}.{suffix}"
                if f.exists():
                    shutil.copy2(f, dst / suffix)
            with lock:
                state["spent"] += cost
                total = state["spent"]
            log(f"done {job}: exit {code}, {summary}, cost ${cost:.4f} (batch ${total:.4f})")
            for e in ended_on_error(dst):
                log(f"ENDED ON ERROR (rerun, do not score): {job} {e}")
        img = base_image(task)
        if img and not a.keep_images:
            r = subprocess.run(["docker", "rmi", img], capture_output=True, text=True)
            log(f"removed image {img}" if r.returncode == 0 else f"could not remove {img}: {r.stderr.strip()[:200]}")

    def guarded(it: tuple[int, str]) -> None:
        try:
            do_task(*it)
        except Exception as exc:  # one task's crash must not stop the others
            log(f"task {it[1]} crashed: {type(exc).__name__}: {exc}")

    with ThreadPoolExecutor(max_workers=max(1, a.task_parallel)) as tp:
        list(tp.map(guarded, enumerate(tasks, 1)))
    spent = state["spent"]
    if state["stop"]:
        log(f"batch stopped (code {state['stop']}), cost ${spent:.4f}")
        return state["stop"]
    log(f"batch finished, cost ${spent:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
