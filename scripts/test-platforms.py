#!/usr/bin/env python3
"""Tests scripts/platforms.py on example wrought.toml files.

The examples are in two files beside this one. Each has a name, the text of a wrought.toml,
and what the reader must answer:

    === name of the example         test-platforms-good.txt: files that must be accepted
    [test]                          test-platforms-bad.txt:  files that must be refused
    runners = ["ubuntu-26.04"]
    --- prints                      in the good file: what "matrix", then "checks", print
    --- says                        in the bad file: the whole error message

In an answer, [..] matches anything within a line, as in the acceptance cases. Blank lines
at the end of an example don't count.

Usage:  scripts/test-platforms.py
Needs:  Python 3.11 or newer; nothing else.
Exit status: 0 = every example is as expected; 1 = at least one isn't.
"""

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MARKERS = {"good": "--- prints", "bad": "--- says"}

# Bad files that can't be written down as text: one that isn't there, and one that isn't text.
NOT_TEXT = {
    "missing": (None, "the file is missing. It must be at the top of the repository and list the systems to test on."),
    "binary": (b"\xff\xfe", "it isn't valid TOML, so check for a missing quote, comma or bracket ([..])."),
}

# The good example that lists every runner the reader knows.
ALL_KNOWN = "every known runner"

# Without this, the reader adds a line for GitHub's pages, and the bad examples would show
# up there as if they were real errors.
ENVIRONMENT = {name: value for name, value in os.environ.items() if name != "GITHUB_ACTIONS"}


def examples(kind):
    """Yields each example's name, file content and expected answer."""
    text = (HERE / f"test-platforms-{kind}.txt").read_text(encoding="utf-8")
    before, *entries = re.split(r"^=== ", text, flags=re.MULTILINE)
    if before.strip():
        sys.exit(f"error: test-platforms-{kind}.txt must start with a line such as: === name")
    for entry in entries:
        name, _, rest = entry.partition("\n")
        content, *answer = re.split(rf"^{MARKERS[kind]}\n", rest, flags=re.MULTILINE)
        if len(answer) != 1:
            sys.exit(f"error: test-platforms-{kind}.txt: '{name}' needs one line '{MARKERS[kind]}'.")
        yield name, content.encode(), answer[0].rstrip("\n") + "\n"


def read(*arguments):
    """Runs the reader; returns its exit status, output and error message."""
    result = subprocess.run(
        [sys.executable, HERE / "platforms.py", *arguments],
        capture_output=True, encoding="utf-8", env=ENVIRONMENT, check=False,
    )
    return result.returncode, result.stdout, result.stderr


def matches(expected, actual):
    pattern = ".*".join(re.escape(part) for part in expected.split("[..]"))
    return re.fullmatch(pattern, actual) is not None


def problem_with(kind, content, expected):
    """What went wrong with one example, or None."""
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder, "wrought.toml")
        if content is not None:
            file.write_bytes(content)
        matrix, checks = read("matrix", file), read("checks", file)
    if kind == "good":
        if (matrix[0], checks[0]) != (0, 0):
            return f"a good file was refused:\n{matrix[2]}{checks[2]}"
        if not matches(expected, matrix[1] + checks[1]):
            return f"expected:\n{expected}but it printed:\n{matrix[1]}{checks[1]}"
        return None
    for status, output, message in (matrix, checks):
        if status != 1 or output:
            return f"a bad file wasn't refused (exit status {status}). It printed:\n{output}{message}"
        if not matches(expected, message):
            return f"expected:\n{expected}but the message was:\n{message}"
    return None


def problem_with_known(good):
    """What went wrong with "known", or None. It must print what one good example lists."""
    status, output, message = read("known")
    checks = "".join(f"lint-and-test ({label})\n" for label in output.splitlines())
    expected = next((answer for name, _, answer in good if name == ALL_KNOWN), None)
    if expected is None:
        return f"test-platforms-good.txt has no example named '{ALL_KNOWN}'."
    if status != 0 or not output or not expected.endswith("]\n" + checks):
        return f"it doesn't print the runners in the example '{ALL_KNOWN}' (exit status {status}):\n{output}{message}"
    return None


def main():
    failed = 0
    for kind in MARKERS:
        cases = list(examples(kind))
        if not cases:
            sys.exit(f"error: test-platforms-{kind}.txt has no examples, so nothing was tested.")
        if kind == "good":
            problem = problem_with_known(cases)
            if problem:
                failed += 1
                print(f"FAILED (known): {problem}")
        else:
            for name, (content, problem) in NOT_TEXT.items():
                cases.append((name, content, f"error: wrought.toml can't be used:\n  - {problem}\n"))
        for name, content, expected in cases:
            problem = problem_with(kind, content, expected)
            if problem:
                failed += 1
                print(f"FAILED ({kind}) {name}: {problem}")
        print(f"{kind}: {len(cases)} examples")
    if failed:
        sys.exit(f"error: {failed} failed. Either scripts/platforms.py is wrong, or its rules changed on purpose "
                 "and the examples need changing too.")
    print("All as expected.")


main()
