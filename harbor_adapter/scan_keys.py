"""Scan folders for any key value from .env (and the provider key variables in the environment).

    python -I harbor_adapter/scan_keys.py [folder ...]      # default: every file git tracks or would add

Prints only key names, file paths and counts, never a value. Exit 1 if any value is found.
The same check runs on every job before run_batch.py copies it into runs/ (CLAIMS.md C-10).
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_batch  # noqa: E402

REPO = run_batch.REPO


def candidate_files(args: list[str]) -> list[Path]:
    if args:
        return [p for a in args for p in ([Path(a)] if Path(a).is_file() else Path(a).rglob("*")) if p.is_file()]
    out = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                         cwd=REPO, capture_output=True, check=True).stdout.decode("utf-8", "ignore")
    return [REPO / f for f in out.split("\0") if f]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    vals = run_batch.secret_values()
    files = candidate_files(sys.argv[1:])
    hits: list[str] = []
    for p in files:
        try:
            text = p.read_bytes().decode("utf-8", "ignore")
        except OSError:
            continue
        hits += [f"{k} in {p.relative_to(REPO) if p.is_absolute() else p}" for k, v in vals.items() if v in text]
    print(f"Key values checked: {len(vals)} ({', '.join(sorted(vals)) or 'none found in .env'}). Files scanned: {len(files)}.")
    for h in hits:
        print(f"KEY FOUND: {h}")
    print(f"Found: {len(hits)}")
    return 1 if hits else 0


if __name__ == "__main__":
    raise SystemExit(main())
