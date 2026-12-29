# 007 — Components are found by their type, and every order is written down

**Status**: Accepted. The order is D12. The first half replaces D11, which had a registered number for each type (the maintainer, 2026-12-29: "Yes, by type")
**Date**: 2026-12-29

## Context

In Rust a component is found by its type, and the world keeps one box for each entity and type. The port plan said that Cyrius has no identity of types at run time, and gave each type a number that a game registers and then passes with every call. That was not the whole truth. A generic function can ask a type for something it says about itself, through a trait, and the same text in quotes is the same address everywhere in a program. So a type that says its name is known by it.

And in 1.1.0 several orders came from hash maps: in which order bodies are synchronised with physics, debug shapes are drawn, and columns of archetypes are laid out. Such an order differs from run to run, and with it the last digits of whatever is added up in it.

## Decision

**A type is a component once it says its name**: `impl KiranComponent for Health { fn component_name(self): cstring { return "Health"; } }`. From then on it is its own key: `kiran_set(world, crate, &health, err)`, `kiran_get<Health>(world, crate)`. If its values own something, it also says how that is given back, by `component_drop`.

**A value never moves.** The values of a type lie in blocks of 256 slots, which the entity's index goes into directly, as [ADR 001](001-ecs-vec-arena.md) has it. A block is made when the first of its slots gets a value. Whoever holds the address of a value keeps it until the value is replaced, removed or goes with its entity.

**A query is begun with one type and gets others added to it**, `kiran_query<Health>` and `kiran_query_with<Speed>`, up to eight. The compiler allows two type parameters for a function, so there is no `query3`.

**Every order is the entities' index, or the order of first use.** Nothing goes through a hash map in an order that shows.

- **Systems** (`scheduler.cyr`) run stage by stage, and within a stage in the order in which they were added. Only who asked to run after or before others moves, and no further than it has to: it runs as soon as all that it waits for are done. 1.1.0 put it behind everybody who could run already. Systems that would wait for each other in a circle don't, and all other rules hold (C34).
- **Tables of entities with the same types** (`archetypes.cyr`) are gone through in the order in which they were first needed, row by row. When a row is taken out the last one moves into the gap, as in 1.1.0. This is the one place where values move.

## Consequences

- **Positive** — No number has to be registered, kept or passed, and none can be mixed up. A type that says no name doesn't compile where it is used.
- **Positive** — In Rust the compiler sees to it that nobody holds a reference while the storage grows. Here nothing does, so it must not be able to go wrong.
- **Positive** — The same world gives the same bits, however it was put together.
- **Negative** — Two types that say the same name are told apart only by their size and by what gives them back. If both are equal too, one is taken for the other. The name has to be the type's own, and a program has no two types of one name.
- **Negative** — Each access looks the type up, about 10 ns of the 33 that `kiran_get` takes in all; 1.1.0 takes 35. A query looks its types up once.
- **Neutral** — A type that few entities have still takes whole blocks: 256 values for one.

## Alternatives considered

- **A registered number for each type**, as the plan had it. A wrong number gives another type's bytes without an error.
- **Trait objects** (`dyn`). Each type has a table of its own there, but a generic function can't hold one, so `kiran_get<Health>` could not be written.
- **Names as keys that are passed with every call.** A lookup hashes a string each time, and a misspelt name compiles.
- **One array that grows for each type.** Every growth moves the values, and the addresses that somebody holds point nowhere.
