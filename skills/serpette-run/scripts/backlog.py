#!/usr/bin/env python3
"""What earlier runs left behind, and what this run should work on. No model involved.

  backlog.py                    close what a person merged, then print the state of the tracker
  backlog.py take --run-type T  also promote ledger items into hypothesis issues to fill the
                                run's slots, and print the work list the orchestrator follows

Local platform only: reads and writes .serpette/issues, pulls and reviews. Run from the
root of the target repository, on the base branch.

Slots per run: `max_deep_dives`, or `quiet_day_backlog` on a backlog run. They are filled in
a fixed order: findings an earlier run left part-way (furthest along first), then hypotheses
triage opened this run, then the ledger queue from the top. Nothing is taken while an issue
is blocked or `max_open_pulls` branches are waiting for a person to merge, and a queue item
that touches a file an unmerged branch changes waits for that branch.
"""
import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

from serpette_config import load_config

STATE = Path(".serpette")
STAGES = [("serpette:verified", None), ("serpette:in-progress", "verify"), ("serpette:specified", "execute"),
          ("serpette:planned", "specify"), ("serpette:confirmed", "plan"), ("serpette:hypothesis", "investigate")]
PATH_TOKEN = re.compile(r"[\w.-]+(?:/[\w.-]+)*\.[A-Za-z]\w*")
QUEUE_HEADING = re.compile(r"queue|beyond the cap", re.I)


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True)


def load(folder):
    """Files with a `---` header, as dicts with the header fields, `path` and `body`."""
    items = []
    for path in sorted((STATE / folder).glob("*.md")):
        parts = path.read_text().split("---", 2)
        if len(parts) < 3:
            continue
        item = {"path": path, "body": parts[2]}
        for line in parts[1].splitlines():
            key, sep, value = line.partition(":")
            if sep:
                item[key.strip()] = value.strip()
        item["labels"] = [l.strip() for l in item.get("labels", "").strip("[]").split(",") if l.strip()]
        items.append(item)
    return items


def set_field(item, key, value):
    """Rewrite one header line and nothing else."""
    head, body = item["path"].read_text().split("---", 2)[1:]
    head = re.sub(rf"(?m)^{key}:.*$", f"{key}: {value}", head, count=1)
    item["path"].write_text(f"---{head}---{body}")
    item[key] = value


def files_in(text, tracked):
    """Tracked files a text names, by full path or by a unique ending such as `app/units.py`."""
    found = set()
    for token in set(PATH_TOKEN.findall(text)):
        matches = [t for t in tracked if t == token or t.endswith("/" + token)]
        if len(matches) == 1:
            found.add(matches[0])
    return found


def merged(branch, base):
    """True when the base has the branch's commits, or its content (a squash merge)."""
    if git("merge-base", "--is-ancestor", branch, base).returncode == 0:
        return True
    files = git("diff", "--name-only", f"{base}...{branch}").stdout.split()
    return bool(files) and git("diff", "--quiet", base, branch, "--", *files).returncode == 0


def queue(ledgers):
    """Numbered items under the ledger's queue heading, in order, minus those already promoted."""
    items = []
    for ledger in ledgers:
        for section in re.split(r"(?m)^(?=## )", ledger["body"]):
            if not QUEUE_HEADING.search(section.split("\n", 1)[0]):
                continue
            for match in re.finditer(r"(?ms)^(\d+)\. (.*?)(?=^\d+\. |^## |\Z)", section):
                text = match.group(2).strip()
                if text.startswith("Promoted to issue"):
                    continue
                bold = re.match(r"\*\*(.+?)\*\*", text)
                title = (bold.group(1) if bold else text.split(". ")[0]).strip(" .")[:90]
                items.append({"ledger": ledger, "number": match.group(1), "title": title, "text": text,
                              "raw": match.group(0)})
    return items


