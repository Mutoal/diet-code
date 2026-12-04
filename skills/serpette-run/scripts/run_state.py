#!/usr/bin/env python3
"""Keep .serpette/state.json between runs that each start from a fresh checkout (an agent in the
cloud, a scheduled job).

  run_state.py restore   before the run type is decided: fetch the saved state, if there is any
  run_state.py save      after a run, and after a skip: store it

The state is on its own branch, `serpette-state`, in the target repository: `state.json`, which the
scripts read, and a `README.md` saying the same thing for a person. Saving builds the commit
without touching the working folder or the checked-out branch, so it can run at any point. No
saved state is not an error: change_budget.py then decides from what is on disk, or on a full run.
On `platform: local` both commands do nothing, because there nothing leaves the machine.
Run from the root of the target repository. Needs permission to push that one branch.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

from serpette_config import load_config

STATE = Path(".serpette/state.json")
BRANCH = "serpette-state"
IDENTITY = {"GIT_AUTHOR_NAME": "serpette", "GIT_AUTHOR_EMAIL": "serpette@users.noreply.github.com",
            "GIT_COMMITTER_NAME": "serpette", "GIT_COMMITTER_EMAIL": "serpette@users.noreply.github.com"}


def git(*args, feed=None):
    return subprocess.run(["git", *args], capture_output=True, text=True, input=feed, env={**IDENTITY, **os.environ})


def must(*args, feed=None):
    done = git(*args, feed=feed)
    if done.returncode != 0:
        sys.exit(f"run_state.py: git {args[0]} failed: {(done.stderr.strip().splitlines() or ['no message'])[0]}")
    return done.stdout.strip()


def fetch(remote):
    """The saved commit, or None when the branch is not there."""
    if git("fetch", "-q", remote, BRANCH).returncode != 0:
        return None
    return must("rev-parse", "FETCH_HEAD")


def restore(remote):
    saved = fetch(remote)
    shown = git("show", f"{saved}:state.json") if saved else None
    if not shown or shown.returncode != 0:
        kept = f"keeping {STATE} as it is" if STATE.exists() else "the next run is a full run"
        print(f"no saved state on {remote}/{BRANCH}: {kept}")
        return
    STATE.parent.mkdir(exist_ok=True)
    STATE.write_text(shown.stdout)
    print(f"restored {STATE} from {remote}/{BRANCH} at {saved[:7]}")


def page(state):
    """The state for a person. Built from the state alone, so an unchanged state gives an unchanged branch."""
    commit, carried = state.get("last_run_commit"), state.get("carried_over")
    last = f"{state['last_run_date']} ({state.get('last_run_type', 'type not recorded')})" if state.get("last_run_date") else "none yet"
    return "\n".join([
        "# serpette run state", "",
        "Written by serpette after each run, so that the next one knows where the last one stopped.",
        "The scripts read `state.json`; this page says the same thing for a person. Do not edit either.", "",
        f"- Last run: {last}",
        f"- Scanned up to: {f'`{commit[:7]}`' if commit else 'nothing yet'}",
        f"- Last full run: {state.get('last_full_run_date', 'none yet')}",
        "- Changed lines carried over from quiet days: "
        + (f"{carried.get('lines')} (counted {carried.get('checked')})" if carried else "none"), ""])


def save(remote):
    if not STATE.exists():
        print(f"nothing to save: {STATE} does not exist")
        return
    try:
        state = json.loads(STATE.read_text())
    except ValueError:
        sys.exit(f"run_state.py: {STATE} is not valid JSON, so it is not saved")
    blob = must("hash-object", "-w", str(STATE))
    readme = must("hash-object", "-w", "--stdin", feed=page(state))
    tree = must("mktree", feed=f"100644 blob {readme}\tREADME.md\n100644 blob {blob}\tstate.json\n")
    parent = fetch(remote)
    if parent and must("rev-parse", f"{parent}^{{tree}}") == tree:
        print(f"unchanged since {parent[:7]}: nothing pushed")
        return
    commit = must("commit-tree", tree, *(["-p", parent] if parent else []), "-m", "serpette run state")
    must("push", "-q", remote, f"{commit}:refs/heads/{BRANCH}")
    print(f"saved {STATE} to {remote}/{BRANCH} at {commit[:7]}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["restore", "save"])
    args = parser.parse_args()
    if load_config()["platform"] == "local":
        print("platform local: the state stays on disk, nothing to restore or save")
        return
    (restore if args.command == "restore" else save)("origin")


if __name__ == "__main__":
    main()
