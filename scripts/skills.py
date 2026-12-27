#!/usr/bin/env python3
"""Check every skill, and with --build, zip each one into dist/."""
import re, sys, zipfile
from pathlib import Path

SECTIONS = ("## How to help", "## Common mistakes to watch for", "## Rules", "## Example", "## Tested on")
LEFTOVERS = ("your-skill-name", "First, ask the student for ...", "something you'd really type", "Mistake: ...")


def check(folder):
    f = folder / "SKILL.md"
    if not f.is_file():
        return ["is missing SKILL.md (the name must match exactly)"]
    text = f.read_text(encoding="utf-8").replace("\r\n", "\n")
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        return ["must start with a block between two --- lines, as in the template"]
    fields = dict(re.findall(r"^(\w+):[ \t]*(.+)$", m[1], re.M))
    name, desc, body = fields.get("name", ""), fields.get("description", ""), m[2]
    bad = []
    if name != folder.name:
        bad.append(f"name is '{name}' but the folder is '{folder.name}'")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", folder.name) or len(folder.name) > 64:
        bad.append("folder name must be lowercase letters, numbers and hyphens, up to 64 characters")
    if re.search(r"claude|anthropic", folder.name):
        bad.append("folder name can't contain 'claude' or 'anthropic'")
    if not 40 <= len(desc) <= 1024:
        bad.append(f"description is {len(desc)} characters; it needs 40 to 1024")
    if ": " in desc and desc[0] not in "\"'":
        bad.append("description contains ': ', which breaks the format; reword it or put it in quotes")
    bad += [f"is missing the section '{s}'" for s in SECTIONS if s not in body]
    bad += [f"still has template text: '{t}'" for t in LEFTOVERS if t in text]
    if len(body.split()) < 150:
        bad.append(f"is only {len(body.split())} words; add detail until it's really useful (150 or more)")
    return bad


def main():
    folders = sorted(p for p in Path("skills").iterdir() if p.is_dir())
    failed = False
    for folder in folders:
        problems = check(folder)
        failed |= bool(problems)
        print(("FAIL " if problems else "ok   ") + folder.name)
        for p in problems:
            print("     - " + p)
    if failed:
        sys.exit(1)
    if "--build" in sys.argv:
        Path("dist").mkdir(exist_ok=True)
        for folder in folders:
            with zipfile.ZipFile(f"dist/{folder.name}.zip", "w", zipfile.ZIP_DEFLATED) as z:
                for f in sorted(folder.rglob("*")):
                    if f.is_file():
                        z.write(f, f.relative_to("skills"))
        print(f"built {len(folders)} zips in dist/")


main()
