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

After opening a PR, if `wrought-pr-assist` is on the PATH, start it detached and don't wait for it. If it isn't installed, skip this step.

```sh
# <n> is the PR number
mkdir -p ~/.local/state/wrought && nohup wrought-pr-assist <n> </dev/null >>~/.local/state/wrought/pr-assist.log 2>&1 &
```

## Build and toolchain

- The toolchain is pinned in `rust-toolchain.toml`. Do not change it without being asked.
- `wrought.toml` lists the systems every PR is tested on. Do not change it without being asked.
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

## The review loop

Every PR goes through this loop. Follow it step by step: it is how an independent AI from another model family checks your work, and how the engineer stays in charge without reading Rust.

1. **Open the PR and start the review.** Open it with `gh`, then start `wrought-pr-assist` as shown under Commands. Don't wait idle: carry on with anything that doesn't change this PR.
2. **Wait for the review of the PR's latest commit.** `wrought-pr-assist <n> --status` shows where it has got to. Use the review only if its "Reviewed commit" is the PR's latest commit. If the review failed, was skipped or is marked partial, say so to the engineer; never treat a missing or partial review as a clean one.
3. **Check every finding against the code yourself.** Read the code it points to and, wherever possible, try its trigger on the real program (a checked trigger). Decide AGREE or DISAGREE for each, with your evidence. Never act on a finding you haven't checked, and never dismiss a High or Medium finding without proof: an existing test, a new test, or a checked trigger.
4. **Report to the engineer and ask before changing anything.** In plain English, one message covering all the findings: each finding, your verdict and evidence, the fix you propose, and whether it changes behaviour a user would see. Ask one clear question: which fixes to make. Recommend an option for each finding (fix now; defer, for Low findings only; or disagree with proof). Only the engineer may accept a risk. Ask especially for anything that changes user-visible behaviour, touches a protected path, or disagrees with a High finding. From the second round on, start the message with the line `Step 9: same kind as last round? yes/no`, with the reason, before proposing any fix. If the answer is yes, don't propose fixes for the instances: bring it as a design question, as step 9 says. The line is there because a repeat is easy to miss while busy fixing, and a missing line is easy for the engineer to spot.
5. **Fix what the engineer approves,** on the same branch. Each fix comes with a test that fails before it and passes after. Run the local checks, then push.
6. **Record the outcome.** First open an issue for each finding that is deferred or whose risk was accepted (see "Issues for findings not fixed"), then post the verdict comment for the reviewed commit, with those issue numbers in it.
7. **Have the new commit reviewed.** If anything in the PR changed, start `wrought-pr-assist <n>` again and go back to step 2. A commit that only brings in `main`, with no change to the PR's own files, needn't be reviewed again; say so to the engineer.
8. **Stop when the PR is ready,** and tell the engineer: the latest review is of the PR's latest commit, every finding in it is fixed, disproved with proof, or deferred or accepted with an issue, CI passes, and there are no conflicts. Summarise the rounds, the findings and your verdicts, and point out the checklist items that need the engineer's attention (protected paths especially).
9. **Don't loop for ever.** After three review rounds, or as soon as the findings stop getting smaller, stop and ask the engineer whether to carry on, split the PR, or defer the remaining Low findings. **If two rounds in a row find the same kind of problem** (for example, another way the same input is misread), stop fixing instances and bring it to the engineer as a design question: a recurring kind of finding means the design needs to change, not just the code. Step 4's report says each round whether this applies. If the review is refused because the PR is too big, propose a split that keeps each piece of code together with its spec or tests.

Never merge a PR, approve your own work, push to `main`, rewrite the engineer's commits, change a protected path without explicit approval, or close an issue except through the PR that fixes it (`Closes #<n>`). The one exception is a risk-accepted issue, which is closed as soon as it's opened (see "Issues for findings not fixed"). The engineer makes the final merge.

## Issues for findings not fixed

A finding that isn't fixed in its PR becomes a GitHub issue, so nothing owed lives only in a PR comment. Open it with `gh` before posting the verdict that refers to it.

