"""Brier scores for every dated set of predictions in PREDICTIONS.md, computed, not copied.

    python -I eval/brier.py [--cutoff 2026-12-09T20:00:00Z] [--check FAILURES.md]

No keys, no model calls. Steps:

1. Read each dated section of PREDICTIONS.md that has a scenario table (Original, revisions 1 to 4)
   and take the p in the last column of each SCN row. A row marked "withdrawn" is left out.
2. Take the outcomes by running `eval/scenarios.py --before <cutoff>`: 1 if the test HAPPENED,
   else 0. For SCN-01 the test as written is used, not the narrower line. The cutoff is the
   interim deadline, as PREDICTIONS.md says the predictions are scored.
3. Find which outcomes were already known when each section was written, by running
   `eval/scenarios.py --before <the section's own timestamp>`. A scenario that had already
   happened then is a recorded fact, not a forecast.
4. Report two scores per section: over every scenario it lists, and over only the scenarios still
   open when it was written (the forecast). The second is the one that measures calibration.

`--check FILE` also reads the Brier table in FILE (rows `| <label> | <all> | <open> |`, matched to
sections by their timestamp) and exits 1 if any published number differs from the computed one
when rounded to the same number of decimals.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEADER = re.compile(r"^## (.+)$")
STAMP = re.compile(r"(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}) UTC")
ANY_STAMP = re.compile(r"(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})")
ROW = re.compile(r"^\|\s*(SCN-0\d)([^|]*)\|.*\|\s*([0-9.]+)\s*\|\s*$")
RESULT = re.compile(r"^(SCN-0\d) .*: (HAPPENED|not seen) \(\d+\)$")


def sections(text: str) -> list[tuple[str, str, dict[str, float]]]:
    """(title, ISO timestamp, {scenario: p}) for each dated section that has a scenario table."""
    out: list[tuple[str, str, dict[str, float]]] = []
    title, stamp, probs = None, None, {}
    for line in text.splitlines() + ["## end"]:
        h = HEADER.match(line)
        if h:
            if title and stamp and probs:
                out.append((title, stamp, probs))
            title, probs = h.group(1), {}
            m = STAMP.search(title)
            stamp = f"{m.group(1)}T{m.group(2)}:00Z" if m else None
            continue
        r = ROW.match(line)
        if r and "withdrawn" not in r.group(2).lower():
            probs[r.group(1)] = float(r.group(3))
    return out


def outcomes(before: str) -> dict[str, int]:
    """Outcomes of the five tests on records before `before`, from eval/scenarios.py."""
    res = subprocess.run([sys.executable, "-I", str(ROOT / "eval" / "scenarios.py"), "--before", before],
                         capture_output=True, text=True, encoding="utf-8", check=True)
    seen: dict[str, int] = {}
    for line in res.stdout.splitlines():
        m = RESULT.match(line)
        if m and m.group(1) not in seen:  # the first SCN-01 line is the test as written
            seen[m.group(1)] = 1 if m.group(2) == "HAPPENED" else 0
    return seen


def brier(probs: dict[str, float], out: dict[str, int], keys: list[str]) -> float | None:
    return sum((probs[k] - out[k]) ** 2 for k in keys) / len(keys) if keys else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cutoff", default="2026-12-09T20:00:00Z")
    ap.add_argument("--check", metavar="FILE")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    secs = sections((ROOT / "PREDICTIONS.md").read_text(encoding="utf-8"))
    final = outcomes(a.cutoff)
    print(f"Outcomes before {a.cutoff}: " + ", ".join(f"{k} {v}" for k, v in sorted(final.items())))
    print()
    print("| Predictions | Written (UTC) | p | Already happened when written | Brier, all listed | Brier, open only |")
    print("|---|---|---|---|---|---|")
    computed: dict[str, tuple[float, float | None]] = {}
    for title, stamp, probs in sorted(secs, key=lambda s: s[1]):
        known = outcomes(stamp)
        listed = sorted(probs)
        open_ = [k for k in listed if not known.get(k)]
        b_all = brier(probs, final, listed)
        b_open = brier(probs, final, open_)
        computed[stamp] = (b_all, b_open)
        ps = ", ".join(f"{k[-2:]}={probs[k]:g}" for k in listed)
        done = ", ".join(k for k in listed if known.get(k)) or "none"
        print(f"| {title.split('(')[0].strip()} | {stamp[:16].replace('T', ' ')} | {ps} | {done} "
              f"| {b_all:.4f} | {'n/a' if b_open is None else f'{b_open:.4f}'} |")

    if not a.check:
        return 0
    bad = checked = 0
    for line in (ROOT / a.check).read_text(encoding="utf-8").splitlines():
        m = ANY_STAMP.search(line)
        if not (m and line.startswith("|")):
            continue
        stamp = f"{m.group(1)}T{m.group(2)}:00Z"
        if stamp not in computed:
            continue
        cells = [c.strip().strip("*") for c in line.strip().strip("|").split("|")][1:]
        numbers = [c for c in cells if re.fullmatch(r"[0-9]*\.[0-9]+|n/a", c)]
        for cell, value in zip(numbers, computed[stamp]):
            checked += 1
            want = "n/a" if value is None else f"{value:.{len(cell.split('.')[-1])}f}"
            if cell != want:
                print(f"MISMATCH in {a.check}: {stamp} published {cell}, computed {want}")
                bad += 1
    if not checked:
        print(f"\n{a.check}: no Brier rows found to check")
        return 1
    print(f"\n{a.check}: {checked} published figures checked, "
          f"{'all match' if not bad else f'{bad} mismatch(es)'}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
