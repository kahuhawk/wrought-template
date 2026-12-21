# 0001: Record design decisions

- **Status:** Accepted
- **Date:** 2026-12-22

## Context

The engineer does not read Rust, and most of the code is written by an AI agent. The
code shows *what* was built and `docs/ARCHITECTURE.md` describes *how*, but neither
says *why* a design was chosen. Without that, a later change (by the engineer, a new
agent session or another maintainer) can quietly undo a deliberate choice, and nobody
can tell whether an old reason still holds.

## Options considered

1. **No records.** Keep the reasons in PR descriptions and chat history. Costs nothing
   now, but the reasons are scattered and hard to find later.
2. **A "decisions" section inside ARCHITECTURE.md.** One file, but it grows without
   limit, and the agent edits ARCHITECTURE.md in every PR, so reasons could drift with it.
3. **One short file per decision in `docs/decisions/`.** Each decision is written once,
   reviewed once, and never edited after it is accepted.

## Decision

Option 3. Each decision gets a numbered one-page record here (`NNNN-short-title.md`)
with these sections: Context, Options considered, Decision, Consequences. The engineer
makes the decision. The agent may draft the record from what the engineer said, but
never writes or changes one on its own initiative (AGENTS.md). Records are never
deleted. A later record can supersede an earlier one, saying so in both.

## Consequences

- The reasons behind the design survive changes of agent, tool or maintainer.
- Agents read the linked records before planning a change, so they are less likely to
  undo a decision by accident.
- It costs a few minutes per real decision. Records are owned in CODEOWNERS, so changes
  to them stand out in review.