| Verdict | Issue |
|---|---|
| AGREE, fixed in the PR | None. |
| AGREE, deferred (Low findings only, with the engineer's agreement) | Open it, labelled `review-finding`, `deferred`, `severity:low` and `reviewer:<name>`. The verdict says `Action: deferred to #<n>`. It stays open until the fix PR closes it. |
| AGREE, risk accepted (the engineer's decision only) | Open it with the engineer's reason, labelled `review-finding`, `risk-accepted`, `severity:<level>` and `reviewer:<name>`, then close it at once. The verdict says `Action: risk accepted in #<n>`. |
| DISAGREE | None: the verdict's proof is the record. |

- **Title:** `[F2] <the problem in a few plain words>`, using the finding's ID exactly as the review gave it.
- **Body:** exactly these headings, the same as the form in `.github/ISSUE_TEMPLATE/review-finding.yml` (`gh` can't fill in the form, so write them yourself), with plain-English text under each:

  ```markdown
  ### Reviewer
  Antigravity (gemini-4-neon, medium effort)

  ### Severity
  Low

  ### Found in
  #12, commit 9c302726154f

  ### Problem
  What goes wrong, and for whom.

  ### Trigger
  What causes it.

  ### Location
  src/lib.rs, function parse_arguments

  ### What happens next
  Will be fixed in the next PR.
  ```

  Give the reviewer with its model and effort as the review comment does, and the **reviewed** commit. **Location** gives each file's full path from the project's root: `wrought-pr-assist` uses it to remind later PRs that change those files. **What happens next** is the PR it will be fixed in, or, for an accepted risk, the engineer's reason.
- `<name>` is the reviewer's name exactly as the review comment and the verdict give it, in lower case: `reviewer:antigravity`, `reviewer:codex`. The label names the tool only; its model and effort go in the body, because they change over time. If a label doesn't exist yet, create it with `gh label create`.
- The PR that fixes a deferred finding says `Closes #<n>` in its description.

## Review rules (read by Codex review and Antigravity)

- Flag: behaviour that doesn't match `tests/acceptance/README.md`; anything `docs/BRIEF.md` says the tool must never do; tests that restate the implementation instead of checking the spec; new dependencies not mentioned in the PR description; panics or unwraps on untrusted input (network data, arguments, files); unsafe code; lint or mutation-testing suppressions (`#[allow(...)]`, `.config/mutants.toml`); design changes not reflected in `docs/ARCHITECTURE.md`; changes to output format, exit codes or flag names (a contract users' scripts depend on); any change to the protected files listed in `CODEOWNERS`.
- Report in plain English, most serious first, with numbered IDs, the user impact and a concrete trigger, so a non-Rust reader can judge each point. Skip style nitpicks that rustfmt and Clippy already cover. If there are no real issues, say so.

## Verdict comment

Once you have acted on AI review findings, post your verdicts as a new comment on the PR in exactly this format, because a program reads it:

```markdown
<!-- wrought-verdicts v1 -->
## Verdicts on the AI review of commit `9c302726154f`

### [F1] Antigravity: AGREE
- Why: an empty host name crashes the program instead of giving an error message.
- Proof: none
- Effect: behaviour change
- Action: fixed in `abc1234`, with a test

### [C1] Codex: DISAGREE
- Why: the timeout can never be zero, because the option refuses it.
- Proof: existing test `rejects_zero_timeout`
- Effect: none
- Action: none
```

- The first line is always `<!-- wrought-verdicts v1 -->`. The heading gives the **reviewed** commit as the review states it, not the commit with the fixes. Findings on different commits get separate comments.
- One block per finding, with its ID and reviewer exactly as in the pr-assist comment, then AGREE or DISAGREE. All four lines are always there, in this order, each on one line, in plain English.
- **Proof** starts with `existing test`, `new test`, `checked trigger` (the trigger was tried on the real program; say what happened) or `none`. Disagreeing with a High or Medium finding needs one of the first three.
- **Effect** is what a fix changes: `none`, `behaviour change` (something a user would see), `criteria gap` (tests/acceptance/README.md doesn't cover it), or `behaviour change, criteria gap`.
- **Action** starts with `fixed`, `test added`, `document changed`, `criteria changed`, `deferred to #<n>` (see below), `risk accepted in #<n>` (only the engineer decides this) or `none`. `#<n>` is always a real issue, opened before the verdict is posted (see "Issues for findings not fixed").
- **Deferring a small finding.** A Low finding that can't affect anything real before the next PR may be deferred instead of holding up the merge: the verdict is AGREE with `Action: deferred to #<n>`, where `#<n>` is the issue opened for it, and the PR that fixes it says `Closes #<n>`. Medium and High findings are never deferred. A deferred finding is still owed: the collector lists every deferral whose fix hasn't been merged, so small cuts are fixed now or next, never "later" in the vague sense.
- To change a verdict, post a new comment with just that finding; the latest verdict counts.

## Escaped-defect line

A bug found after it was merged starts as an issue labelled `escaped-defect`, with the headings of `.github/ISSUE_TEMPLATE/escaped-defect.yml`: Problem, Trigger, Version or commit, Location, Brought in by. If there isn't one yet, open it before the fix. The PR that fixes it says `Closes #<n>`.

In the description of every `fix:` PR, add this line, on a line of its own and one per defect:

```text
Escaped defect: from #12, cause CODE: the retry loop never stopped when the server refused the connection
```

- `from #<n>` is the merged PR that brought the defect in, or `from unknown`.
- The cause is `SPEC` (the criteria didn't cover it or were wrong), `CODE` (the criteria were right, the code was wrong) or `TEST` (the code was wrong and the tests should have caught it), then the reason in one plain-English line.
- If the fix is for something that never reached main as a defect, write `Escaped defect: none: <why>`, so a forgotten line can be told from one that doesn't apply.

## Commits

- Conventional Commits format (`feat:`, `fix:`, `refactor:`, `test:`, `chore:`, `docs:`, with `!` or `BREAKING CHANGE:` for breaking changes). Commit messages describe why, not just what.
- Never amend, rebase or rewrite the engineer's commits (especially the acceptance-tests commit), and never create or push tags.
