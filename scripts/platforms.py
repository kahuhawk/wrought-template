#!/usr/bin/env python3
"""Reads wrought.toml, the list of this project's platforms (spec section 3.1).

The only reader of that file. CI and scripts/setup-repo.sh both use it, so they can't
disagree about what is tested or which checks are required. wrought-new asks it which
runners are known.

Usage:  scripts/platforms.py matrix <file>   for CI: runners=[...] and containers=[...]
        scripts/platforms.py checks <file>   the required test checks, one per line
        scripts/platforms.py known           the runners Wrought knows, one per line
Needs:  Python 3.11 or newer; nothing else.
Exit status: 0 = fine; 1 = something is wrong with the file; 2 = wrong usage.

scripts/test-platforms.py tests it. After changing a rule here, add or change an example there.
"""

import difflib
import json
import os
import re
import sys

try:
    import tomllib
except ModuleNotFoundError:
    sys.exit("error: scripts/platforms.py needs Python 3.11 or newer.")

LABEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
TARGET = re.compile(r"[a-z0-9_]+(-[a-z0-9_.]+)+")
IMAGE = re.compile(
    r"(?P<name>([A-Za-z0-9][A-Za-z0-9.-]*(:[0-9]+)?/)?[a-z0-9][a-z0-9._-]*(/[a-z0-9][a-z0-9._-]*)*)"
    r"(:(?P<tag>[A-Za-z0-9_][A-Za-z0-9_.-]*))?"
    r"(?P<digest>@sha256:[0-9a-f]{64})?"
)
MOVES = re.compile(r"(^|[._-])latest($|[._-])", re.IGNORECASE)

# GitHub ignores capital letters in labels, so these rules must too.
ARM = re.compile(r"-arm(64)?(-|$)", re.IGNORECASE)
UBUNTU = re.compile(r"ubuntu-[0-9]", re.IGNORECASE)
WINDOWS = re.compile(r"windows-", re.IGNORECASE)

# GitHub's runners, from the table in spec section 3.1: update both together. This is the
# only list in code. A project needn't wait for it: see "unlisted" in wrought.toml.
KNOWN_RUNNERS = [
    "ubuntu-26.04", "ubuntu-26.04-arm", "ubuntu-24.04", "ubuntu-24.04-arm",
    "ubuntu-22.04", "ubuntu-22.04-arm", "ubuntu-slim",
    "windows-2025", "windows-2025-vs2026", "windows-2022", "windows-11-arm", "windows-11-vs2026-arm",
    "macos-26", "macos-26-intel", "macos-26-large", "macos-15", "macos-15-intel",
]

# Package formats, and the setting that says where each is tested.
TESTED_IN = {
    "deb": "test_image",
    "rpm": "test_image",
    "msi": "test_runner",
    "msix": "test_runner",
}


def shown(value):
    """The value as written in the file, always on one line."""
    return json.dumps(value, ensure_ascii=False, default=str)


class Checker:
    """Collects every problem, so they can all be fixed in one go."""

    def __init__(self):
        self.problems = []

    def problem(self, text):
        self.problems.append(text)

    def only(self, table, allowed, where):
        """A misspelt setting must not be ignored: it would test nothing, silently."""
        for name in table:
            if name not in allowed:
                self.problem(f"{where} has an unknown setting, {shown(name)}. Allowed: {', '.join(allowed)}.")

    def tables(self, parent, name, title):
        """The entries of a repeated [[section]], each with a name for messages."""
        entries = parent.get(name, [])
        if not isinstance(entries, list) or not all(isinstance(entry, dict) for entry in entries):
            self.problem(f"write each {name} entry under its own [[{title}]] line, with two square brackets.")
            return []
        return [(entry, f"[[{title}]] entry {number}") for number, entry in enumerate(entries, 1)]

    def text(self, table, name, where):
        value = table.get(name)
        if isinstance(value, str) and value:
            return value
        if name not in table:
            self.problem(f"{where} has no {name}.")
        else:
            self.problem(f"{where}: {name} must be text in quotes, not {shown(value)}.")
        return None

    def runner(self, table, name, where):
        """The label in a setting that names one runner, or None if there is a problem."""
        if name not in table:
            self.problem(f"{where} has no {name}.")
            return None
        return self.label(table[name], where)

    def label(self, value, where):
        """The exact GitHub runner label written here, or None if there is a problem.

        Either "ubuntu-26.04", or { label = "ubuntu-28.04", unlisted = true } for a runner
        that isn't in KNOWN_RUNNERS.
        """
        unlisted = False
        if isinstance(value, dict):
            self.only(value, ["label", "unlisted"], where)
            unlisted = value.get("unlisted", False)
            if not isinstance(unlisted, bool):
                self.problem(f"{where}: unlisted must be true or false without quotes, not {shown(unlisted)}.")
                return None
            if "label" not in value:
                self.problem(f"{where}: a runner in curly brackets needs a label, such as label = \"ubuntu-26.04\".")
                return None
            value = value["label"]
        if not isinstance(value, str) or not LABEL.fullmatch(value):
            self.problem(f"{where}: {shown(value)} is not a runner label. One looks like \"ubuntu-26.04\".")
        elif MOVES.search(value):
            self.problem(
                f"{where}: {shown(value)} is not allowed, because GitHub changes what \"latest\" means. "
                "Name an exact version, such as \"ubuntu-26.04\"."
            )
        elif value not in KNOWN_RUNNERS and not unlisted:
            # A runner GitHub doesn't offer never starts, so its check would wait forever.
            nearest = difflib.get_close_matches(value.lower(), KNOWN_RUNNERS, n=1, cutoff=0)[0]
            self.problem(
                f"{where}: {shown(value)} is not a runner Wrought knows. Did you mean {shown(nearest)}? "
                f"If GitHub really offers {shown(value)}, write "
                f"{{ label = {shown(value)}, unlisted = true }} in its place."
            )
        else:
            return value
        return None

    def image(self, value, where):
        """Is this a container image with a version?"""
        found = IMAGE.fullmatch(value)
        if not found:
            self.problem(f"{where}: {shown(value)} is not a container image. One looks like \"fedora:43\".")
        elif found["tag"] and MOVES.search(found["tag"]) and not found["digest"]:
            self.problem(
                f"{where}: {shown(value)} is not allowed, because what \"latest\" means changes. "
                "Name an exact version, such as \"fedora:43\"."
            )
        elif not found["tag"] and not found["digest"]:
            self.problem(
                f"{where}: {shown(value)} has no version tag, so it would change under you. "
                "Add one, such as \"fedora:43\"."
            )
        else:
            return True
        return False


