# AGENTS.md

The shared contract for every coding agent working in this repository. The engineer does not read Rust: they judge behaviour, tests and documents, so the rules below exist to keep those trustworthy. Do not keep a second copy of these rules anywhere; other agents' files point here.

## Commands

```sh
git config core.hooksPath .githooks          # once per clone: run the pre-push checks below on every push
cargo fmt --all -- --check
cargo clippy --locked --all-targets --all-features -- -D warnings
cargo test --locked --all-features           # includes the acceptance cases in tests/acceptance/
cargo deny --locked check
RUSTDOCFLAGS="-D warnings" cargo doc --locked --no-deps
scripts/module-map.sh                         # regenerate docs/module-map.txt (--check to compare only)
cargo clippy --locked --all-targets --target x86_64-pc-windows-msvc -- -D warnings   # Windows lint from Linux
```

Work on a feature branch, never on main. Open the PR with `gh` when done.

After opening a PR, if `wrought-pr-assist` is on the PATH, start it detached and don't wait for it (create the log folder first if it's missing). If it isn't installed, skip this step.

```sh
nohup wrought-pr-assist <n> </dev/null >>~/.local/state/wrought/pr-assist.log 2>&1 &   # <n> is the PR number
```

## Build and toolchain

- The toolchain is pinned in `rust-toolchain.toml`. Do not change it without being asked.
- `Cargo.lock` is committed. All cargo commands in scripts and CI use `--locked` (except `cargo fmt`, which has no such flag).
- Zero compiler warnings and zero Clippy warnings on BOTH Linux and Windows.

## Dependencies

- Do not add a new crate without stating its name, version, purpose, download count and maintenance status, and getting approval. Verify the exact crate name on crates.io; typosquatted and hallucinated crate names are a known attack vector.
- Prefer the standard library and existing dependencies over new crates.
- Every dependency's licence must be allowed by `deny.toml`.
- Platform-specific dependencies go in `Cargo.toml` under `[target.'cfg(windows)'.dependencies]` or `[target.'cfg(target_os = "linux")'.dependencies]`. Platform-specific code goes behind `#[cfg(...)]`. These are different mechanisms; use both.

## Cross-platform correctness

- Use `std::path::Path`/`PathBuf` and `Path::join`; never build paths with string slashes.
- Do not assume paths, filenames or environment values are UTF-8; handle `OsStr`/`OsString`.
- Do not compare `canonicalize()` output with string paths; on Windows it returns `\\?\` prefixed paths (use the `dunce` crate if a normal path is needed).
- Assume filesystems may be case-insensitive.
- Files cannot be deleted or renamed while open on Windows. Close handles (drop) before remove/rename, including in tests and tempdir cleanup.
- Normalise line endings before comparing text output in tests; never assert on raw `"\n"` from a child process without accounting for CRLF.
- Executable names differ (`.exe`). In tests, locate binaries via assert_cmd/trycmd, never by a hardcoded name. Honour `BIN_UNDER_TEST` (see `tests/acceptance.rs`).
- User-facing output (help, usage, error messages) always uses the program's plain name, never the executable file name, so it is identical on every OS.
- Shutdown handling: Ctrl-C/console control events on Windows, SIGINT/SIGTERM on Linux. Use a crate that abstracts both (e.g. `ctrlc` or `tokio::signal`) and test both.
- File permissions and executable bits are a Unix-only concept; gate any use behind `cfg(unix)`.

## Tests

- Every feature gets unit tests and functional tests.
- Never modify or delete anything under `tests/acceptance/`, or `tests/acceptance.rs` (the harness that runs those cases and checks none are skipped), without explicit approval. If an acceptance case looks wrong, stop and say why.
- Parsers, encoders and protocol code get property tests (proptest) as well as example tests.
- A test that only restates the implementation is not a test. Tests must assert behaviour against the spec, including error paths.
- Never edit `.config/mutants.toml` (the cargo-mutants exclude list) without explicit approval; propose an equivalent-mutant exclusion in plain English for the engineer to approve.

## Explaining work (the engineer does not read Rust)

- Every PR description states, in plain English: what behaviour changed, which acceptance cases cover it, any new dependency, any unsafe code, and anything you were unsure about. Use `.github/pull_request_template.md`.
- When asked about a surviving mutant, explain in plain English what behaviour is untested, then propose a test.

## Documentation

- Before planning a change, read `docs/BRIEF.md` (what the tool is for and must never do), `docs/ARCHITECTURE.md` and any decision records it links to. Never change `docs/BRIEF.md`.
- In the same PR as the code, update `docs/ARCHITECTURE.md` whenever modules, public interfaces, data flow or dependencies change. Keep it at module and abstraction level: no individual helper functions, no timestamps.
- Regenerate `docs/module-map.txt` (`scripts/module-map.sh`) whenever the module structure changes.
- Every public item has a doc comment (enforced by the `missing_docs` lint).
- When the engineer makes a design decision, draft a decision record in `docs/decisions/` from what they said, for their approval. Never write or change a decision record on your own initiative.

## Review rules (read by Codex review and Antigravity)

- Flag: behaviour that doesn't match `tests/acceptance/README.md`; anything `docs/BRIEF.md` says the tool must never do; tests that restate the implementation instead of checking the spec; new dependencies not mentioned in the PR description; panics or unwraps on untrusted input (network data, arguments, files); unsafe code; lint or mutation-testing suppressions (`#[allow(...)]`, `.config/mutants.toml`); design changes not reflected in `docs/ARCHITECTURE.md`; changes to output format, exit codes or flag names (a contract users' scripts depend on); any change to the protected files listed in `CODEOWNERS`.
- Report in plain English, most serious first, with numbered IDs, the user impact and a concrete trigger, so a non-Rust reader can judge each point. Skip style nitpicks that rustfmt and Clippy already cover. If there are no real issues, say so.

## Commits

- Conventional Commits format (`feat:`, `fix:`, `refactor:`, `test:`, `chore:`, `docs:`, with `!` or `BREAKING CHANGE:` for breaking changes). Commit messages describe why, not just what.
- Never amend, rebase or rewrite the engineer's commits (especially the acceptance-tests commit), and never create or push tags.
