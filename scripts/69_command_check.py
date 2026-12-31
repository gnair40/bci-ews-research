#!/usr/bin/env python3
"""
69_command_check.py
===================
Does every command written in the documentation actually parse?

WHY
---
`research/RIG_PROCEDURE.md` and the research plan are written so that somebody
who has never seen this project can reproduce it by following them literally. A
command in those documents that the script would reject is not a typo; it is a
replication failure, and the reader has no way to tell the difference between
"I typed it wrong" and "the instructions are wrong".

Written 14 September 2026, after the rig dry run showed the documented rig
commands were wrong in two different ways at once:

    python3 scripts/17_fault_injector.py --participant RIG plan
    python3 scripts/18_reference_decoder.py --participant RIG

The first puts the subcommand after an option that belongs to the subparser, so
argparse rejects it. The second omits the subcommand entirely. Four documented
commands were broken. Nobody had ever run one, because until the dry run there
was no rig data to run them against.

HOW
---
Every ```python3 scripts/...``` line in the documents is extracted and handed to
its own script's argparse, with `parse_args` patched to stop immediately after
parsing. Nothing is executed, no file is read or written, and no analysis runs.
It answers exactly one question: would this command be accepted?

It cannot tell you a command does the right thing. It tells you the reader will
not be stopped at the first line.

Usage: python3 scripts/69_command_check.py
"""
from __future__ import annotations

import argparse
import importlib.util
import io
import re
import shlex
import sys
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

def documents() -> list[str]:
    """Every markdown document that could carry a runnable command.

    This used to be a hardcoded list of four files. That list went stale without
    anything noticing: `research/EXPERIMENTAL_PROCEDURES.md` was written after it
    and never added, so its commands went unchecked, and moving the replication
    steps into `research/REPLICATION_GUIDE.md` silently dropped coverage from 69
    commands to 19. Discovering the documents instead means a new document is
    covered the moment it exists, which is the behaviour a gate needs.
    """
    found = sorted(str(q.relative_to(REPO)) for q in (REPO / "research").glob("*.md"))
    found += sorted(str(q.relative_to(REPO)) for q in (REPO / "reports").glob("*.md"))
    # The physical-validation phase's own documents. Added when that phase got
    # its build manual and code index; without this line its commands would have
    # gone unchecked, which is the exact failure the docstring above describes.
    found += sorted(str(q.relative_to(REPO))
                    for q in (REPO / "physical" / "docs").glob("*.md"))
    found += sorted(str(q.relative_to(REPO))
                    for q in (REPO / "physical" / "data").glob("*.md"))
    found += sorted(str(q.relative_to(REPO))
                    for q in (REPO / "physical").glob("*.md"))
    return ["README.md"] + found


DOCS = documents()

# Commands carrying a placeholder rather than a real argument. `$` covers a
# shell variable such as the `$i` of a documented `for` loop: that is a template
# by construction, and the loop around it is what a reader actually runs.
PLACEHOLDER = re.compile(r"[\[\]<>{}$]|PATH|NAME|\.\.\.")


class _Parsed(Exception):
    """Raised once argparse has accepted the arguments."""


# Modules that exist only on the Raspberry Pi. Stubbing them lets the argument
# parsing of rig/*.py be checked on a machine with no camera and no display,
# which is where this check actually runs. The stub never gets used for anything
# else: parse_args raises before the first hardware call.
HARDWARE_ONLY = ("pygame", "pygame.surfarray", "picamera2")


class _Stub:
    def __getattr__(self, _):
        return _Stub()

    def __call__(self, *a, **k):
        return _Stub()


def _stub_hardware() -> dict:
    saved = {}
    for name in HARDWARE_ONLY:
        saved[name] = sys.modules.get(name)
        sys.modules[name] = _Stub()
    return saved


def _unstub(saved: dict) -> None:
    for name, mod in saved.items():
        if mod is None:
            sys.modules.pop(name, None)
        else:
            sys.modules[name] = mod


