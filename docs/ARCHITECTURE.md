# Architecture

<!--
Plain-English design document (spec section 5a). The coding agent updates it in the
same PR as any change to modules, public interfaces, data flow or dependencies; the
engineer reads its diff in every PR. Keep it at module level and proportional to the
code: half a page for a small tool, a few pages at most. No helper functions, no
timestamps. The actual module tree is in module-map.txt (generated; do not edit).
-->

## Purpose

A placeholder command-line tool. It exists so a new project starts with every gate
(formatting, linting, tests, supply-chain checks, documentation checks) already working.
Its only behaviours are `--help` and `--version`; see the
[acceptance criteria](../tests/acceptance/README.md).

*Replace this with what your program does, in two or three sentences.*

## Modules

| Module | Responsible for | Must not |
|---|---|---|
| `main` (`src/main.rs`) | Reading the command line and handing it to the library. | Contain any logic; everything else belongs in the library. |
| crate root (`src/lib.rs`) | The command-line definition (`Cli`) and running the program (`run`). | Print or exit by itself; it returns text and lets `main` do the output. |

## Data flow

```mermaid
flowchart LR
    args[Command-line arguments] --> main[main: parse]
    main -->|Cli| run[library: run]
    run -->|text| stdout[Standard output]
    main -->|--help / --version / bad arguments| clap[clap prints help, version or error and exits]
```

## Main abstractions

- **`Cli`**: the full description of what the program accepts on its command line.
  It exists so that argument handling is defined in one place, documented, and testable
  without running the binary.

## External dependencies

| Crate | Used for |
|---|---|
| `clap` | Parsing command-line arguments; generates `--help` and `--version`. |
| `trycmd` (tests only) | Running the plain-text acceptance cases in `tests/acceptance/`. |

## Decisions

- [0001: Record design decisions](decisions/0001-record-decisions.md)
