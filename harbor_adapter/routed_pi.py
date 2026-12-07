"""Harbor agent adapter: Harbor's built-in Pi agent plus the Copperline router.

Use with:  harbor run --agent harbor_adapter.routed_pi:RoutedPi --ak version=1.8.0 ...
(PYTHONPATH must contain the repository root; harbor_adapter/run_config.py does it.)

What it adds to harbor.agents.installed.pi.Pi (Harbor 0.28.0):
  * install(): uploads plugin/ (src, package.json, node_modules/yaml) and policy/
    to /opt/copperline-router, and adds MiniMax-M4 to Pi's minimax provider through
    ~/.pi/agent/models.json (Pi 1.8.0's catalog stops at MiniMax-M3.1-Flash).
  * build_cli_flags(): appends --extension /opt/copperline-router/plugin/src/index.ts,
    so the plugin loads in every configuration. A and B run it with
    COPPERLINE_ROUTER=off: a pinned observer that only writes records and receipts.
  * extra env: forwards MINIMAX_API_KEY (Harbor forwards the Anthropic key itself),
    the router settings, the trace directory (/logs/agent/copperline, which Harbor
    syncs to jobs/<job>/<trial>/agent/copperline) and the task id.
Nothing else in Harbor's Pi adapter changes: same install, same `pi --print --mode json`.
"""

from __future__ import annotations

import asyncio
import json
import os
import shlex
import shutil
import tempfile
from pathlib import Path, PurePosixPath

from harbor.agents.installed.base import NonZeroAgentExitCodeError
from harbor.agents.installed.pi import Pi

REPO = Path(__file__).resolve().parent.parent
REMOTE = PurePosixPath("/opt/copperline-router")
EXTENSION = REMOTE / "plugin" / "src" / "index.ts"

# Added to Pi's built-in minimax provider. Prices: platform.minimax.io pricing page,
# 2026-12-07 ($0.80 in, $3.10 out, $0.05 cache read per million tokens; no write premium).
MODELS_JSON = {
    "providers": {
        "minimax": {
            "models": [
                {
                    "id": "MiniMax-M4",
                    "name": "MiniMax-M4",
                    "reasoning": True,
                    "input": ["text", "image"],
                    "cost": {"input": 0.8, "output": 3.1, "cacheRead": 0.05, "cacheWrite": 0},
                    "contextWindow": 1000000,
                    "maxTokens": 131072,
                    "thinkingLevelMap": {"off": None, "minimal": None, "low": "low", "medium": "medium", "high": "high", "xhigh": "xhigh", "max": "max"},
                    "compat": {"forceAdaptiveThinking": True},
                }
            ]
        }
    }
}

FORWARD_FROM_HOST = ("MINIMAX_API_KEY",)
INSTALL_ATTEMPTS = 3


class RoutedPi(Pi):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for key in FORWARD_FROM_HOST:
            if os.environ.get(key):
                self._extra_env.setdefault(key, os.environ[key])
        self._extra_env.setdefault("COPPERLINE_TRACE_DIR", str(self.environment_logs_dir / "copperline"))
        self._extra_env.setdefault("COPPERLINE_HARBOR", "harbor-0.28.0/routed-pi")
        trial = Path(self.logs_dir).parent.name  # <task>__<suffix>
        self._extra_env.setdefault("COPPERLINE_TASK_ID", trial.rsplit("__", 1)[0] if "__" in trial else trial)
        self._extra_env.setdefault("COPPERLINE_TRIAL", trial)

    @staticmethod
    def _stage() -> Path:
        """Copy only what the plugin needs at run time into a temp dir."""
        stage = Path(tempfile.mkdtemp(prefix="copperline-stage-"))
        plugin = REPO / "plugin"
        shutil.copytree(plugin / "src", stage / "plugin" / "src")
        shutil.copy2(plugin / "package.json", stage / "plugin" / "package.json")
        shutil.copytree(plugin / "node_modules" / "yaml", stage / "plugin" / "node_modules" / "yaml")
        shutil.copytree(REPO / "policy", stage / "policy")
        # Smoke-test policy (free OpenRouter models); used only by configs S1/S2, never reported.
        (stage / "smoke").mkdir()
        shutil.copy2(REPO / "tests" / "smoke" / "policy-free.yaml", stage / "smoke" / "policy-free.yaml")
        (stage / "models.json").write_text(json.dumps(MODELS_JSON, indent=2) + "\n", encoding="utf-8")
        return stage

    async def install(self, environment) -> None:
        # Harbor's Pi install (nvm + `npm install -g`) failed once on 2026-12-07 inside the
        # task container and passed when re-run by hand in the same image
        # (docs/evidence/harbor/pi-install-repro.txt): a transient download failure. Harbor
        # reports it as NonZeroAgentExitCodeError, which --retry-include NetworkConnectionError
        # does not cover, so the install step itself is retried here (3 attempts).
        for attempt in range(1, INSTALL_ATTEMPTS + 1):
            try:
                await super().install(environment)
                break
            except NonZeroAgentExitCodeError as exc:
                if attempt == INSTALL_ATTEMPTS:
                    raise
                Path(self.logs_dir).mkdir(parents=True, exist_ok=True)
                note = Path(self.logs_dir) / f"install-attempt-{attempt}-failed.txt"
                note.write_text(str(exc)[-4000:], encoding="utf-8")
                await asyncio.sleep(10 * attempt)
        stage = self._stage()
        try:
            await environment.upload_dir(stage, REMOTE.as_posix())
        finally:
            shutil.rmtree(stage, ignore_errors=True)
        await self.exec_as_root(environment, command=f"chmod -R a+rX {shlex.quote(REMOTE.as_posix())}")
        await self.exec_as_agent(
            environment,
            command=(
                'mkdir -p "$HOME/.pi/agent" && '
                f'cp {shlex.quote((REMOTE / "models.json").as_posix())} "$HOME/.pi/agent/models.json" && '
                f"test -f {shlex.quote(EXTENSION.as_posix())}"
            ),
        )

    def build_cli_flags(self) -> str:
        base = super().build_cli_flags()
        ext = f"--extension {shlex.quote(EXTENSION.as_posix())}"
        return f"{base} {ext}".strip()