def _check_module_level(rel: str, parts: list[str]) -> tuple[bool, str]:
    """For a script that parses its arguments at import time and has no main().

    rig/stimulus.py and rig/capture.py are written that way -- argparse runs as
    the file is read, then the program starts. So the only way to test whether
    they accept a command is to set argv, arrange for parse_args to stop the
    program the moment it succeeds, and then import the file fresh.
    """
    real = argparse.ArgumentParser.parse_args

    def stop(self, *a, **k):
        real(self, *a, **k)
        raise _Parsed

    _with_physical_path()
    saved_argv = sys.argv
    saved_mods = _stub_hardware()
    argparse.ArgumentParser.parse_args = stop
    try:
        sys.argv = parts
        spec = importlib.util.spec_from_file_location("_cmdcheck_tmp", REPO / rel)
        mod = importlib.util.module_from_spec(spec)
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            spec.loader.exec_module(mod)
        return True, "module never called parse_args"
    except _Parsed:
        return True, ""
    except SystemExit as e:
        return False, f"argparse rejected it (exit {e.code})"
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"[:100]
    finally:
        argparse.ArgumentParser.parse_args = real
        sys.argv = saved_argv
        _unstub(saved_mods)
        sys.modules.pop("_cmdcheck_tmp", None)


PHYSICAL_CODE = str(REPO / "physical" / "code")


def _with_physical_path() -> None:
    """physical/code/*.py do `import monitor`, their own shared core.

    That works when the script is run directly, because Python puts a script's
    own folder on the import path. Importing them from here does not, so the
    folder is added explicitly.
    """
    if PHYSICAL_CODE not in sys.path:
        sys.path.insert(0, PHYSICAL_CODE)


_MODULES: dict[str, object] = {}


def _module(rel: str):
    """Import a numbered script once and cache it.

    Using importlib rather than runpy matters: runpy re-executes the whole file
    for every command, which on this many commands takes minutes. Importing once
    and calling main() with a patched argv is the same test, far faster.
    """
    if rel not in _MODULES:
        _with_physical_path()
        name = Path(rel).stem
        spec = importlib.util.spec_from_file_location(name, REPO / rel)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            spec.loader.exec_module(mod)
        _MODULES[rel] = mod
    return _MODULES[rel]


def check(cmd: str) -> tuple[bool, str]:
    # shlex, not split(): a documented --note "two words" is ONE argument, and
    # splitting on whitespace turned a correct command into a false failure.
    try:
        parts = shlex.split(cmd)
    except ValueError as e:
        return False, f"unbalanced quotes: {e}"
    rel = parts[0]
    if not (REPO / rel).exists():
        return False, f"no such script: {rel}"

    src = (REPO / rel).read_text()
    takes_args = "ArgumentParser" in src

    if not takes_args:
        # No argparse at all. The script accepts nothing, so the only way the
        # command can be wrong is if it was written with arguments. Do NOT call
        # main() here -- for these scripts that would run the whole analysis.
        extra = parts[1:]
        if extra:
            return False, f"script takes no arguments but was given {extra}"
        return True, ""

    if "def main(" not in src:
        return _check_module_level(rel, parts)

    try:
        mod = _module(rel)
    except Exception as e:
        return False, f"import failed: {type(e).__name__}: {e}"[:100]
    if not hasattr(mod, "main"):
        return True, "no main(); nothing to parse"

    real = argparse.ArgumentParser.parse_args

    def stop(self, *a, **k):
        real(self, *a, **k)
        raise _Parsed

    argv, err = sys.argv, io.StringIO()
    argparse.ArgumentParser.parse_args = stop
    try:
        sys.argv = parts
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            mod.main()
        return True, "main() never called parse_args"
    except _Parsed:
        return True, ""
    except SystemExit:
        msg = err.getvalue().strip().split("\n")[-1] if err.getvalue() else "rejected"
        return False, msg[:100]
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"[:100]
    finally:
        argparse.ArgumentParser.parse_args = real
        sys.argv = argv


# The branch every documented clone must switch to until it is merged into
# `main`. See research/CONSOLIDATION_2026-11-10.md.
CANONICAL_BRANCH = "claude/consolidated-2026-11-10"


