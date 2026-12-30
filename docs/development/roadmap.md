# Kiran Roadmap

> **Kiran** (Sanskrit: किरण — ray of light) — AI-native game engine for AGNOS

## Current State

- 47 optional dependencies across 16 feature gates
- Core, integrations, documentation, fuzz targets and supply-chain checks in place
- Hardening pass finished in December 2026

See [CHANGELOG.md](../../CHANGELOG.md) for detailed history and the
[threat model](threat-model.md) for known security gaps.

## Known Limits

Found during the hardening pass. Each needs a design decision or an upstream change.

### Upstream

- [ ] **WASM sandbox** — kavach 1.0.1 is its last Rust release and requires wasmtime
      42, which has open security advisories and gets no more fixes. The `scripting`
      feature needs another backend before it can run untrusted modules.
- [ ] **Script input and output** — a module cannot receive the message or state it
      is run for, nor return a new state. Its memory is not limited.
- [ ] **3D body rotation** — impetus exposes rotation about the z axis only.

### Core

- [ ] **Systems at the same time** — they run one after another. 1.1.0's
      `Scheduler::run_parallel` was reserved and did nothing; the port leaves it out.
- [ ] **`KiranClock`** — no cap on the number of fixed steps after a long frame, as in 1.1.0.
- [ ] **`World`** — a resource can be replaced but not removed.
- [ ] **`EventBus`** — draining consumes events, so only one system can read a type
      of event. Audio triggers and game logic compete for collision events.

### Scenes and physics

- [ ] **Prefab overrides** — an entity can't take a light, tags or a surface of its prefab
      away. Its place, turn and size it can set to anything since the port's phase 4.2.
- [ ] **Position sync** — `PhysicsPosition` is separate from the `KiranTransform`; games copy
      it themselves, also before a scene is saved.
- [ ] **Hot reload** — an entity that the game attached to a replaced one stays, but
      without a parent.

### Multiplayer

- [ ] **Removed entities** — a `StateDelta` cannot say that an entity is gone.
      Needs a change of the wire format.

## After the Cyrius Port

1.1.0 is the last Rust release, so these wait for 2.0.0 (see the
[port plan](kiran-port-plan.md)). The ideas come from a look at
[bloodshot](https://github.com/anomalyco/bloodshot) on 2026-12-27; none of its code is used.

- [ ] **Faster cameras** — a camera's matrix takes 6 µs, as all of it is worked out without
      any error first. f64s with a bound, as for transforms, would do it nearly always.
- [ ] **An animation that loops for days** — its time is an f32 since its beginning, as in 1.1.0. After six
      days that has steps of 0.06 s, and the picture jerks. The exact time is there; with a clip's length
      it could be told within the clip.
- [ ] **Files that are read in the background** — `kiran_loader_poll` reads in the thread that asks, as
      in 1.1.0, so a large file holds up its frame. The job pool could read them meanwhile.
- [ ] **Scene check that runs the scene** — `kiran check` only reads the file. Given a
      number of steps, it could also run physics without graphics and list bodies with
      non-finite positions, sudden jumps, or a fall out of the world. A game's systems
      live in its own code, so this is also needed as a library call that takes a world
      and a scheduler.
- [ ] **Problems as JSON** — `kiran check --json` with entity path, field and message,
      so that salai and coding agents need not parse text.
- [ ] **Recorded runs** — store the poses of every fixed step and read them at any step
      or between two, for replays, debugging and tests. impetus 2.1.0 can already save and
      restore a whole world. Deterministic replay, below, would build on this.
- [ ] **API catalog** — a generated, searchable list of functions with signature,
      description and example, for coding agents that write games.

## Future Features (demand-gated)

These ship only when a consumer (joshua, salai, or community) requests them:

- [ ] VR/XR support
- [ ] Deterministic replay / rollback netcode
- [ ] GPU compute pipeline (particle systems, cloth, hair)
- [ ] Procedural generation framework
- [ ] Editor protocol (for salai)
