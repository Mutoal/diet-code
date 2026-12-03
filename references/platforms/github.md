# Platform: GitHub

Skills speak in abstract operations. This file maps them to the `gh` CLI. An MCP server for GitHub works too if available.

| Operation | Command |
| --- | --- |
| List findings | `gh issue list --label diet:hypothesis,diet:confirmed --state all --json number,title,labels,state` |
| Open issue | `gh issue create --title ... --body-file ... --label diet:hypothesis` |
| Create sub-issue | GitHub sub-issues: `gh api` on the issue's sub_issues endpoint, or link with "Part of #N" if unavailable |
| Comment | `gh issue comment N --body-file ...` |
| Change label | `gh issue edit N --add-label diet:confirmed --remove-label diet:hypothesis` |
| Open PR | `gh pr create --title ... --body-file ... --label diet-code` |
| Review | `gh pr review N --approve` / `--request-changes --body-file ...` |

## Labels (state machine)

`diet:hypothesis` -> `diet:confirmed` | `diet:rejected` -> `diet:specified` -> `diet:in-progress` -> `diet:verified`

## Permissions per phase

- scan, triage, investigate: read code, write issues. No push.
- execute: push a branch, open a PR. Cannot merge or edit acceptance criteria.
- verify: comment and review. A human merges (branch protection).