def check_clone_lands_on_the_work() -> list[str]:
    """Does the reader's first command leave them with a FROZEN preregistration?

    Added 24 September 2026, and **delete it when the branch is merged into
    `main`.** It enforces a temporary workaround, not a permanent rule.

    `main` works. It is the project as of 21 September 2026 and a plain clone
    of it runs. What it does not yet carry is the frozen preregistration and
    the work after it, which sits on a branch awaiting merge. Recording data
    against an unfrozen preregistration is the one thing this phase must not
    do, so while that gap exists every documented `git clone` is followed by a
    `git checkout`, and this check stops that line being dropped from one
    document while it is still needed.

    An honest note on how this check came to be written. Its first version
    claimed `main` held only four files from 16 August. That was false: it
    described a stale *local* ref that had never been fetched in that session,
    not the repository. The error was caught by actually cloning the
    repository and looking — the same method that had just found a real bug in
    the dry-run chain, and the reason the conclusion was wrong is that the
    first time, the looking was skipped.
    """
    print("\nTHE FIRST COMMAND — does `git clone` land on the frozen prereg?")
    # Added 12 December 2026. The first version of this check only asked that
    # SOME `git checkout` followed each clone. The line it protected kept naming
    # a branch that had been superseded on 10 November, whose build guide wired
    # the stepper motor to the wrong pins, and the check passed for a month.
    # It now asks for the branch by name.
    branch = CANONICAL_BRANCH
    problems: list[str] = []
    rx = re.compile(r"git clone \S*bci-ews-research[^\n]*\n((?:[^\n]*\n){0,4})")
    for doc in sorted({d for d in DOCS} | {"physical/docs/12_RUNBOOK.md"}):
        p = REPO / doc
        if not p.exists():
            continue
        text = p.read_text()
        for m in rx.finditer(text):
            if f"git checkout {branch}" not in m.group(1):
                problems.append(f"{doc}: a documented `git clone` is not "
                                f"followed by `git checkout {branch}`")
                print(f"   FAIL  {doc}")
                print("         `git clone` here leaves the reader on `main`,")
                print("         which does not yet carry the FROZEN")
                print("         preregistration. Data must not be recorded")
                print("         against a draft.")
    if not problems:
        print(f"   ok    every documented clone is followed by `git checkout {branch}`")
        print("         (delete this check once the work is merged to `main`)")
    return problems


def main() -> int:
    found: dict[str, list[str]] = {}
    for doc in DOCS:
        p = REPO / doc
        if not p.exists():
            continue
        # `rig/` is included as well as `scripts/`. It was omitted at first, and
        # that omission hid a broken command in the build manual: a documented
        # invocation of rig/to_mat.py used --npy/--stim/--out, none of which that
        # program accepts. A reader would have been stopped dead by it.
        for c in re.findall(
                r"python3 ((?:scripts|rig|physical/code)/\S+\.py[^\n`]*)",
                p.read_text()):
            # Strip shell continuations and chaining: a documented line like
            # "python3 scripts/61_x.py && \" is one command plus shell syntax.
            c = re.split(r"\s*(?:&&|\|\||;|\|)\s*", c.strip())[0]
            c = re.split(r"\s+#", c)[0]          # drop trailing shell comments
            c = c.rstrip("\\").strip()
            # A trailing & runs the command in the background; it is shell
            # syntax, not an argument to the script (added 31 December 2026).
            c = re.sub(r"\s+&$", "", c)
            if c:
                found.setdefault(c, []).append(doc)

    checked = skipped = bad = 0
    print(f"{'command':<70} result")
    print("-" * 96)
    for cmd in sorted(found):
        if PLACEHOLDER.search(cmd):
            skipped += 1
            continue
        ok, why = check(cmd)
        checked += 1
        if not ok:
            bad += 1
            print(f"{cmd[:68]:<70} REJECTED")
            print(f"{'':<70} {why}")
            print(f"{'':<70} in {', '.join(found[cmd])}")
    print("-" * 96)
    print(f"{checked} commands checked, {skipped} skipped as templates, {bad} rejected")

    clone_problems = check_clone_lands_on_the_work()

    if bad:
        print("\nFAIL — a reader following these documents literally would be "
              "stopped by the command above.")
        return 1
    if clone_problems:
        print(f"\nFAIL — {len(clone_problems)} document(s) tell the reader to "
              "clone and then leave them on a branch")
        print("       whose preregistration is still a draft.")
        return 1
    print("\nPASS — every documented command is accepted by its own script, and")
    print("       every documented clone lands on the frozen preregistration.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
