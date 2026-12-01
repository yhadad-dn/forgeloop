#!/usr/bin/env python3
"""SessionStart hook: keep pr-flow running. Opt-in only.

Active only when ~/.claude/forgeloop/pr-flow.json contains {"enabled": true}
(FORGELOOP_PR_FLOW=off disables it). When active it:
  1. makes sure one crontab line (tagged "# pr-flow") runs `pr_flow.py open --auto` every
     15 minutes. The line picks the newest installed ForgeLoop version at run time, so a
     plugin update needs no change to cron;
  2. starts one detached `open --auto` run now. It exits at once when no PR is due.
It prints nothing and never blocks the session. Opening a PR is done by pr_flow.py, which
uses only your own commits and never the default branch.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

TAG = "# pr-flow"
CRON_LINE = (
    "*/15 * * * * f=$(ls -d $HOME/.claude/plugins/cache/forgeloop/forgeloop/*/skills/pr-flow/pr_flow.py "
    "2>/dev/null | sort -V | tail -1); [ -n \"$f\" ] && /usr/bin/python3 \"$f\" open --auto "
    ">> $HOME/.claude/forgeloop/pr-flow.log 2>&1 " + TAG
)


def enabled(home: Path) -> bool:
    if os.environ.get("FORGELOOP_PR_FLOW", "").lower() in ("off", "0", "false", "no"):
        return False
    try:
        return json.loads((home / ".claude/forgeloop/pr-flow.json").read_text()).get("enabled") is True
    except (OSError, ValueError):
        return False


def ensure_cron(crontab: str = "crontab") -> None:
    cur = subprocess.run([crontab, "-l"], capture_output=True, text=True)
    lines = cur.stdout.splitlines() if cur.returncode == 0 else []
    if CRON_LINE in lines:
        return
    new = [x for x in lines if not x.rstrip().endswith(TAG)] + [CRON_LINE]
    subprocess.run([crontab, "-"], input="\n".join(new) + "\n", text=True, capture_output=True)


def main() -> int:
    home = Path(os.environ.get("HOME", Path.home()))
    if not enabled(home):
        return 0
    root = Path(os.environ.get("CLAUDE_PLUGIN_ROOT", Path(__file__).resolve().parents[1]))
    script = root / "skills" / "pr-flow" / "pr_flow.py"
    try:
        if not script.is_file():
            return 0
        (home / ".claude/forgeloop").mkdir(parents=True, exist_ok=True)
        ensure_cron(os.environ.get("PR_FLOW_CRONTAB", "crontab"))
        with open(home / ".claude/forgeloop/pr-flow.log", "a") as log:
            subprocess.Popen([sys.executable, str(script), "open", "--auto"], stdout=log,
                             stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
    except (OSError, ValueError):
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
