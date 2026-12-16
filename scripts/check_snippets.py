#!/usr/bin/env python3
"""Compile and test every code example in the skills.

That is skills/*/SKILL.md and skills/*/references/*.md. Each skill becomes one
throwaway Gleam project using the latest versions of its packages. Every
```gleam block must start with a path comment, which says where the block is
written:

    // src/app/router.gleam

```javascript and ```erlang blocks are written out too if they start with one.
Use ```text for anything that is deliberately not valid Gleam.

Usage: scripts/check_snippets.py [skill-name ...]
"""

import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent

# skill: (packages, targets)
SKILLS = {
    "gleam-essentials": (["gleam_json", "qcheck"], ["erlang", "javascript"]),
    "gleam-otp-development": (["gleam_otp", "gleam_erlang"], ["erlang"]),
    "gleam-web-development": (
        ["wisp", "mist", "gleam_http", "gleam_json", "gleam_erlang", "gleam_otp", "pog", "envoy"],
        ["erlang"],
    ),
    "gleam-lustre-development": (
        ["lustre", "rsvp", "modem", "gleam_json"],
        ["javascript"],
    ),
    "gleam-interop": (["gleam_erlang", "gleam_javascript"], ["erlang", "javascript"]),
}

# Files that only make sense on one target, as the compiler rejects public
# functions that have no implementation for the current target.
SINGLE_TARGET = {"browser": "javascript", "beam": "erlang"}

BLOCK = re.compile(r"^```(gleam|javascript|erlang)\n(.*?)^```$", re.M | re.S)
PATH = re.compile(r"^(?://|%%?) ((?:src|test)/[\w/]+\.(?:gleam|mjs|erl))\n")


def run(project, *command):
    print("  $", " ".join(command), flush=True)
    subprocess.run(
        command, cwd=project, check=True, stdin=subprocess.DEVNULL, timeout=600
    )


def check(skill, workdir):
    packages, targets = SKILLS[skill]
    folder = ROOT / "skills" / skill

    files = {}
    for document in [folder / "SKILL.md", *sorted(folder.glob("references/*.md"))]:
        text = document.read_text()
        for match in BLOCK.finditer(text):
            language, code = match.groups()
            line = text.count("\n", 0, match.start()) + 1
            where = f"{document.relative_to(ROOT)}:{line}"
            path = PATH.match(code)
            if path is None:
                if language == "gleam":
                    raise ValueError(f"{where}: gleam block has no path comment")
                continue
            if path[1] in files:
                raise ValueError(f"{where}: {path[1]} is defined twice")
            files[path[1]] = code

    project = workdir / "app"
    run(workdir, "gleam", "new", "app", "--skip-git")
    run(project, "gleam", "add", *packages)
    for target in targets:
        for path, code in files.items():
            file = project / path
            only = next((t for s, t in SINGLE_TARGET.items() if s in file.name), target)
            if only == target:
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(code)
            else:
                file.unlink(missing_ok=True)
        run(project, "gleam", "format", "--check", "src", "test")
        run(project, "gleam", "build", "--warnings-as-errors", "--target", target)
        run(project, "gleam", "test", "--target", target)


def main():
    found = {p.parent.name for p in ROOT.glob("skills/*/SKILL.md")}
    if found != set(SKILLS):
        sys.exit(f"SKILLS in this script does not match skills/: {found ^ set(SKILLS)}")

    failed = []
    for skill in sys.argv[1:] or SKILLS:
        print(f"== {skill}", flush=True)
        with tempfile.TemporaryDirectory() as workdir:
            try:
                check(skill, pathlib.Path(workdir))
            except (ValueError, subprocess.SubprocessError) as error:
                print(f"  FAILED: {error}", flush=True)
                failed.append(skill)
    if failed:
        sys.exit(f"Failed: {', '.join(failed)}")
    print("All snippets compile and pass.")


if __name__ == "__main__":
    main()
