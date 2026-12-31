#!/usr/bin/env python3
"""
lock_settings.py: write down the calibrated settings, once, so every recording uses them.

=============================================================================
WHY THIS EXISTS
=============================================================================
Calibration (experiment P-1) ends with one number that must never change
again: the modulation depth that makes the apparatus as hard to decode as the
neural data. Until 31 December 2026 that number lived only in the research
log. `run_campaign.py`, which records the overnight campaigns, started each
session without passing it on, so every campaign would have been recorded at
the program's built-in starting depth, whatever calibration had found, with
nothing in any output to say so.

This program writes the calibrated settings to a small file, one per
apparatus configuration:

    physical/data/settings/A.json      the baseline apparatus
    physical/data/settings/B.json      ... and so on for P-7

`run_session.py` reads that file for every experiment session and refuses to
record if it is missing, or if a setting typed on the command line disagrees
with it. Calibration sessions do not read it, because they are how the
numbers are found.

The file is committed to GitHub, so the date on which each setting was fixed
is on record.

=============================================================================
HOW TO RUN IT
=============================================================================
When the margin is within 6 degrees of 36.1, with the depth you used:

    python3 physical/code/lock_settings.py --config A --depth 0.0018 \\
        --session 0 --block 7

`--session` and `--block` name the calibration recording that passed, as
evidence. It refuses to overwrite a locked file. If a setting truly has to
change, `--replace --reason "..."` keeps the old values in the file's history,
and the change must also go in the research log as a departure from the plan.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SETTINGS = HERE.parent / "data" / "settings"

# The starting values every program used before calibration. Calibration
# sessions use these unless told otherwise.
BUILTIN = {"depth": 0.00211, "exposure": 8000, "gain": 2.0,
           "patch": 40, "cols": 24, "rows": 16}
KEYS = list(BUILTIN)


def settings_file(config: str) -> Path:
    return SETTINGS / f"{config}.json"


def load(config: str) -> dict | None:
    f = settings_file(config)
    return json.loads(f.read_text()) if f.exists() else None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True, choices=["A", "B", "C", "D"])
    ap.add_argument("--depth", type=float, required=True)
    ap.add_argument("--exposure", type=int, default=BUILTIN["exposure"])
    ap.add_argument("--gain", type=float, default=BUILTIN["gain"])
    ap.add_argument("--patch", type=int, default=BUILTIN["patch"])
    ap.add_argument("--cols", type=int, default=BUILTIN["cols"])
    ap.add_argument("--rows", type=int, default=BUILTIN["rows"])
    ap.add_argument("--session", type=int, required=True,
                    help="the calibration recording whose margin passed")
    ap.add_argument("--block", type=int, required=True)
    ap.add_argument("--replace", action="store_true")
    ap.add_argument("--reason", default="")
    a = ap.parse_args()

    f = settings_file(a.config)
    old = load(a.config)
    if old and not a.replace:
        print(f"REFUSING: {f.relative_to(HERE.parent.parent)} already holds locked settings:")
        print("  " + ", ".join(f"{k}={old['settings'][k]}" for k in KEYS))
        print("Settings fixed by calibration are not changed. If one truly must change,")
        print('add --replace --reason "..." and record it in the research log as a')
        print("departure from the plan.")
        return 1
    if a.replace and not a.reason.strip():
        print('REFUSING: --replace needs --reason "what changed and why".')
        return 1

    record = {
        "config": a.config,
        "settings": {k: getattr(a, k) for k in KEYS},
        "locked_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "evidence": f"calibration recording s{a.session}_b{a.block}",
        "history": (old.get("history", []) + [{k: old[k] for k in
                    ("settings", "locked_at", "evidence")} | {"replaced_because": a.reason}]
                    if old else []),
    }
    SETTINGS.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(record, indent=2) + "\n")
    print(f"locked configuration {a.config}: "
          + ", ".join(f"{k}={record['settings'][k]}" for k in KEYS))
    print(f"wrote {f.relative_to(HERE.parent.parent)}")
    print("Next: write these values in your logbook and the research log, then commit")
    print("and push the file, so the date it was fixed is on record.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
