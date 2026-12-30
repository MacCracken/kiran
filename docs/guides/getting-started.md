# Getting started with the port

This is for whoever works on kiran 2.0.0. How a game uses 1.1.0 is in [`rust-old/docs/guides/usage.md`](../../rust-old/docs/guides/usage.md); guides for 2.0.0 come with its modules.

## Build

```sh
cyrius deps                              # vendors lib/, hisab included
cyrius build src/main.cyr build/kiran
build/kiran check tests/scenes/room.cyml # looks for mistakes in a scene; `run` puts it into a world
cyrius test                              # tests/*.tcyr
```

## Layout

- `src/` — the library, and `main.cyr`, where the program begins. `[lib]` in `cyrius.cyml` names the modules in their order, from the first one on.
- `tests/` — the suites (`.tcyr`), benchmarks (`.bcyr`) and fuzzers (`.fcyr`), what the program says (`program.txt`), and the scenes for that.
- `programs/kiran.cyr` — what the program does. It is in no bundle, so no game carries it.
- `rust-old/` — the crate 1.1.0, frozen. It says which features there are. It is not a reference for values: those come from exact mathematics and cited sources ([ADR 006](../adr/006-one-error-limit.md)).
- `lib/` — what `cyrius deps` vendors. Never edited.
- `scripts/port-fit.py` — whether a set of features fits in one program.

## A function, from Rust to Cyrius

1. Read it in `rust-old/`: what it promises, its guards, its limits, its tests.
2. Write down where the right value comes from, and add it to the oracle.
3. If 1.1.0 is off, add the conflict with both values. If behaviour changes, the maintainer sees it first.
4. Write the function, its tests and its benchmark, and run them on three targets.
