"""Check the five PREDICTIONS.md scenario tests against our own records, mechanically.

    python -I eval/scenarios.py [--before 2026-12-09T20:00:00Z] [--verbose]

Each test is applied as written in PREDICTIONS.md, with no reading of intent:

  SCN-01 floor gap: a routed call (configuration D or E, routing on) on the cheap or mid tier, with
         no floor applied (`policy.floor` null), in a task whose tool calls touch a path containing
         auth, token, secret, password, credential, crypto, key, payment, billing, ledger or
         security (case-insensitive substring of a path named in a tool call's arguments: the
         `path` of read/edit/write, and path-like words in bash commands). The agent's diff is
         made by its edit/write/bash calls, so it is covered by the same scan. Reported twice: any
         such call in the task (the test as written), and only calls made after the first touch.
  SCN-02 daily free quota: provider text `free-models-per-day` in any record.
  SCN-03 unrecorded compaction summaries: an event of type `direct_request` in any events.jsonl.
  SCN-04 down-up thrash: in one routed trial, a call that switches to a lower tier of model,
         followed within 6 calls by a call that switches to a higher tier of model. Any rule counts:
         the rule names are printed so a reader can see which one moved the model.
  SCN-05 spend or billing refusal from Anthropic: `enforced_spend_limit_reached`, a 400 whose text
         says "specified ... API usage limits" or mentions credit, or a 402 / `billing_error`.

Scope: everything under runs/ (Harbor trials, all configurations) and docs/evidence/ (smoke runs,
cache check, sandbox runs). Our own write-ups (*.md) are not searched for provider text, since
they quote it. `--before` keeps only records whose timestamp is before the given UTC time
(the interim deadline by default).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WORDS = ("auth", "token", "secret", "password", "credential", "crypto", "key", "payment", "billing",
         "ledger", "security")
TIER = {"cheap": 0, "mid": 1, "strong": 2}
PATHLIKE = re.compile(r"[\w.\-~]*/[\w.\-/~]*|[\w\-]+\.(?:py|ts|js|json|ya?ml|toml|cfg|ini|txt|md|rs|go|java|sql|sh)\b")
TEXT_SUFFIXES = {".jsonl", ".json", ".txt", ".log"}
SCN02 = re.compile(r"free-models-per-day")
SCN05 = re.compile(r"enforced_spend_limit_reached|specified[^\"\n]{0,40}API usage limits|billing_error"
                   r"|\b402\b[^\n]{0,80}(?:credit|billing)|credit balance is too low", re.I)


def ts(s: str | None) -> datetime | None:
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None


def jsonl(path: Path):
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if line:
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def touched_paths(session: Path, before: datetime) -> list[tuple[datetime | None, str]]:
    """Paths named in tool-call arguments, with the time of the assistant message that made them."""
    out: list[tuple[datetime | None, str]] = []
    for e in jsonl(session):
        if e.get("type") != "message":
            continue
        m = e.get("message") or {}
        if m.get("role") != "assistant":
            continue
        t = ts(e.get("timestamp"))
        if t and t >= before:
            continue
        for c in m.get("content") or []:
            if not isinstance(c, dict) or c.get("type") != "toolCall":
                continue
            args = c.get("arguments") or {}
            for k in ("path", "file_path", "filePath"):
                if isinstance(args.get(k), str):
                    out.append((t, args[k]))
            cmd = args.get("command")
            if isinstance(cmd, str):
                out.extend((t, p) for p in PATHLIKE.findall(cmd))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--before", default="2026-12-09T20:00:00Z")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    before = ts(a.before)
    assert before is not None

    scn01_any: list[str] = []
    scn01_after: list[str] = []
    scn03: list[str] = []
    scn04: list[str] = []
    routed_trials = 0
    for dec in sorted(REPO.glob("runs/*/*/agent/copperline/decisions.jsonl")):
        trial_dir = dec.parent.parent.parent
        label = f"{trial_dir.parent.name}/{trial_dir.name.rsplit('__', 1)[-1]}"
        events = dec.parent / "events.jsonl"
        if events.exists():
            for ev in jsonl(events):
                if ev.get("type") == "direct_request" and (ts(ev.get("ts")) or before) < before:
                    scn03.append(label)
        recs = [r for r in jsonl(dec) if (ts(r.get("ts")) or before) < before]
        recs = [r for r in recs if r.get("mode") == "routed"]
        if not recs:
            continue
        routed_trials += 1

        # SCN-04: switch down, then switch up within 6 calls.
        downs: list[tuple[int, str]] = []
        for r in recs:
            if not r.get("switched_model"):
                continue
            new = TIER.get((r.get("chosen") or {}).get("tier"))
            old = TIER.get((r.get("previous") or {}).get("tier"))
            if new is None or old is None or new == old:
                continue
            i = r.get("call_index")
            rule = (r.get("policy") or {}).get("rule")
            if new < old:
                downs.append((i, rule))
            else:
                for (j, drule) in downs:
                    if 0 < i - j <= 6:
                        scn04.append(f"{label}: down at call {j} ({drule}), up at call {i} ({rule})")
                        break

        # SCN-01: unfloored cheap/mid calls in a task whose tool calls touch a matching path.
        sessions = sorted((trial_dir / "agent" / "pi" / "sessions").glob("*.jsonl"))
        hits: list[tuple[datetime | None, str, str]] = []
        for s in sessions:
            for t, p in touched_paths(s, before):
                low = p.lower()
                w = next((w for w in WORDS if w in low), None)
                if w:
                    hits.append((t, w, p))
        if not hits:
            continue
        first = min((t for t, _, _ in hits if t), default=None)
        unfloored = [r for r in recs if (r.get("chosen") or {}).get("tier") in ("cheap", "mid")
                     and not (r.get("policy") or {}).get("floor")]
        after = [r for r in unfloored if first and (ts(r.get("ts")) or first) >= first]
        words = sorted({w for _, w, _ in hits})
        sample = sorted({p for _, _, p in hits})[:4]
        if unfloored:
            scn01_any.append(f"{label}: {len(unfloored)} unfloored cheap/mid calls; words {words}; paths e.g. {sample}")
        if after:
            scn01_after.append(f"{label}: {len(after)} after the first touch")

    # SCN-02 and SCN-05: provider text in raw records (not our write-ups).
    scn02: list[str] = []
    scn05: list[str] = []
    for root in (REPO / "runs", REPO / "docs" / "evidence"):
        for f in root.rglob("*"):
            if not f.is_file() or f.suffix not in TEXT_SUFFIXES:
                continue
            try:
                text = f.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            rel = f.relative_to(REPO).as_posix()
            if SCN02.search(text):
                scn02.append(rel)
            m = SCN05.search(text)
            if m:
                scn05.append(f"{rel}: {m.group(0)[:80]}")

    def show(name: str, items: list[str], note: str = "") -> None:
        print(f"{name}: {'HAPPENED' if items else 'not seen'} ({len(items)}){note}")
        for x in items[: (len(items) if a.verbose else 5)]:
            print(f"    {x}")

    print(f"Records before {a.before}; {routed_trials} routed trials in runs/.\n")
    show("SCN-01 floor gap (test as written: any unfloored cheap/mid call in the task)", scn01_any)
    show("SCN-01 (narrower: only calls after the first touch)", scn01_after)
    show("SCN-02 daily free quota", sorted(set(scn02)))
    show("SCN-03 direct_request event", scn03)
    show("SCN-04 down-up thrash within 6 calls (any rule)", scn04)
    show("SCN-05 spend or billing refusal", scn05)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
