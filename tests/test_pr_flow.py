"""Tests for skills/pr-flow/pr_flow.py (scratch repos and a fake gh; no network)."""
import datetime as dt
import importlib.util
import json
import os
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "pr-flow" / "pr_flow.py"
FAKE_GH = """#!/usr/bin/env bash
echo "$@" >> "$FAKE_GH_LOG"
case "$1 $2" in
  "pr list") echo "$FAKE_GH_EXISTING";;
  "pr create") echo "https://github.com/me/r/pull/1";;
  "search prs") echo "${FAKE_GH_TODAY:-[]}";;
esac
"""


def git(cwd, *a):
    subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True,
                   env={**os.environ, "GIT_AUTHOR_NAME": "me", "GIT_AUTHOR_EMAIL": "me@x.io",
                        "GIT_COMMITTER_NAME": "me", "GIT_COMMITTER_EMAIL": "me@x.io"})


class PrFlowTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        self.home = t / "home"
        self.home.mkdir()
        (self.home / ".gitconfig").write_text("[user]\n\temail = me@x.io\n\tname = me\n")
        gh = t / "gh"
        gh.write_text(FAKE_GH)
        gh.chmod(gh.stat().st_mode | stat.S_IEXEC)
        self.log = t / "gh.log"
        self.log.write_text("")
        os.environ.update(HOME=str(self.home), PR_FLOW_GH=str(gh), FAKE_GH_LOG=str(self.log),
                          FAKE_GH_EXISTING="[]", FAKE_GH_TODAY="[]",
                          PR_FLOW_CONFIG=str(t / "cfg.json"), GIT_CONFIG_GLOBAL=str(self.home / ".gitconfig"))
        (t / "cfg.json").write_text(json.dumps({"roots": [str(t / "repos")]}))
        self.remote = t / "remote.git"
        subprocess.run(["git", "init", "--bare", "-b", "main", str(self.remote)], check=True, capture_output=True)
        self.repo = t / "repos" / "r"
        self.repo.parent.mkdir()
        subprocess.run(["git", "clone", str(self.remote), str(self.repo)], check=True, capture_output=True)
        git(self.repo, "remote", "set-url", "origin", "https://github.com/me/r.git")
        git(self.repo, "config", f"url.{self.remote}.insteadOf", "https://github.com/me/r.git")
        (self.repo / "a.txt").write_text("a\n")
        git(self.repo, "checkout", "-b", "main")
        git(self.repo, "add", "."); git(self.repo, "commit", "-m", "init")
        git(self.repo, "push", "origin", "main")
        git(self.repo, "fetch", "origin")
        git(self.repo, "remote", "set-head", "origin", "main")
        spec = importlib.util.spec_from_file_location("pr_flow", SCRIPT)
        self.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.m)

    def tearDown(self):
        self.tmp.cleanup()

    def branch_with_commit(self, name, fname):
        git(self.repo, "checkout", "-b", name, "main")
        (self.repo / fname).write_text(fname)
        git(self.repo, "add", "."); git(self.repo, "commit", "-m", f"add {fname}")
        git(self.repo, "checkout", "main")

    def test_scan_finds_real_branch_and_skips_existing_pr(self):
        self.branch_with_commit("feat-a", "x.txt")
        self.branch_with_commit("feat-b", "y.txt")
        os.environ["FAKE_GH_EXISTING"] = json.dumps([{"headRefName": "feat-b"}])
        cands, _ = self.m.scan(self.m.load_config())
        self.assertEqual([c["branch"] for c in cands], ["feat-a"])

    def test_scan_ignores_other_authors(self):
        git(self.repo, "checkout", "-b", "theirs", "main")
        (self.repo / "z.txt").write_text("z")
        git(self.repo, "add", ".")
        env = {**os.environ, "GIT_AUTHOR_EMAIL": "other@x.io", "GIT_AUTHOR_NAME": "o",
               "GIT_COMMITTER_EMAIL": "other@x.io", "GIT_COMMITTER_NAME": "o"}
        subprocess.run(["git", "commit", "-m", "z"], cwd=self.repo, check=True, capture_output=True, env=env)
        cands, _ = self.m.scan(self.m.load_config())
        self.assertEqual(cands, [])

    def test_open_without_yes_is_dry_run(self):
        self.branch_with_commit("feat-a", "x.txt")
        self.m.main(["open", "--all"])
        self.assertNotIn("pr create", self.log.read_text())

    def test_open_yes_pushes_branch_and_creates_pr_never_main(self):
        self.branch_with_commit("feat-a", "x.txt")
        self.m.main(["open", "--all", "--yes"])
        self.assertIn("pr create", self.log.read_text())
        self.assertIn("--head feat-a --base main", self.log.read_text())
        heads = subprocess.run(["git", "branch", "--list"], cwd=self.remote, capture_output=True, text=True).stdout
        self.assertIn("feat-a", heads)

    def test_create_pr_refuses_default_branch(self):
        c = {"repo": str(self.repo), "slug": "me/r", "base": "main", "branch": "main", "commits": [("a" * 40, "s")]}
        with self.assertRaises(RuntimeError):
            self.m.create_pr(c)

    def cfg(self, **kw):
        c = self.m.load_config()
        c["state_file"] = str(Path(self.tmp.name) / "state.json")
        c.update(kw)
        return c

    def test_random_gap_in_range_and_blocks_until_due(self):
        cfg = self.cfg()
        now = dt.datetime.now()
        for _ in range(50):
            self.m.schedule_next(cfg, now)
            gap = (self.m.next_due(cfg) - now).total_seconds() / 60
            self.assertTrue(45 <= gap <= 110, gap)

    def test_next_due_ignores_yesterday(self):
        cfg = self.cfg()
        Path(cfg["state_file"]).write_text(json.dumps({"next_at": (dt.datetime.now() - dt.timedelta(days=1)).isoformat()}))
        self.assertIsNone(self.m.next_due(cfg))

    def test_auto_waits_for_due_time_then_opens_one_and_reschedules(self):
        self.branch_with_commit("feat-a", "x.txt")
        self.branch_with_commit("feat-b", "y.txt")
        cfgf = Path(os.environ["PR_FLOW_CONFIG"])
        cfgf.write_text(json.dumps({"roots": [str(self.repo.parent)], "window": [0, 24],
                                    "state_file": str(Path(self.tmp.name) / "state.json")}))
        state = Path(self.tmp.name) / "state.json"
        state.write_text(json.dumps({"next_at": (dt.datetime.now() + dt.timedelta(minutes=30)).isoformat()}))
        self.m.main(["open", "--auto"])
        self.assertNotIn("pr create", self.log.read_text())  # still waiting
        state.write_text(json.dumps({"next_at": (dt.datetime.now() - dt.timedelta(minutes=1)).isoformat()}))
        self.m.main(["open", "--auto"])
        self.assertEqual(self.log.read_text().count("pr create"), 1)  # one PR only
        self.assertGreater(dt.datetime.fromisoformat(json.loads(state.read_text())["next_at"]), dt.datetime.now())

    def test_auto_outside_window_does_nothing(self):
        self.branch_with_commit("feat-a", "x.txt")
        h = dt.datetime.now().hour
        Path(os.environ["PR_FLOW_CONFIG"]).write_text(json.dumps(
            {"roots": [str(self.repo.parent)], "window": [(h + 2) % 24, (h + 3) % 24 or 24]}))
        self.m.main(["open", "--auto"])
        self.assertEqual(self.log.read_text(), "")

    def test_split_makes_one_branch_per_independent_commit(self):
        for f in ("p.txt", "q.txt"):
            (self.repo / f).write_text(f)
            git(self.repo, "add", "."); git(self.repo, "commit", "-m", f"add {f}")
        cands, _ = self.m.scan(self.m.load_config())
        c = [x for x in cands if x["kind"] == "unpushed-default"][0]
        made, skipped = self.m.split_unpushed(c, self.m.load_config())
        self.assertEqual(len(made), 2)
        self.assertEqual(skipped, [])
        head = subprocess.run(["git", "rev-parse", "main"], cwd=self.repo, capture_output=True, text=True).stdout
        self.assertTrue(head.strip())


if __name__ == "__main__":
    unittest.main()
