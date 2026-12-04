# Platform: GitHub

Skills speak in abstract operations. This file maps them to the `gh` CLI. An MCP server for GitHub works too if available.

| Operation | Command |
| --- | --- |
| List findings | `gh issue list --label serpette:hypothesis,serpette:confirmed --state all --json number,title,labels,state` |
| Open issue | `gh issue create --title ... --body-file ... --label serpette:hypothesis` |
| Create sub-issue | GitHub sub-issues: `gh api` on the issue's sub_issues endpoint, or link with "Part of #N" if unavailable |
| Comment | `gh issue comment N --body-file ...` |
| Change label | `gh issue edit N --add-label serpette:confirmed --remove-label serpette:hypothesis` |
| Open PR | `gh pr create --title ... --body-file ... --label serpette` |
| Review | `gh pr review N --approve` / `--request-changes --body-file ...` |

## Questions for a person

The list (`../questions.md`) is the body of the one open issue labelled `serpette:questions`. People answer by ticking a box in the issue or by commenting `Q-<id>: <answer>`.

- Start of run, and again just before writing back so a tick made during the run is not lost: `gh issue view N --json body -q .body > .serpette/q-body.md`, `gh issue view N --json comments -q '.comments[].body' > .serpette/q-comments.txt`, then `python scripts/questions.py pull --body .serpette/q-body.md --comments .serpette/q-comments.txt`.
- `status` needs the waiting findings: `--needs-human "$(gh issue list --label serpette:needs-human --state open --json number -q '[.[].number|tostring]|join(",")')"`.
- End of run: `gh issue edit N --body-file .serpette/questions.md`, or `gh issue create --title "serpette: questions for a person" --label serpette:questions --body-file .serpette/questions.md` when there is no such issue and the file has a question.

## Labels (state machine)

`serpette:hypothesis` -> `serpette:confirmed` | `serpette:rejected` -> `serpette:specified` -> `serpette:in-progress` -> `serpette:verified` | `serpette:blocked`

`serpette:blocked` means verification failed. No new execute work starts while a blocked issue is open.

`serpette:fast-lane` marks an issue opened from `scripts/fast_lane.py`. It starts at `serpette:specified` and follows the same path from there.

`serpette:needs-human` goes alongside `serpette:confirmed` when the fix would change what the system does or reports. It gets a plan and then waits for a person.

## Permissions per phase

- scan, triage, investigate: read code, write issues. No push.
- execute: push a branch, open a PR. Cannot merge or edit acceptance criteria.
- verify: comment and review. A human merges (branch protection).

The agent files in `agents/` limit each phase's tools, which prevents accidental edits. They are not a security boundary: an agent with a shell can still write files. The guarantees that hold are the token permissions above, the frozen-test hash checked by the verifier, and branch protection.
