# Acceptance tests

These tests say what the program must do, in the engineer's own words. The coding
agent must make them pass and must never change them without the engineer's approval
(AGENTS.md). Every pull request that touches this folder gets read first (CODEOWNERS,
PR checklist item 2).

There are two parts: the **criteria** (below, plain English) and the **case files**
(`cmd/`, one file per check). Every criterion should be covered by at least one case.

## Criteria

<!-- Write each behaviour the program must have, numbered, before any code is written:
     inputs, expected output, error cases, and anything that differs between Linux and Windows. -->

1. `wrought-placeholder --help` prints a one-line description, the usage line and the list
   of options, and exits successfully. Case: `cmd/help.toml`.
2. `wrought-placeholder --version` prints the program name followed by its version number,
   and exits successfully. Case: `cmd/version.toml`.

## How a case file works

Each case is a small `.toml` file in `cmd/` that names the program, the arguments to
give it, and what should happen:

```toml
# What this case checks, in one line.
bin.name = "wrought-placeholder"   # the program to run
args = ["--version"]            # its arguments, one per quoted item
status = "success"              # or "failed", or a specific exit code: status.code = 2
stdout = """
wrought-placeholder [..]
"""
stderr = ""                     # "" means "must print nothing on stderr"
```

- **Expected output** goes either inline (`stdout = """..."""`, as above) or in a file
  next to the case with the same name and the ending `.stdout` (for example
  `help.toml` + `help.stdout`). Use the separate file when the output is more than a
  few lines. `.stderr` works the same way for error output.
- **Input**: `stdin = "..."`, or a `.stdin` file next to the case.
- **Environment variables**: `env.add.NAME = "value"`.
- **Parts that legitimately vary** (version numbers, timestamps, temporary paths) are
  written as `[..]`, which matches anything on that line. A line containing only `...`
  matches any number of whole lines. Use both sparingly: everything else must match
  exactly.
- **Line endings** are normalised, so the same case passes on Linux and Windows.
- Leave out `stdout` or `stderr` entirely if you don't care what they contain.

## Adding a case

Add a new `.toml` file (and its `.stdout`, if any) to `cmd/`. No code changes are
needed: `tests/acceptance.rs` runs every case it finds. Then run:

```sh
cargo test --locked --test acceptance
```

A new case for a behaviour that isn't built yet will fail. That's expected: the
agent's job is to make it pass.

## Platform-specific cases

Put cases that should only run on one operating system in `cmd/linux/` or
`cmd/windows/`. Everything directly in `cmd/` runs on both.

## Who writes the case files

The engineer always writes the criteria above. The case files are written by the
engineer, or [L3] drafted from the criteria by a test-drafting agent from a different
model family than the one writing the code, and never by the implementing agent. The
engineer reads every drafted case, corrects it, and commits it in their own commit
*before* implementation starts.

## Testing a release binary

By default the cases run the binary `cargo` just built. Setting `BIN_UNDER_TEST` runs
them against another copy instead, such as a downloaded release artifact:

```sh
BIN_UNDER_TEST=/path/to/wrought-placeholder cargo test --locked --test acceptance
```

## GUI and server programs

Their behaviour can't be checked by running a command and reading its output. Write the
criteria as a numbered list above as usual. The agent then implements each one as a
named test (`acceptance_01_...`, `acceptance_02_...`), and you check that the names and
the list of passing tests match your criteria.
