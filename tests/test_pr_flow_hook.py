"""Tests for hooks/pr_flow_tick.py (scratch HOME and a fake crontab; never the real ones)."""
import importlib.util
import json
import os
import stat
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "hooks" / "pr_flow_tick.py"
FAKE_CRONTAB = """#!/usr/bin/env bash
f="$FAKE_CRON_FILE"
if [ "$1" = "-l" ]; then [ -f "$f" ] && cat "$f" || exit 1; else cat > "$f"; fi
"""


class HookTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        self.home = t / "home"
        (self.home / ".claude/forgeloop").mkdir(parents=True)
        ct = t / "crontab"
        ct.write_text(FAKE_CRONTAB)
        ct.chmod(ct.stat().st_mode | stat.S_IEXEC)
        self.cron = t / "cron.txt"
        os.environ.update(HOME=str(self.home), PR_FLOW_CRONTAB=str(ct), FAKE_CRON_FILE=str(self.cron),
                          PR_FLOW_CONFIG=str(t / "cfg.json"), PR_FLOW_GH="/bin/false",
                          CLAUDE_PLUGIN_ROOT=str(ROOT))
        os.environ.pop("FORGELOOP_PR_FLOW", None)
        (t / "cfg.json").write_text(json.dumps({"roots": [], "state_file": str(t / "state.json")}))
        spec = importlib.util.spec_from_file_location("pr_flow_tick", HOOK)
        self.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.m)

    def tearDown(self):
        self.tmp.cleanup()

    def enable(self):
        (self.home / ".claude/forgeloop/pr-flow.json").write_text(json.dumps({"enabled": True}))

    def test_off_by_default_installs_nothing(self):
        self.m.main()
        self.assertFalse(self.cron.exists())

    def test_env_off_wins(self):
        self.enable()
        os.environ["FORGELOOP_PR_FLOW"] = "off"
        self.m.main()
        self.assertFalse(self.cron.exists())

    def test_enabled_installs_one_cron_line_and_is_idempotent(self):
        self.cron.write_text("0 1 * * * other-job\n")
        self.enable()
        self.m.main(); self.m.main()
        lines = self.cron.read_text().splitlines()
        self.assertEqual(sum(l.endswith("# pr-flow") for l in lines), 1)
        self.assertIn("0 1 * * * other-job", lines)

    def test_old_pr_flow_line_is_replaced(self):
        self.cron.write_text("*/15 * * * * /old/path/pr_flow.py open --auto # pr-flow\n")
        self.enable()
        self.m.main()
        text = self.cron.read_text()
        self.assertNotIn("/old/path", text)
        self.assertIn("sort -V", text)

    def test_hook_registered(self):
        hooks = json.loads((ROOT / "hooks/hooks.json").read_text())["hooks"]["SessionStart"][0]["hooks"]
        self.assertTrue(any("pr_flow_tick.py" in h["command"] for h in hooks))


if __name__ == "__main__":
    unittest.main()
