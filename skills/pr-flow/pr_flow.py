#!/usr/bin/env python3
"""pr_flow: turn real, already-committed work into pull requests, paced through the day.

Rules built into the tool:
  * It only uses commits that the current git user wrote. It never invents changes.
  * It never pushes to, or opens a PR from, the default branch.
  * It is a dry run unless you pass --yes.
  * The count of PRs is read at GitHub user level (all repos), not per repo.

Commands: scan | plan | open [--yes] [--all] [--split] | report
"""

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

CONFIG_PATH = Path(os.environ.get("PR_FLOW_CONFIG", Path.home() / ".claude/forgeloop/pr-flow.json"))
GH = os.environ.get("PR_FLOW_GH", "gh")
DEFAULTS = {
    "roots": [str(Path.home() / "research")],
    "target_min": 8,
    "target_max": 12,
    "window": [9, 19],  # local hours in which PRs are opened
    "max_commits_per_split": 20,
    "gap_minutes": [45, 110],  # random wait between two PRs (the daily maximum still applies)
    "state_file": str(Path.home() / ".claude/forgeloop/pr-flow-state.json"),
    "recent_days": 3,  # only branches whose newest commit is this recent
    "max_branch_commits": 15,  # bigger branches are reported, not opened: split them first
    "skip_branch_patterns": ["backup", "tmp", "scratch"],
}


def run(cmd, cwd=None, check=True):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if check and p.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd)} failed: {p.stderr.strip()}")
    return p.stdout.strip() if p.returncode == 0 else None


def load_config():
    cfg = dict(DEFAULTS)
    if CONFIG_PATH.exists():
        cfg.update(json.loads(CONFIG_PATH.read_text()))
    return cfg


def find_repos(roots):
    repos = []
    for root in roots:
        r = Path(root).expanduser()
        if (r / ".git").is_dir():
            repos.append(r)
        elif r.is_dir():
            repos += sorted(p for p in r.iterdir() if (p / ".git").is_dir())  # skips worktrees (.git is a file)
    return repos


def default_branch(repo):
    ref = run(["git", "symbolic-ref", "--short", "refs/remotes/origin/HEAD"], repo, check=False)
    if ref:
        return ref.split("/", 1)[1]
    for name in ("main", "master"):
        if run(["git", "rev-parse", "--verify", f"refs/remotes/origin/{name}"], repo, check=False):
            return name
    return None


def remote_slug(repo):
    url = run(["git", "config", "--get", "remote.origin.url"], repo, check=False) or ""
    m = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?$", url)
    return m.group(1) if m else None


def existing_pr_heads(slug):
    """Branch names that already have a PR (any state). None if GitHub cannot be read."""
    out = run([GH, "pr", "list", "-R", slug, "--state", "all", "--author", "@me",
               "--limit", "500", "--json", "headRefName"], check=False)
    if out is None:
        return None
    return {x["headRefName"] for x in json.loads(out or "[]")}


def my_commits(repo, rng, email, since=None):
    extra = [f"--since={since} days ago"] if since else []
    out = run(["git", "log", f"--author={email}", *extra, "--format=%H%x09%s", rng], repo, check=False) or ""
    return [tuple(line.split("\t", 1)) for line in out.splitlines() if line]


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40] or "change"


def scan(cfg):
    """Return (candidates, notes). A candidate is one branch of real work with no PR yet."""
    cands, notes = [], []
    for repo in find_repos(cfg["roots"]):
        email = run(["git", "config", "user.email"], repo, check=False)
        if not email:
            notes.append(f"skip {repo.name}: no git user.email set")
            continue
        base, slug = default_branch(repo), remote_slug(repo)
        if not base or not slug:
            notes.append(f"skip {repo.name}: no origin default branch or not a GitHub remote")
            continue
        run(["git", "fetch", "origin", "--quiet"], repo, check=False)
        heads = existing_pr_heads(slug)
        if heads is None:
            notes.append(f"skip {repo.name}: cannot read PRs from GitHub (gh auth?)")
            continue
        branches = (run(["git", "for-each-ref", "refs/heads", "--format=%(refname:short)"], repo) or "").split()
        for b in branches:
            if b == base or b in heads or any(p in b for p in cfg["skip_branch_patterns"]):
                continue
            commits = my_commits(repo, f"origin/{base}..{b}", email)
            if commits:
                newest = int(run(["git", "log", "-1", "--format=%ct", b], repo))
                if dt.datetime.now().timestamp() - newest > cfg["recent_days"] * 86400:
                    continue
                if len(commits) > cfg["max_branch_commits"]:
                    notes.append(f"too big, split first: {repo.name}:{b} has {len(commits)} commits")
                    continue
                cands.append({"repo": str(repo), "slug": slug, "base": base, "branch": b,
                              "commits": commits, "kind": "branch"})
        # only recent commits: an old backlog on the default branch is not today's work
        ahead = my_commits(repo, f"origin/{base}..{base}", email, since=cfg["recent_days"])
        if ahead:
            cands.append({"repo": str(repo), "slug": slug, "base": base, "branch": base,
                          "commits": ahead, "kind": "unpushed-default"})
    return cands, notes


