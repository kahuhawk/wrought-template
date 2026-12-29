## What changed (plain English)

<!-- Written by the agent, for someone who does not read Rust. -->

- **Behaviour that changed:**
- **Acceptance cases that cover it:**
- **New dependencies** (name, version, purpose; was it approved?):
- **Unsafe code:** none / where and why
- **Anything the agent was unsure about:**

## Self-review checklist

<!-- In priority order. Tick each one, or write why it does not apply. -->

- [ ] 1. The plain-English summary above matches the spec.
- [ ] 2. Nothing under `tests/acceptance/`, nor the harness `tests/acceptance.rs`, changed, or I have read every changed case file, treated a harness change as high risk, and asked for each change.
- [ ] 3. All acceptance cases pass on every runner and container listed in `wrought.toml`.
- [ ] 4. Surviving mutants in changed code: the coding agent explained each in plain English, and each is either fixed with a test or consciously accepted.
- [ ] 5. No new dependency (check the `Cargo.lock` diff), or every new one was approved.
- [ ] 6. No change to a protected path (`tests/acceptance.rs`, `wrought.toml`, `docs/BRIEF.md`, `docs/decisions/`, `.github/`, `deny.toml`, `.config/mutants.toml`, `AGENTS.md`, `CLAUDE.md`, `CODEOWNERS`, `rust-toolchain.toml`, `.githooks/`, `scripts/`) or to `[lints]` in `Cargo.toml`, or I have treated it as high risk: these change the rules or the checks themselves.
- [ ] 7. The review loop finished (AGENTS.md): the latest AI review is of this PR's latest commit, and every finding is fixed, disproved with proof, or deferred or accepted with an issue.
- [ ] 8. I read the `docs/ARCHITECTURE.md` changes. The design still makes sense, and any decision that deserves a record in `docs/decisions/` has one.
- [ ] 9. I pulled the branch and ran the binary myself against a real case.
