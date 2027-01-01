<!-- wrought-new: template-only text starts -->
# wrought-template

[![Project Status: WIP – Initial development is in progress, but there has not yet been a stable, usable release suitable for the public.](https://www.repostatus.org/badges/latest/wip.svg)](https://www.repostatus.org/#wip)

> **Work in progress: not yet ready for use.** Wrought is being built in the open, and this template will change without notice. It's public so the work can be seen, not because it's ready to rely on.

The starting point for every **Wrought** project.

Wrought is a way of building Rust software with AI coding agents that you can trust
without reading the code yourself. The agent writes the code, but it doesn't get to
decide whether that code is good. That's decided by:

- **acceptance tests you write yourself**, in plain text, which the agent must make pass
  and may not change;
- **automatic checks** (formatting, linting, tests, dependency and licence checks,
  documentation checks) that run on every change;
- **a design document** the agent keeps up to date, which tools and other AI models
  cross-check;
- **your own review** of behaviour and risk signals, guided by a checklist.

This repository is a GitHub *template*: you don't work in it directly. You create each
new project from it, and the project starts with all of the above already wired up.
The program inside is a placeholder that only supports `--help` and `--version`. It's
there so every check has something real to check from day one.

The full specification and user guide are in the
[Wrought documentation repository](https://github.com/kahuhawk/wrought) (not public yet).

## Starting a new project

Use `wrought-new`, from the `tools/` folder of the
[Wrought documentation repository](https://github.com/kahuhawk/wrought) (not public
yet). One command does everything in the next section, then checks the result:

```sh
path/to/wrought/tools/wrought-new <project-name>
```

## Starting a new project by hand

1. **Create the repository.** On GitHub, click **Use this template** → **Create a new
   repository**. Make it public: the free tier of GitHub's rulesets and build
   attestations only covers public repositories. Then clone it.

2. **Replace the placeholder name.** The program in this template is called
   `wrought-placeholder`, a name used for nothing else, so it is safe to replace
   everywhere. Rust spells it with underscores (`wrought_placeholder`) inside code, so
   replace that form too. This finds every mention:

   ```sh
   git grep -n -e wrought-placeholder -e wrought_placeholder
   ```

   Then run these, which put the lines the formatter sorts by name back in order and
   update the two files that record the name:

   ```sh
   cargo fmt --all
   cargo update --workspace
   scripts/module-map.sh
   ```

3. **Make it yours.** Replace the description, "Placeholder tool for the Wrought project
   template.", in `Cargo.toml`, `tests/acceptance/cmd/help.stdout` and this README. Change
   the owner in `CODEOWNERS`, and the copyright line in `LICENSE-MIT` and at the end of
   this README. Delete this README's template-only text, which is everything above the
   second title.

4. **Choose the systems to test on** in `wrought.toml`. If Windows isn't one of them, also
   take it out of `AGENTS.md`, `deny.toml` and `rust-toolchain.toml`.

5. **Turn on the pre-push checks** (once per clone):

   ```sh
   git config core.hooksPath .githooks
   ```

6. **Apply the repository settings.** A repository created from a template copies the
   files, but not GitHub's settings or branch protection rules. This applies them, and
   is safe to run again:

   ```sh
   scripts/setup-repo.sh <owner>/<repository>
   ```

   From then on `main` only changes through a pull request that passes every required
   check. Pull requests are squashed into one commit named after the PR title, so write
   the title as a Conventional Commit (`feat: ...`, `fix: ...`). GitHub deletes a pull
   request's branch once it is merged; delete your own copy yourself.

7. **Write your first acceptance criteria** in `tests/acceptance/README.md`, replacing
   the placeholder ones, and add case files for them. That folder's README explains how.

8. **Describe the program** in `docs/ARCHITECTURE.md` (a few sentences under
   *Purpose* is enough to begin with). Then hand the work to your coding agent on a
   feature branch.

---

*Everything below is what a new project's README starts with.*

<!-- wrought-new: template-only text ends -->
# wrought-placeholder

Placeholder tool for the Wrought project template.

This project is built with **Wrought**, a way of building Rust software with AI coding
agents in which acceptance tests written by a person, and automatic checks, decide
whether the code is good.

## What's in here

| File or folder | What it's for |
|---|---|
| `AGENTS.md` | The rules every coding agent must follow. Read by most agents automatically. |
| `CLAUDE.md` | One line that points Claude Code at `AGENTS.md`, so there's only one copy of the rules. |
| `tests/acceptance/` | **Your** tests: plain-English criteria plus one small text file per check. The agent may not change them. |
| `tests/acceptance.rs` | The small program that runs every acceptance case. You never need to edit it. |
| `wrought.toml` | The systems this project is tested on and released for. The only place to change them. |
| `src/` | The program itself: the logic is in `lib.rs`; `main.rs` only reads the command line. |
| `docs/ARCHITECTURE.md` | How the program is designed, in plain English. The agent updates it with every design change. |
| `docs/module-map.txt` | The program's actual structure, generated by a tool (`scripts/module-map.sh`). Checks catch it going stale. |
| `docs/decisions/` | One short page per design decision you make, recording *why*. |
| `Cargo.toml`, `Cargo.lock` | The project's settings and the exact versions of everything it depends on. |
| `rust-toolchain.toml` | Pins the exact Rust compiler version, so every machine builds the same way. |
| `deny.toml` | Which dependencies are acceptable: licences, sources, known security problems. |
| `.config/mutants.toml` | Planted bugs you have agreed no test could ever catch, so mutation testing skips them. Empty to begin with. |
| `CODEOWNERS` | Marks the files that change the rules themselves. Pull requests touching them need extra care. |
| `.github/pull_request_template.md` | The self-review checklist that appears on every pull request. |
| `.github/ISSUE_TEMPLATE/` | The forms for two kinds of issue: a review finding not fixed in its pull request, and a bug that reached `main`. |
| `.github/workflows/ci.yml` | The automatic checks GitHub runs on every pull request, plus a daily dependency check and weekly mutation testing. |
| `scripts/setup-repo.sh` | Applies the GitHub settings that make those checks compulsory. Run once per project, and again whenever the systems in `wrought.toml` change (that file says when). |
| `scripts/platforms.py` | Reads `wrought.toml` for the automatic checks and for `setup-repo.sh`, and explains any mistake in it. |
| `scripts/test-platforms.py` | Tests that reader on the example files in `scripts/test-platforms-good.txt` and `scripts/test-platforms-bad.txt`. The automatic checks run it. |
| `scripts/container-test.sh` | Runs the tests inside another Linux distribution, for projects that list one in `wrought.toml`. |
| `.github/dependabot.yml` | Proposes weekly dependency updates as pull requests. |
| `.githooks/pre-push` | Runs the main checks on your machine before each push. |
| `cliff.toml` | Turns commit messages into release notes. |
| `.gitattributes` | Keeps line endings consistent between Linux and Windows. |
| `SECURITY.md` | Tells people how to report a security problem privately. |
| `LICENSE-MIT`, `LICENSE-APACHE` | The licences (see below). |

## Everyday commands

| Command | What it does |
|---|---|
| `cargo test --locked` | Runs all tests, including your acceptance cases. |
| `cargo run -- --help` | Runs the program (everything after `--` goes to the program). |
| `.githooks/pre-push` | Runs every pre-push check by hand. |
| `scripts/module-map.sh` | Regenerates `docs/module-map.txt` after the structure changes. |
| `git cliff --unreleased` | Previews the release notes for the next version. |

The full list of check commands is in `AGENTS.md`.

## Requirements

A Linux workstation with `rustup` and Python 3.11 or newer (Ubuntu 24.04 and later
include it), plus these cargo tools: `cargo-deny`,
`cargo-modules` (version 0.28.0 exactly, because the module map depends on its output
format) and `git-cliff`. The Rust compiler version is installed automatically from
`rust-toolchain.toml` the first time you build.

## Licence

Copyright (c) 2026 kahuhawk. Dual-licensed under either the [MIT licence](LICENSE-MIT)
or the [Apache License, Version 2.0](LICENSE-APACHE), at your option. This is the usual
arrangement for Rust projects.
