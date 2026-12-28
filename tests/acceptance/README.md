# wrought-placeholder acceptance criteria

Brief: [docs/BRIEF.md](../../docs/BRIEF.md)
Release: v0.1

These criteria say what the program must do, in the engineer's own words. Each one is
checked by a test in this folder. The coding agent must make the tests pass and must
never change anything here without the engineer's approval (AGENTS.md). How the tests
work is explained [after the criteria](#how-the-tests-work).

## Command shape

    wrought-placeholder --help
    wrought-placeholder --version

`-h` and `-V` are short forms of the same options.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Success |
| 2 | Usage error |

## Output rules

- Results go to stdout; errors and warnings go to stderr.
- No colour when output is not a terminal.
- Messages use the program's plain name on every platform (no `.exe`).

## Usage

Status: AGREED

A1. Unknown option

    Command: `wrought-placeholder --bogus`
    stdout: (empty)
    stderr:
        error: unexpected argument '--bogus' found

        Usage: wrought-placeholder

        For more information, try '--help'.
    Exit: 2

Test: `cmd/A1-unknown-option.toml`

A2. Help

    Command: `wrought-placeholder --help`
    stdout:
        {{description}}

        Usage: wrought-placeholder

        Options:
          -h, --help     Print help
          -V, --version  Print version
    stderr: (empty)
    Exit: 0
    Varies: description is exactly the one-line description in Cargo.toml.

Test: `cmd/help.toml`, with the complete expected text in `cmd/help.stdout`

A3. Version

    Command: `wrought-placeholder --version`
    stdout: `wrought-placeholder {{version}}`
    stderr: (empty)
    Exit: 0
    Varies: version is the program's version number. The test accepts any text here, so
            a new release doesn't need to change it.

Test: `cmd/version.toml`

---

# How the tests work

## Writing criteria

- **IDs are permanent.** Each capability has a letter and each case a number (`A1`, `T3`).
  Never reuse or renumber one. A dropped case stays as `X3. (removed in v0.2: reason)`,
  with no test behind it.
- **Status is per capability:** `DRAFT` until every open question (`DECIDE:`) that affects
  it is answered, then `AGREED`. Work on a capability starts only when it is `AGREED`.
- **Every case gives stdout, stderr and Exit.** Write `(empty)` for a stream that must
  contain nothing.
- **Expected text is literal,** except for a `{{name}}`, which marks a part that varies and
  is explained in a `Varies:` line. Angle brackets are ordinary characters.
- **Programs with a window, and servers,** use the same IDs with `Given:`, `When:`,
  `Then:` and `Check:` lines instead.

The Wrought guide, section 12.2, has the full template and the optional lines.

## Who writes the tests

The engineer always writes the criteria. The tests are written by the engineer, or [L3]
drafted from the criteria by a test-drafting agent from a different model family than the
one writing the code, and never by the implementing agent. (Without a test-drafting
agent, the coding agent may draft tests for programs with a window and for servers, in a
separate commit before the code.) The engineer reads every drafted test, corrects it, and
commits it *before* implementation starts.

A new test for behaviour that isn't built yet will fail. That's expected: the coding
agent's job is to make it pass.

There are two kinds of test. Use a case file wherever it can check the whole criterion,
and an integration test for the rest.

## Case files

A case file is a small `.toml` file that names the program, the arguments to give it, and
what should happen. The runner finds them by itself, but only in these places:

| Folder | Runs on |
|---|---|
| `cmd/` | Every platform |
| `cmd/linux/` | Linux only |
| `cmd/windows/` | Windows only |
| `cmd/<os>/` | Only the system Rust calls `<os>`: `macos`, `freebsd` and so on, in lower case |

A platform's cases only run if the project is tested on that platform. So the suite
**fails**, naming the folder, if a platform has cases but `wrought.toml` lists no test
runner or container for it. It goes by the words in the runner's label: `ubuntu` means
Linux, and any other system must appear by its own name, as in `macos-26`.

Only files ending in `.toml` are cases. Other file types (`.md`, `.trycmd`) and other
folders are not. So that nothing is skipped silently, the suite **fails** if it finds
anything in these folders except cases and the files that belong to them:

| Next to `T1-example.toml` | What it is |
|---|---|
| `T1-example.stdout`, `.stderr` | Expected output, when it's too long to put in the case itself |
| `T1-example.stdin` | Input to give the program |
| `T1-example.in/` | Folder of files to start in |
| `T1-example.out/` | Files that must exist afterwards |

Start the name with the criterion's ID, as in `T1-connect-success.toml`. (`help.toml` and
`version.toml` are older than this rule. They keep their names because `wrought-new`, the
tool that creates new projects, looks for `help.stdout`.)

```toml
# A3. What this case checks, in one line.
bin.name = "wrought-placeholder"   # the program to run
args = ["--version"]               # its arguments, one per quoted item
status.code = 0                    # the exact exit code
stdout = """
wrought-placeholder [..]
"""
stderr = ""                        # "" means "must print nothing on stderr"
```

- **State both `stdout` and `stderr`.** One you leave out is not checked at all.
- **`[..]`** matches anything within a line. Use it only for a `{{name}}` where any text
  is acceptable. If the value must meet a condition, write an integration test.
- **Environment variables:** `env.add.NAME = "value"`.
- **Working folder:** add `fs.sandbox = true` to start in a fresh, empty temporary folder.
  Without it, and without a `.in/` folder, the program starts in the project folder.
- **Line endings** are normalised, so the same case passes on Linux and Windows.
- **No case may be skipped.** The suite **fails** and names the case if it is turned off
  with `status = "skipped"` or `bin = "ignore"`, or if `bin.name` is misspelt (which would
  otherwise skip it without a word).

## Integration tests

These are for criteria a case file can't check, such as those that need a server running
or a value within a range. They are written in Rust, in `integration/`. To add one for
criterion T1:

1. Create `integration/acceptance_t1_connect_success.rs`. The name is always
   `acceptance_<id>_<short_name>.rs`, all in lower case, including the ID. Give the test
   inside it the same name.
2. Register it by adding one line to `integration/mod.rs`, in alphabetical order:

   ```rust
   mod acceptance_t1_connect_success;
   ```

A test file that isn't registered would never run, so the suite **fails** and names the
file until its line is added. The same happens to a Rust file anywhere else in this folder
outside `cmd/`.

The test must get the program from `crate::program_under_test()`, which picks the same
program the case files use:

```rust
//! T1. Quote the criterion here.

use std::process::Command;

#[test]
fn acceptance_t1_connect_success() {
    let output = Command::new(crate::program_under_test())
        .arg("--version")
        .output()
        .expect("the program should start");

    assert_eq!(output.status.code(), Some(0));
    assert!(output.stdout.starts_with(b"wrought-placeholder "));
    assert!(output.stderr.is_empty());
}
```

**An unfinished test must fail,** never pass or be ignored. Until it can check the
criterion, its body is this one line, with the criterion's ID:

```rust
panic!("acceptance criterion T1 not yet implemented");
```

Reusable test equipment, such as a local test server, belongs outside this folder.

## Running the tests

```sh
cargo test --locked --test acceptance
```

This runs both kinds against the program `cargo` just built. Setting `BIN_UNDER_TEST` runs
them against another copy instead, such as a downloaded release:

```sh
BIN_UNDER_TEST=/path/to/wrought-placeholder cargo test --locked --test acceptance
```
