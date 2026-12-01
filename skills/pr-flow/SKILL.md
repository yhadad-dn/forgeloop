---
name: pr-flow
description: >
  Turns your real, committed work into pull requests, paced through the day so that
  your GitHub user shows 8-12 PRs a day. It reads only commits you wrote, never
  invents changes, and never uses the default branch as a PR head. Invoke with:
  /forgeloop:pr-flow scan | plan | open | report. Also use when the user asks to
  open PRs for work already done, or to see how many PRs they opened today.
---

# pr-flow

The tool is `pr_flow.py`, next to this file. Run it with:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/pr-flow/pr_flow.py" <command>
```

| Command | What it does |
|---|---|
| `scan` | Lists branches with your commits and no PR, in all repos under the configured roots. |
| `plan` | Same, limited to what the random wait allows right now (one PR). |
| `open` | Dry run. Add `--yes` to push the branches and open the PRs. |
| `open --split --yes` | Also makes one branch per unpushed commit on the default branch, and opens a PR for each. |
| `report` | Shows PRs opened today at GitHub user level (all repos), and the real work still waiting. |

`--all` ignores the random wait. The daily maximum still applies.

## Automatic mode (cron)

Opt in with `{"enabled": true}` in `~/.claude/forgeloop/pr-flow.json`. Then the SessionStart hook
`hooks/pr_flow_tick.py` installs the cron line below by itself and keeps it current after a plugin
update. Set `FORGELOOP_PR_FLOW=off` to stop it, and remove the `# pr-flow` line from `crontab -e`.

`open --auto` is for cron. Outside the window, or before the next random time, it exits at once
(no scan, no network). Otherwise it splits recent unpushed commits, opens **one** PR, and picks a new
random wait of 45-110 minutes (`gap_minutes`). Run it every 15 minutes:

```cron
*/15 * * * * /usr/bin/python3 /path/to/forgeloop/skills/pr-flow/pr_flow.py open --auto >> ~/.claude/forgeloop/pr-flow.log 2>&1
```

Remove the line from `crontab -e` to stop. With a 45-110 minute wait (average 77) in a 10-hour window,
expect about 6-8 PRs a day, and only when there is real work. For more, narrow `gap_minutes` or widen `window`.

## Rules

- Real work only. Every PR comes from commits written by the git user. If there is no
  real work, the tool opens nothing. It does not add or remove documentation lines to fill the count.
- The default branch is never pushed and never used as a PR head.
- Show the plan to the user and get a clear yes before you run with `--yes`.
- `--split` leaves the local default branch unchanged. A commit that does not apply
  alone is skipped and reported.

## How to get more real PRs

Commit and push small, separate changes. One logical change for each branch gives one PR.
Use `--split` on commits that are independent.

## Config

`~/.claude/forgeloop/pr-flow.json` (all keys optional):
`roots` (default `~/research`), `target_min` (8), `target_max` (12), `window` ([9, 19] local hours),
`recent_days` (3: older branches and commits are ignored), `max_branch_commits` (15: bigger branches are reported, not opened),
`skip_branch_patterns` (backup, tmp, scratch).
A scan runs `git fetch origin` in each repo first. Repos without `user.email` or a GitHub `origin` are skipped.
`gap_minutes` ([45, 110]) is the random wait between two PRs. `target_max` is the daily cap.

