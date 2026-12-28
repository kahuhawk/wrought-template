#!/usr/bin/env python3
"""Tests scripts/platforms.py on the example files in scripts/test-platforms/.

good/<name>.toml  must be accepted; good/<name>.expected holds what "matrix" and then
                  "checks" print for it.
bad/<name>.toml   must be refused; bad/<name>.expected holds the error message. With no
                  .toml beside it, the case is a missing file.

In an .expected file, [..] matches anything within a line, as in the acceptance cases.
To add a case, add both files; there is no list to update.

Usage:  scripts/test-platforms.py
Needs:  Python 3.11 or newer; nothing else.
Exit status: 0 = every case is as expected; 1 = at least one isn't.
"""

import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = HERE / "test-platforms"

# Without this, the reader adds a line for GitHub's pages, and the bad files here would
# show up there as if they were real errors.
ENVIRONMENT = {name: value for name, value in os.environ.items() if name != "GITHUB_ACTIONS"}


def read(command, file):
    """Runs the reader; returns its exit status, output and error message."""
    result = subprocess.run(
        [sys.executable, HERE / "platforms.py", command, file],
        capture_output=True, encoding="utf-8", env=ENVIRONMENT, check=False,
    )
    return result.returncode, result.stdout, result.stderr


def matches(expected, actual):
    pattern = ".*".join(re.escape(part) for part in expected.split("[..]"))
    return re.fullmatch(pattern, actual) is not None


def problem_with(kind, expected_file):
    """What went wrong with one case, or None."""
    file = expected_file.with_suffix(".toml")
    expected = expected_file.read_text(encoding="utf-8")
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


def main():
    failed = 0
    for kind in ("good", "bad"):
        cases = sorted((CASES / kind).glob("*.expected"))
        problems = {case.stem: problem_with(kind, case) for case in cases}
        for file in (CASES / kind).iterdir():
            if file.suffix not in (".toml", ".expected"):
                problems[file.name] = "this file is neither .toml nor .expected, so nothing uses it."
            elif not file.with_suffix(".expected").exists():
                problems[file.name] = "there is no .expected file beside it, so nothing uses it."
        if not cases:
            problems["(none)"] = "there are no cases, so nothing was tested."
        for name, problem in problems.items():
            if problem:
                failed += 1
                print(f"FAILED {kind}/{name}: {problem}")
        print(f"{kind}: {len(cases)} cases")
    if failed:
        sys.exit(f"error: {failed} failed. Either scripts/platforms.py is wrong, or its rules changed on purpose "
                 "and the example files need changing too.")
    print("All as expected.")


main()