def split_unpushed(c, cfg):
    """Make one branch per local commit on the default branch (oldest first).

    Uses a temporary worktree from origin/<base>. The default branch itself is not changed.
    A commit that does not apply cleanly on its own is skipped and reported.
    """
    made, skipped = [], []
    for sha, subject in list(reversed(c["commits"]))[: cfg["max_commits_per_split"]]:
        name = f"prflow/{slugify(subject)}-{sha[:7]}"
        if run(["git", "rev-parse", "--verify", f"refs/heads/{name}"], c["repo"], check=False):
            continue
        with tempfile.TemporaryDirectory() as tmp:
            wt = os.path.join(tmp, "wt")
            run(["git", "worktree", "add", "-b", name, wt, f"origin/{c['base']}"], c["repo"])
            try:
                ok = run(["git", "cherry-pick", sha], wt, check=False) is not None
                if not ok:
                    run(["git", "cherry-pick", "--abort"], wt, check=False)
            finally:
                run(["git", "worktree", "remove", "--force", wt], c["repo"], check=False)
            if ok:
                made.append({**c, "branch": name, "commits": [(sha, subject)], "kind": "branch"})
            else:
                run(["git", "branch", "-D", name], c["repo"], check=False)
                skipped.append((sha[:7], subject))
    return made, skipped


def opened_today():
    today = dt.date.today().isoformat()
    out = run([GH, "search", "prs", "--author", "@me", "--created", f">={today}",
               "--limit", "200", "--json", "number,repository,title"], check=False)
    return json.loads(out or "[]") if out is not None else None


def in_window(cfg, now):
    return cfg["window"][0] <= now.hour < cfg["window"][1]


def next_due(cfg):
    """Time before which no new PR opens. None if no wait is active today."""
    f = Path(cfg["state_file"])
    if not f.exists():
        return None
    t = dt.datetime.fromisoformat(json.loads(f.read_text())["next_at"])
    return t if t.date() == dt.date.today() else None


def schedule_next(cfg, now=None, rng=None):
    import random
    now = now or dt.datetime.now()
    gap = (rng or random).uniform(*cfg["gap_minutes"])
    f = Path(cfg["state_file"])
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({"next_at": (now + dt.timedelta(minutes=gap)).isoformat(timespec="seconds")}))


def create_pr(c):
    if c["branch"] == c["base"]:
        raise RuntimeError("refusing to open a PR from the default branch")
    run(["git", "push", "-u", "origin", c["branch"]], c["repo"])
    subject = c["commits"][-1][1]
    title = subject if len(c["commits"]) == 1 else f"{subject} (+{len(c['commits']) - 1} more)"
    body = "\n".join(f"- {s} ({h[:7]})" for h, s in reversed(c["commits"]))
    return run([GH, "pr", "create", "-R", c["slug"], "--head", c["branch"], "--base", c["base"],
                "--title", title, "--body", body], c["repo"])


def show(cands):
    for c in cands:
        print(f"[{c['kind']}] {Path(c['repo']).name}:{c['branch']}  {len(c['commits'])} commit(s)")
        for h, s in c["commits"][:5]:
            print(f"    {h[:7]} {s}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["scan", "plan", "open", "report"])
    ap.add_argument("--yes", action="store_true", help="really push and open PRs (default: dry run)")
    ap.add_argument("--all", action="store_true", help="ignore the random wait (daily max still applies)")
    ap.add_argument("--auto", action="store_true",
                    help="for cron: do nothing outside the window or before the next random time; open at most one PR")
    ap.add_argument("--split", action="store_true",
                    help="make one branch per unpushed commit on the default branch")
    a = ap.parse_args(argv)
    cfg = load_config()

    if a.auto:
        import fcntl
        lock_dir = Path(cfg["state_file"]).parent
        lock_dir.mkdir(parents=True, exist_ok=True)
        lock = open(lock_dir / "pr-flow.lock", "w")  # one auto run at a time (cron and hook)
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return 0
        now = dt.datetime.now()
        due = next_due(cfg)
        if not in_window(cfg, now) or (due and now < due):
            return 0  # cheap exit: no scan, no network
        a.command, a.yes, a.split = "open", True, True

    opened = opened_today()
    n_open = len(opened) if opened is not None else 0
    if a.command == "report":
        if opened is None:
            sys.exit("cannot read PRs from GitHub (gh auth?)")
        print(f"PRs opened today: {n_open} (target {cfg['target_min']}-{cfg['target_max']})")
        for pr in opened:
            print(f"  {pr['repository']['nameWithOwner']}#{pr['number']} {pr['title']}")
        cands, _ = scan(cfg)
        print(f"Real work waiting for a PR: {len(cands)} branch group(s)")
        return 0

    cands, notes = scan(cfg)
    for n in notes:
        print(n, file=sys.stderr)
    if a.command == "scan":
        show(cands)
        return 0

    room = cfg["target_max"] - n_open
    if a.all:
        n_allow = room
    else:
        due = next_due(cfg)
        waiting = (not in_window(cfg, dt.datetime.now())) or (due and dt.datetime.now() < due)
        n_allow = 0 if waiting else min(1, room)  # one PR per random wait
    print(f"opened today: {n_open}; may open now: {n_allow}")
    todo = []
    for c in cands:
        if c["kind"] == "unpushed-default":
            if a.split:
                if a.command == "open" and a.yes:
                    made, skipped = split_unpushed(c, cfg)
                    todo += made
                    for h, s in skipped:
                        print(f"  not independent, left alone: {h} {s}")
                else:
                    print(f"  would split {len(c['commits'])} unpushed commit(s) of {Path(c['repo']).name} into branches")
            else:
                print(f"  {Path(c['repo']).name}: {len(c['commits'])} commit(s) on {c['base']} not pushed; use --split")
        else:
            todo.append(c)
    todo = todo[: max(n_allow, 0)]
    show(todo)
    if a.command == "plan" or not a.yes:
        print("dry run: nothing pushed" if a.command == "open" else "")
        return 0
    for c in todo:
        print("opened", create_pr(c))
    if todo:
        schedule_next(cfg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