def check(data):
    """Returns the runners' labels, the containers and the problems found."""
    checker = Checker()
    checker.only(data, ["test", "release", "package"], "the file")

    test = data.get("test", {})
    if not isinstance(test, dict):
        checker.problem("[test] must be a section with a runners list.")
        test = {}
    checker.only(test, ["runners", "container"], "[test]")

    listed = test.get("runners")
    if listed is None or listed == []:
        checker.problem('it lists no test runners. Under [test], add a line such as: runners = ["ubuntu-26.04"]')
        listed = []
    elif not isinstance(listed, list):
        checker.problem('runners must be a list in square brackets, such as: runners = ["ubuntu-26.04"]')
        listed = []
    runners, seen = [], set()
    for entry in listed:
        runner = checker.label(entry, "runners")
        if runner:
            if runner.lower() in seen:
                checker.problem(f"runners lists {shown(runner)} twice.")
            seen.add(runner.lower())
            runners.append(runner)

    containers, images = [], set()
    for entry, where in checker.tables(test, "container", "test.container"):
        checker.only(entry, ["runner", "image"], where)
        runner = checker.runner(entry, "runner", where)
        image = checker.text(entry, "image", where)
        if runner and (not UBUNTU.match(runner) or ARM.search(runner)):
            checker.problem(
                f"{where}: containers need an Intel/AMD Ubuntu runner, such as \"ubuntu-26.04\", not {shown(runner)}."
            )
        if image and checker.image(image, where):
            if image in images:
                checker.problem(f"{where}: {shown(image)} is listed twice, which would give two checks the same name.")
            images.add(image)
        containers.append({"runner": runner, "image": image})

    for entry, where in checker.tables(data, "release", "release"):
        checker.only(entry, ["target", "runner"], where)
        target = checker.text(entry, "target", where)
        checker.runner(entry, "runner", where)
        if target and not TARGET.fullmatch(target):
            checker.problem(
                f"{where}: {shown(target)} is not a Rust target. One looks like \"x86_64-unknown-linux-musl\"."
            )

    packages = []
    for entry, where in checker.tables(data, "package", "package"):
        kind = checker.text(entry, "format", where)
        if not kind:
            continue
        if kind not in TESTED_IN:
            checker.problem(f"{where}: the format must be deb, rpm, msi or msix, not {shown(kind)}.")
            continue
        needed = TESTED_IN[kind]
        other = "test_runner" if needed == "test_image" else "test_image"
        if other in entry:
            checker.problem(f"{where}: {kind} is tested with {needed}, not {other}.")
        checker.only(entry, ["format", "test_image", "test_runner"], where)
        if needed in entry or other not in entry:
            if needed == "test_image":
                image = checker.text(entry, needed, where)
                if image:
                    checker.image(image, where)
            else:
                runner = checker.runner(entry, needed, where)
                if runner and not WINDOWS.match(runner):
                    checker.problem(
                        f"{where}: {kind} needs a Windows runner, such as \"windows-2025\", not {shown(runner)}."
                    )
        if entry in packages:
            checker.problem(f"{where} repeats an earlier entry.")
        packages.append(entry)

    return runners, containers, checker.problems


def fail(name, problems):
    print(f"error: {name} can't be used:", file=sys.stderr)
    for problem in problems:
        print(f"  - {problem}", file=sys.stderr)
    if os.environ.get("GITHUB_ACTIONS") == "true":
        # Also shows it at the top of the run's page.
        text = "; ".join(problems).replace("%", "%25").replace("\r", " ").replace("\n", " ")
        print(f"::error file={name},title={name} can't be used::{text}", file=sys.stderr)
    sys.exit(1)


def main():
    if sys.argv[1:] == ["known"]:
        print("\n".join(KNOWN_RUNNERS))
        return
    if len(sys.argv) != 3 or sys.argv[1] not in ("matrix", "checks"):
        print("usage: scripts/platforms.py matrix|checks <file>, or scripts/platforms.py known", file=sys.stderr)
        sys.exit(2)
    path = sys.argv[2]
    name = os.path.basename(path)
    try:
        with open(path, "rb") as file:
            data = tomllib.load(file)
    except FileNotFoundError:
        fail(name, ["the file is missing. It must be at the top of the repository and list the systems to test on."])
    except OSError as error:
        fail(name, [f"the file can't be read ({error.strerror})."])
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as error:
        fail(name, [f"it isn't valid TOML, so check for a missing quote, comma or bracket ({error})."])

    runners, containers, problems = check(data)
    if problems:
        fail(name, problems)

    if sys.argv[1] == "matrix":
        print(f"runners={json.dumps(runners)}")
        print(f"containers={json.dumps(containers)}")
    else:
        for runner in runners:
            print(f"lint-and-test ({runner})")
        for container in containers:
            print(f"container-test ({container['image']})")


main()
