# 005 — Port to Cyrius as 2.0.0: Rust 1.1.0 says what, accuracy says how much

**Status**: Accepted
**Date**: 2026-12-29 (the maintainer accepted the plan's decisions D1 to D14 on 2026-12-23: "Accept all". The port began on 2026-12-29)

## Context

AGNOS libraries are moving from Rust to Cyrius. kiran 1.1.0, released on 2026-12-23, is its last Rust release. 44 of its 45 dependencies are Cyrius libraries already.

The maintainer's words: "The goal of this library is accuracy. The Rust crate says which features to carry over. Where its results and the accurate ones differ, accuracy wins. Truth comes from exact mathematics and cited sources, never from an implementation's output."

## Decision

kiran 2.0.0 is written in Cyrius. The plan of record is the [port plan](../development/kiran-port-plan.md).

- **Rust 1.1.0 says which features there are.** It lies frozen in `rust-old/` and is read as text: functions, types, defaults, guards, limits, messages, tests. It is never edited. It is run for one purpose only, to print its side of a conflict.
- **Accuracy says what the right values are** ([ADR 006](006-one-error-limit.md)). A golden value is never what Rust printed.
- **Everything ports.** What doesn't has a written reason: `full` and the re-exports of other crates (D6, D7).
- **A change of behaviour is shown to the maintainer** with both values before it is built.
- **Scripts run through kavach's own backend** (D8), which starts the `wasmtime` program in a sandbox. That is Linux only; elsewhere, or without `wasmtime`, scripting returns an error. Memory is limited, output is captured and a script can be given input, none of which 1.1.0 could do. A script's `timeout_ms` stays the budget of steps that it was; the process has a longer limit of its own ([probes](../development/probes.md#p6--scripts)). This takes the place of the sandbox in [ADR 003](003-wasm-scripting-sandbox.md); the rest of that decision stays.
- **Three targets at every milestone, with the same bits**: x86_64 Linux, x86_64 Windows and aarch64 Linux.
- **The port doesn't wait for tarang.** Nothing in 1.1.0 calls it; `media.rs` only passes its names on (D15).

The names are `kiran_*`, `Kiran*`, `KIRAN_*`, and `_kiran_*` for what is private (D10). goonj has six functions `kiran_occlusion_*` already; kiran uses those.

## Consequences

- **Positive** — kiran proves itself with Cyrius, Python and MPFR. No Rust toolchain is pinned.
- **Positive** — The open advisories against wasmtime 42 are gone with the crate that brought it.
- **Negative** — Some results differ from 1.1.0's. A follow camera tuned to it catches up slightly slower. The register, `docs/development/conflicts.md`, and the migration guide list each with both values.
- **Negative** — A program can't have every feature at once: all bundles together are more than one compile takes.
- **Neutral** — Rust users stay on crates.io's 1.x. It gets no new features, and no repairs.

## Alternatives considered

- **Rust's output as the reference.** It would define right as what Rust printed, and 31 conflicts are known already.
- **A series of partial releases** (D9). Users would have to mix two languages for as long as it takes.
- **Waiting for tarang.** It would hold up everything for something nothing calls.