def survey(write):
    cfg = load_config()
    base = git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    tracked = git("ls-files").stdout.split()
    issues, pulls = load("issues"), load("pulls")
    by_id = {i.get("id"): i for i in issues}
    today = dt.date.today().isoformat()
    out = {"base": base, "merged_now": [], "waiting_for_merge": [], "branch_missing": []}

    busy = {}  # file -> unmerged branch that changes it
    for pull in pulls:
        if pull.get("status") != "open":
            continue
        branch, number = pull.get("branch", ""), pull.get("issue", "")[:3] if pull.get("issue", "")[:3].isdigit() else ""
        if git("rev-parse", "--verify", "-q", branch).returncode != 0:
            out["branch_missing"].append({"issue": number, "branch": branch})
        elif merged(branch, pull.get("base") or base):
            out["merged_now"].append({"issue": number, "branch": branch})
            if write:
                set_field(pull, "status", "merged")
                for issue in issues:
                    if issue.get("state") == "open" and number in (issue.get("id"), issue.get("parent")):
                        set_field(issue, "state", "closed")
                        with issue["path"].open("a") as handle:
                            handle.write(f"\n### sync, {today}\n{branch} is merged into {base}. Closed.\n")
            pull["status"] = "merged"
        else:
            changed = git("diff", "--name-only", f"{base}...{branch}").stdout.split()
            busy.update({f: branch for f in changed if not f.endswith(".md")})  # docs are docs-sync's, and merge easily
            out["waiting_for_merge"].append({"issue": number, "branch": branch, "files": changed})
    has_pull = {p.get("issue", "")[:3] for p in pulls}
    done = {p.get("issue", "")[:3] for p in pulls if p.get("status") == "merged"}

    opened = [i for i in issues if i.get("state") == "open" and i.get("id") not in done
              and i.get("parent") not in done]
    label = lambda name: [{"issue": i["id"], "title": i.get("title", "")} for i in opened if name in i["labels"]]  # noqa: E731
    out["blocked"], out["waiting_for_person"] = label("serpette:blocked"), label("serpette:needs-human")
    out["rejected"] = [{"issue": i["id"], "title": i.get("title", "")} for i in issues if "serpette:rejected" in i["labels"]]

    resume = []
    for issue in opened:
        step = "serpette:specified" in by_id.get(issue.get("parent"), {}).get("labels", [])  # a Mikado step of a spec
        if step or set(issue["labels"]) & {"serpette:blocked", "serpette:needs-human", "serpette:ledger", "serpette:rejected"}:
            continue
        phase = next((p for l, p in STAGES if l in issue["labels"]), None)
        if phase == "plan" and issue.get("parent"):
            phase = "specify"  # split off by the planner from a finding that waits for a person: its plan exists
        if phase == "execute" and issue["id"] in has_pull:
            phase = "verify"
        if phase and not (STATE / "reviews" / f"{issue['id']}.md").exists():
            resume.append({"issue": issue["id"], "title": issue.get("title", ""), "start_at": phase})
    order = [p for _, p in STAGES]
    out["in_flight"] = sorted(resume, key=lambda r: (order.index(r["start_at"]), r["issue"]))

    ledgers = [i for i in opened if "serpette:ledger" in i["labels"]]
    out["ledger"] = [l["id"] for l in ledgers]
    out["queue"], out["queue_waiting_on_branch"], entries = [], [], []
    for item in queue(ledgers):
        clash = sorted({busy[f] for f in files_in(item["text"], tracked) if f in busy})
        if clash:
            out["queue_waiting_on_branch"].append({"item": item["number"], "title": item["title"], "branch": clash})
        else:
            out["queue"].append({"item": item["number"], "title": item["title"]})
            entries.append(item)
    out["problems"] = [f"{len(ledgers)} open ledger issues ({', '.join(out['ledger'])}): merge them into {out['ledger'][0]}"] \
        if len(ledgers) > 1 else []
    if ledgers and not out["queue"] and not out["queue_waiting_on_branch"] and not any(
            QUEUE_HEADING.search(l) for ledger in ledgers for l in ledger["body"].splitlines() if l.startswith("## ")):
        out["problems"].append(f"ledger {out['ledger'][0]} has no `## Queue` section with numbered items")

    if out["blocked"]:
        out["stopped"] = "an issue is blocked: no new work until it is cleared"
    elif len(out["waiting_for_merge"]) >= cfg["max_open_pulls"]:
        out["stopped"] = f"{len(out['waiting_for_merge'])} branches wait for a person to merge (max_open_pulls)"
    out["available"] = 0 if "stopped" in out else len(out["in_flight"]) + len(out["queue"])
    return out, cfg, issues, entries


def take(out, cfg, issues, entries, run_type):
    slots = cfg["quiet_day_backlog"] if run_type == "backlog" else cfg["max_deep_dives"]
    if "stopped" in out:
        slots = 0
    work = out["in_flight"][:slots]
    number = max([int(i["id"]) for i in issues if i.get("id", "").isdigit()], default=0)
    today = dt.date.today().isoformat()
    for item in entries[:max(slots - len(work), 0)]:
        number += 1
        ident, ledger = f"{number:03d}", item["ledger"]
        slug = re.sub(r"[^a-z0-9]+", "-", item["title"].lower()).strip("-")[:40].strip("-")
        (STATE / "issues" / f"{ident}-{slug}.md").write_text(
            f"---\nid: {ident}\ntitle: {item['title']}\nlabels: [serpette:hypothesis]\nstate: open\nparent:\n---\n\n"
            f"{item['text']}\n\nPromoted from ledger issue {ledger['id']}, queue item {item['number']}, on {today}.\n\n"
            "## Comments\n")
        ledger["path"].write_text(ledger["path"].read_text().replace(
            item["raw"], f"{item['number']}. Promoted to issue {ident} on {today}: {item['title']}\n\n", 1))
        work.append({"issue": ident, "title": item["title"], "start_at": "investigate"})
    out["queue"] = out["queue"][max(slots - len(out["in_flight"][:slots]), 0):]
    out.update(run_type=run_type, slots=slots, work=work)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", nargs="?", choices=["take"])
    parser.add_argument("--run-type", choices=["backlog", "incremental", "full"])
    args = parser.parse_args()
    if load_config()["platform"] != "local":
        sys.exit("backlog.py reads the local tracker only; on other platforms list the serpette: issues yourself")
    if args.command == "take" and not args.run_type:
        parser.error("take needs --run-type")
    out, cfg, issues, entries = survey(write=True)
    if args.command == "take":
        take(out, cfg, issues, entries, args.run_type)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
