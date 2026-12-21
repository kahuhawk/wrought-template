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
- [ ] 2. Nothing under `tests/acceptance/` changed, or I have read every changed case file and asked for each change.
- [ ] 3. All acceptance cases pass on all three matrix legs (ubuntu-24.04, ubuntu-26.04, windows-latest).
- [ ] 4. Surviving mutants in changed code: the coding agent explained each in plain English, and each is either fixed with a test or consciously accepted.
- [ ] 5. No new dependency (check the `Cargo.lock` diff), or every new one was approved.
- [ ] 6. No change to `.github/`, `deny.toml`, `AGENTS.md`, `CLAUDE.md` or `CODEOWNERS`, or I have treated it as high risk: these change the rules themselves.
- [ ] 7. [L2/L3] AI review findings (Codex, Antigravity) addressed or consciously dismissed. If the local-model summary disagrees with this description, I found out why.
- [ ] 8. I read the `docs/ARCHITECTURE.md` changes. The design still makes sense, and any decision that deserves a record in `docs/decisions/` has one.
- [ ] 9. I pulled the branch and ran the binary myself against a real case.
