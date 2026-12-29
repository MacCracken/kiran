# 003 — WASM via kavach/wasmtime for Scripting Sandbox

## Status: Accepted; the sandbox itself is superseded by [005](005-cyrius-port.md) for 2.0.0

## Context

Game scripting must let gameplay authors write logic without recompiling the
engine, while preventing scripts from corrupting engine state, accessing the
filesystem arbitrarily, or consuming unbounded resources. The engine ships
to end users who may load untrusted mods.

Options considered:

| Approach | Isolation | Portability | Performance |
|----------|-----------|-------------|-------------|
| Lua (rlua/mlua) | Process-level only | Good | Fast startup |
| WASM (wasmtime) | Memory + capability sandbox | Excellent | Near-native after JIT |
| Native .so/.dll | None | Platform-specific | Native |

## Decision

Use **WASM** executed through the AGNOS **kavach** crate (which wraps
wasmtime) with a minimal WASI policy. Communication between the host engine
and guest scripts uses a message-passing protocol (`ScriptMessage`).

Key implementation details (`script.rs`):

- **`ScriptEngine`** holds a `kavach::backend::wasm::WasmBackend` and a
  single-threaded tokio runtime for async kavach calls.
- **`ScriptConfig`** sets the per-script limits: a timeout of 16 ms (one frame
  at 60 fps), applied as a fuel budget, and a 16 MB memory cap, which kavach does
  not enforce.
- **Bounded message buffers**: inbox and outbox are capped at
  `MAX_SCRIPT_MESSAGES` (1024) to prevent runaway scripts from exhausting
  host memory.
- Scripts receive and produce `ScriptMessage` values (JSON payload); they
  never get direct pointers to host memory or ECS storage.

## Consequences

**Positive**

- Memory isolation: a script has no access to host memory, short of a bug in
  wasmtime (see below).
- Capability-based security: WASI policy controls filesystem, network, and
  clock access per-script.
- Language-agnostic: any language that compiles to WASM (Rust, C, AssemblyScript,
  Go) can target the scripting layer.
- Deterministic CPU limit via fuel.

**Negative**

- No direct host API access: scripts cannot call engine functions directly;
  all interaction goes through serialized messages, adding latency.
- Async tokio runtime is required even for synchronous script calls, adding
  a dependency and scheduling complexity.
- kavach has no working memory limit; the 16 MB cap is documented intent.
- kavach 1.0.1 is the last Rust release and requires wasmtime 42, which no longer
  gets security fixes. The sandbox is not safe for untrusted mods until this is
  replaced. See the [threat model](../development/threat-model.md).
- WASM module compilation has a cold-start cost; the first call to a new
  script is slower than subsequent calls.
