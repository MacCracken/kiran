# kiran — Current State

> Refreshed with every phase. CLAUDE.md is preferences, process and procedures (durable); this file is **state** (volatile).

**Last updated**: 2026-12-29

## Version

**1.1.0** in `VERSION`, which stays there until the port's release milestone (M11) sets 2.0.0. The Rust crate 1.1.0 (tag `1.1.0`, 2026-12-23) is the last Rust release, and what is ported.

## Port progress

The plan of record is [`kiran-port-plan.md`](kiran-port-plan.md): 44 phases in 12 milestones.

| Phase | Status |
|---|---|
| **0.1 Freeze and scaffold** | done 2026-12-29 |
| **0.2 The probes P1 to P7** | done 2026-12-29 |
| **0.3 The oracle** | done 2026-12-29 |
| **0.4 The conflict sweep of the core** | done 2026-12-29 |
| 0.5 The conflict sweep of the rest | next |
| 0.6 The ledgers and gates | — |
| M1 to M11 | — |

### Phase 0.4, 2026-12-29

The core of 1.1.0, `world` to `profiler`, is held against the oracle. Every conflict is in the [register](conflicts.md), which has taken over the plan's table.

- **21 new rows**, C32 to C52: 5 change an answer, 12 only digits, 4 are lost to overflow or underflow. 46,000 calls were made for them, with inputs as games have them, on edges, and with f32s of any size.
- **Open for the maintainer**: C32 to C36. In each the documentation says one thing and the code does another.
- **References**: 57 now, 6 more than in 0.3, by both methods. `cross.py` confirms 66 known conflicts.
- **The tool**: `scripts/oracle/sweep.py` takes any program that answers calls. A program that answers exactly passed all of 1,782 calls, and one that is a step off was caught in all of them. From M1 on it judges the port.
- **1.1.0's side** was read off the crate, built outside `rust-old/`. Its 42 values in the core were run a second time and are as printed.

### Phase 0.3, 2026-12-29

The [oracle](../guides/oracle.md) is in `scripts/oracle/`: 51 references, each worked out in exact fractions in Python and once more with GMP and MPFR in C++.

- **Agreement**: with 120 random inputs for each function, the edges and the rows of the plan, 20,631 numbers and 2,002 decisions agree, and none differs. CI runs 30 for each, which takes 13 s on an idle machine.
- **The plan's conflicts**: all rows that the plan had come out as printed there: 45 results by both methods, and C13 after 4 h by the formula alone, as 864,000 ticks take too long one by one. C12 is a citation, so there is nothing to work out. The plan now gives the inputs of C15, C17, C19 and C22, which it had left out.
- **Within the limit after all**: 1.1.0's values for C21 and C25 are neighbours of the exact ones, so the limit alone would let them pass. They stay in the table: a port that rounds once gives the nearest value.
- **Planted faults**: 12, all caught. The first round missed one, a point exactly on an edge, because no input lay there. There are now 69 inputs on edges.

### Phase 0.2, 2026-12-29

All seven probes are answered, in [`probes.md`](probes.md), and none changes a decision. `scripts/probes/run.py` runs a probe on three targets and compares; `scripts/port-fit.py` got `--sizes`, `--pairs` and `--missing`. P3 stays as a suite.

- **Found missing**: abaco, sankoch and vani for `audio`, avatara for `world`.
- **Gaps in parity that lie elsewhere**: two pairs of features and the largest game don't compile (plan §2.2). The repairs that this needs in other projects are in the plan's §9 (L5, L7, L9 and L11). naad's is released (2.3.7); the maintainer decides when the others run.
- **For the maintainer**: what concerns the language and its tools (L4) is collected, and not filed.

### Phase 0.1, 2026-12-29

- **The start gate**: raasta's bridges are out (2.1.0, tagged). tarang isn't ported, and nothing in 1.1.0 calls it. The maintainer said on 2026-12-28 to begin after tawami's 0.1.0.
- **The freeze**: `cyrius port .` moved the crate to `rust-old/`. Its scripts, guides, README, contributing guide, overview and list of dependencies were put there by hand. All 89 files of the tag `1.1.0` are present, and 85 are
  byte for byte the tag's. The other four live on at the top: `.gitignore`, `CHANGELOG.md`, `LICENSE` (its notice was corrected after the tag) and the roadmap.
- **The scaffold**: `cyrius.cyml` on 6.7.24 with hisab 3.6.0, locked; a program that says where the port stands; one suite that holds hisab and ganita to values worked out apart from them.
- **The documents**: ADRs 005 to 008, `CLAUDE.md` and `CONTRIBUTING.md` for Cyrius, this file.
- **CI**: the suite on x86_64, with checked bounds, on aarch64 and on Windows; build, format, line length and comments.
- **Checks**: the suite passes on all four, without a warning. Three planted faults were caught: a wrong sign, an edited file in `lib/`, and an f64 compared with a whole number.

## Toolchain

- **Cyrius pin**: `6.7.24` (in `cyrius.cyml [package].cyrius`)

## Source

- **Rust 1.1.0**: 23,994 lines at `rust-old/`, 8,550 of them library code without tests, comments and blanks. Frozen.
- **Cyrius**: the scaffold only.

## Tests

Two suites with 23 checks: the scaffold's, and how a game hands code to the engine (`callbacks`). Of the 766 Rust tests none is ported yet; the ledger comes in phase 0.6.

## Dependencies

- **hisab** 3.6.0, the whole bundle
- stdlib: see `cyrius.cyml`; for tests, assert and bench

The others join in the phase that first needs them. Their versions on 2026-12-28 are in the plan's §1.3.

## Consumers

salai (Rust, uses the core: `scene`, `world`, `render`) and joshua, both on crates.io's 1.x. Nobody uses the Cyrius port yet.
