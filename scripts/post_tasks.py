#!/usr/bin/env python3
"""Open one GitHub issue per line of scripts/tasks.txt. Safe to run again: it skips titles that exist."""
import json, subprocess
from pathlib import Path

BODY = """{detail}

**Skill folder:** `skills/{name}`

**How to do it:** comment "I'll take this", then follow [CONTRIBUTING.md](../blob/main/CONTRIBUTING.md). You can do it all in the browser.

**Done when:**
- it's based on a class you've taken and lists the mistakes students really make
- you've tested it in Claude at least twice and written down what you changed
- it helps people learn and doesn't do graded work

Change the idea if you know a better version. You know the class."""

have = json.loads(subprocess.run(["gh", "issue", "list", "--state", "all", "--limit", "500", "--json", "title"],
                                 check=True, capture_output=True, text=True).stdout)
have = {i["title"] for i in have}
for line in Path("scripts/tasks.txt").read_text(encoding="utf-8").splitlines():
    if not line.strip():
        continue
    name, title, detail = (p.strip() for p in line.split("|"))
    title = f"New skill: {title}"
    if title in have:
        continue
    subprocess.run(["gh", "issue", "create", "--title", title, "--label", "good first issue",
                    "--body", BODY.format(name=name, detail=detail)], check=True)
