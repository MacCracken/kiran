# Kiran — Claude Code Instructions

> **Core rule**: this file is **preferences, process, and procedures**, durable rules that change rarely. Volatile state (current version, port progress, test
> counts, consumers) lives in [`docs/development/state.md`](docs/development/state.md). Do not inline state here.

## Project Identity

**Kiran** (Sanskrit: ray of light) — AI-native game engine: ECS, game loop, scene, audio, physics, rendering, scripting, multiplayer, profiling, asset pipeline

- **Type**: Flat library (Cyrius) with a program (`kiran run`, `kiran check`), being ported from the Rust crate 1.1.0 as 2.0.0
- **License**: GPL-3.0-only
- **Language**: Cyrius. The toolchain is pinned in `cyrius.cyml` `[package].cyrius`
- **Version**: `VERSION` at the project root is the source of truth. Don't inline the number here
- **What is ported**: kiran 1.1.0 (tag `1.1.0`), frozen in `rust-old/`. It says *which* features there are, and is run for one purpose only: to print its side of a conflict
- **What is right**: exact mathematics and cited sources, within one limit for every function ([ADR 006](docs/adr/006-one-error-limit.md))
- **Plan of record**: [`docs/development/kiran-port-plan.md`](docs/development/kiran-port-plan.md), with the ADRs in [`docs/adr/`](docs/adr/)

## Consumers

joshua (simulation layer), salai (editor). Both use the Rust crate 1.x.

**Composes**: hisab (math), impetus (physics), soorat (rendering), dhvani (audio), prakash (optics), majra (multiplayer), kavach (scripting), and the others in the plan's §1.3

## Quick Start

```sh
cyrius deps                                # vendors lib/, hisab included
cyrius build src/main.cyr build/kiran
cyrius test                                # tests/*.tcyr; also with --bounds, --aarch64 (qemu) and --win (wine)
bash scripts/gates.sh                      # every check there is, in about a minute; CI runs the same
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the development process and the cleanliness check.

## Porting rules

- **Accuracy wins a conflict.** Each one is a row with both values. One that changes behaviour, and not only digits, goes to the maintainer before it is built
- **One error limit, 1 ulp of the exact result in the stored format, never raised.** A function that misses it is not shipped
- **The oracle comes first**, and shares no code with the port: MPFR in C++ for functions, exact fractions in Python for state and decisions
- **A golden value is never what Rust printed**, and no Rust goes into the tooling
- **Running sums are exact** ([ADR 008](docs/adr/008-exact-running-sums.md)); **every order is the entities' index or that of first registration** ([ADR 007](docs/adr/007-component-ids-and-order.md))
- **Everything ports**, by the [ledger](docs/development/ledger.md): a comment `# rust <file>: <name>` says what a function or test ports, and `scripts/ledger.py --open <phase>` what is missing. What doesn't port has a written reason. Models documented as simplified are ported as they are; better ones go on the list for later (plan §3.5)
- **Three targets at every milestone, with the same bits**: x86_64 ELF, x86_64 PE (wine) and aarch64 (qemu)
- **One phase at a time**, in the plan's order (§6). Each ends with its tests, documents and a CHANGELOG entry, and with a commit named after it (`phase 4.3`), which the user pushes before the next one starts
- An upstream gap gets a local stand-in marked `UPSTREAM(Ln)` and a row in the plan's §9. What a dependency has to repair is filed in its repository as well (`docs/development/issues/`); what concerns the stdlib or the language is only noted, until the pin of cyrius moves (the user, 2026-12-30)

## Cyrius rules

- **Enums are append-only** `KIRAN_*` integers, never renumbered
- **`#must_use`** on all pure functions, and on whatever returns an error code
- **No abort path in library code**: no `panic`, `unwrap` or `assert_fatal` in `src/`. Whatever allocates can fail, and says so
- **Names**: `kiran_*` functions, `Kiran*` structs, `_kiran_*` for what is private, `KIRAN_*` constants
- No `src/` file includes another; the order is `[lib] modules` in `cyrius.cyml`
- A stdlib module joins the manifest with its first caller, a dependency in the phase that first needs it, optional and behind its feature
- **Round once**: a value becomes f32 where it is stored or returned, and nowhere before
- **`cyrius test` must be warning-free**, not just passing. Every float type diagnostic is a bug
- Test suites are named by topic, never by sequence. A test that ports Rust tests names them in its comment

## Key Principles

- **Never skip benchmarks.** Numbers don't lie. A claim of a speedup carries its numbers
- **Tests + benchmarks are the way.** Minimum 80%+ coverage
- **Own the stack.** Vectors are hisab's, rigid bodies impetus's, and so on
- **No magic.** Every operation is measurable, auditable, traceable
- **Refactor when the code tells you to**, never speculatively. Wait for the third instance before extracting an abstraction
- **Large effort in small bites.** Break it into parts and verify each before the next. If unsure, treat it as large

## DO NOT

- **Do not push or tag** — the user does that, after each phase. Commit a finished phase on `main` once every gate passes (the user, 2026-12-29), and nothing in between
- **NEVER use `gh` CLI** — use `curl` to GitHub API only
- **Do not move the pin of cyrius**, or a module of its stdlib, or propose to: the user does that, for all projects together. kiran's **dependencies may be updated** (the user, 2026-12-30), to releases that stand on the same cyrius, as a change of its own with every gate run, and never in the middle of a phase
- **Do not edit `rust-old/`** — it is the frozen specification
- Do not modify `lib/` (vendored by `cyrius deps`)
- Do not add unnecessary dependencies — keep it lean
- Do not skip benchmarks before claiming performance improvements
- **Do not update VERSION without explicit user permission**

## Documentation Structure

```
README.md, CHANGELOG.md, CLAUDE.md, CONTRIBUTING.md, SECURITY.md, CODE_OF_CONDUCT.md, LICENSE

docs/
  adr/NNN-title.md                   — why something was decided (from template.md)
  architecture/overview.md           — module map, data flow, consumers
  architecture/NNN-title.md          — what is non-obvious about the code
  development/kiran-port-plan.md     — the plan of record
  development/state.md               — live state: each phase's status and checks
  development/roadmap.md             — open work
  development/conflicts.md           — every conflict with 1.1.0, with both values
  development/ledger.md              — every test and public item of 1.1.0, and where it is ported; written by scripts/ledger.py
  development/repairs.md             — what is to be repaired in other libraries, by repository
  development/threat-model.md        — attack surface and mitigations
  guides/                            — how to do something
  examples/                          — programs that run
```

## CHANGELOG Format

Follow [Keep a Changelog](https://keepachangelog.com/): `Added`, `Changed`, `Fixed`, `Removed`, `Security`, `Performance`.

- Every PR/commit that changes behavior gets a CHANGELOG entry
- Performance claims MUST include benchmark numbers
- Breaking changes get a **Breaking** section with migration guide
- Group by module when multiple changes in one release
- Link to ADR if a change was driven by an architectural decision
