# 007 — Components have registered ids, and every order is written down

**Status**: Accepted (D11, D12)
**Date**: 2026-12-29

## Context

In Rust a component is found by its type, and the world keeps one box for each entity and type. Cyrius has no identity of types at run time. And in 1.1.0 several orders came from hash maps: in which order bodies are synchronised with physics, debug shapes are drawn, and columns of archetypes are laid out. Such an order differs from run to run, and with it the last digits of whatever is added up in it.

## Decision

**Each component type is registered once.** `kiran_component_register(name, size, drop_fn)` returns its id. A component is a block of that size, in an array that the entity's index goes into directly, as [ADR 001](001-ecs-vec-arena.md) has it. Queries take ids and go through the entities by index.

**Every order is the entities' index, or the order of first registration.** Nothing goes through a hash map in an order that shows.

## Consequences

- **Positive** — The same world gives the same bits, however it was put together. A test builds one in several orders and compares.
- **Positive** — A wrong id is an error with the component's name in it. Rust's `get` returned nothing.
- **Negative** — A program registers its types before it uses them, and keeps the ids.
- **Neutral** — Where 1.1.0's order was left to chance, any order was allowed, so no result that could be relied on changes.

## Alternatives considered

- **Names as keys.** A lookup hashes a string each time, and a misspelt name compiles.
- **The address of a type's destructor as its identity.** Two types without one would be the same.
