# 011 — JSON is what the compiler generates

**Status**: Accepted (the maintainer, 2026-12-29: "Yes, JSON")
**Date**: 2026-12-29

## Context

79 types of 1.1.0 become JSON through serde: network messages, components, settings. The port plan had their readers and writers written by hand on bayan. Cyrius 6.7.24 generates both from `#derive(Serialize)`, for structs, enums by name, enums with a payload, lists and arrays.

## Decision

**Network messages and component data are JSON, read and written by what `#derive(Serialize)` generates.** Nothing of it is written by hand where the compiler can do it. A type with floats takes the option `serde_floats`, which writes the fewest digits that read back; an enum takes `names`. Scene files are not JSON ([ADR 010](010-scenes-in-cyml-and-toml.md)).

Library code calls the writer that takes an allocator, `T_to_json_a`: the other one ends the process when there is no memory.

## Consequences

- **Positive** — A field that is added to a type is in its JSON. The same bytes come out on every target.
- **Negative** — **The generated reader is more lenient than serde.** A field that is missing or of another kind reads as 0, where 1.1.0 refused the document. `null` for a float reads as a NaN. What is no JSON, a list of another length than its array, an unknown variant of an enum with payloads and a key that stands twice are refused. For messages from other machines phase 9.1 has a strict reader of its own, and for components one that checks the generated one ([ADR 022](022-several-machines.md)).
- **Negative** — A reader takes its memory from the heap for good, 224 bytes for a small message, unless `alloc_push` leads it into an arena, and that is not possible while threads are running.
- **Negative** — Some of the 79 types have fields that the compiler has no JSON for: lists of texts or of pairs, maps, and numbers that may be absent; and fields that 1.1.0 left out on purpose. Each is settled in the phase that ports the type.
- **Neutral** — `tests/json.tcyr` holds the compiler to all of this.

## Alternatives considered

- **By hand on bayan**, as the plan had it: 79 readers and writers that the compiler can generate.
- **CYML for messages.** The compiler generates none, so each type would have to be written by hand.
