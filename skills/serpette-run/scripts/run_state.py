#!/usr/bin/env python3
"""Keep .serpette/state.json between runs that each start from a fresh checkout (a scheduled job).

  run_state.py restore   before the run type is decided: fetch the saved state, if there is any
  run_state.py save      after a run, and after a skip: store it

The state is one file on its own branch, `serpette-state`, in the target repository. Saving builds
the commit without touching the working folder or the checked-out branch, so it can run at any
point. No saved state is not an error: change_budget.py then decides on a full run.
Run from the root of the target repository. Needs permission to push that one branch.
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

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
        print(f"no saved state on {remote}/{BRANCH}: the next run is a full run")
        return
    STATE.parent.mkdir(exist_ok=True)
    STATE.write_text(shown.stdout)
    print(f"restored {STATE} from {remote}/{BRANCH} at {saved[:7]}")


def save(remote):
    if not STATE.exists():
        print(f"nothing to save: {STATE} does not exist")
        return
    blob = must("hash-object", "-w", str(STATE))
    tree = must("mktree", feed=f"100644 blob {blob}\tstate.json\n")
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
    parser.add_argument("--remote", default="origin")
    args = parser.parse_args()
    (restore if args.command == "restore" else save)(args.remote)


if __name__ == "__main__":
    main()
