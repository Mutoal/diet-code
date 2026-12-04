# Platform: GitLab

Same abstract operations, mapped to the `glab` CLI.

| Operation | Command |
| --- | --- |
| List findings | `glab issue list --label diet:hypothesis --all` |
| Open issue | `glab issue create --title ... --description ... --label diet:hypothesis` |
| Create sub-issue | Work items with child tasks, or epics on higher tiers |
| Comment | `glab issue note N --message ...` |
| Change label | `glab issue update N --label diet:confirmed --unlabel diet:hypothesis` |
| Open MR | `glab mr create --title ... --description ... --label diet-code` |
| Review | `glab mr approve N` / `glab mr note N --message ...` |

Labels and permissions are the same as in `github.md`.
