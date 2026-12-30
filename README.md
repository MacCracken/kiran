# Kiran

[![Crates.io](https://img.shields.io/crates/v/kiran.svg)](https://crates.io/crates/kiran)
[![CI](https://github.com/MacCracken/kiran/actions/workflows/ci.yml/badge.svg)](https://github.com/MacCracken/kiran/actions/workflows/ci.yml)
[![License: GPL-3.0-only](https://img.shields.io/badge/License-GPL--3.0--only-blue.svg)](LICENSE)

> **Kiran** (Sanskrit: किरण — ray of light) — AI-native game engine for AGNOS

> **Status: being ported from Rust to Cyrius, as 2.0.0.** The core is there: entities, scenes, input, cameras, animation, a game's files, and the program `kiran`. Where it stands is in [`state.md`](docs/development/state.md), and what comes when in the
> [port plan](docs/development/kiran-port-plan.md).

Until 2.0.0, use the Rust crate: `kiran = "1"`. 1.1.0 is its last release. It stays on crates.io, and its examples and guides are in [`rust-old/`](rust-old/README.md).

What 2.0.0 is for is accuracy. The Rust crate says which features there are; where its results and the exact ones differ, the exact ones win, within one limit for every function
([ADR 006](docs/adr/006-one-error-limit.md)). The architecture and the features below are 1.1.0's, and all of them are ported; in 2.0.0 each feature is a bundle of its own.

For AI NPCs and headless simulation, see [joshua](https://github.com/MacCracken/joshua).
For the visual editor, see [salai](https://github.com/MacCracken/salai).

## Architecture

```
kiran (engine orchestration)
  ├── hisab        — math (vectors, matrices, geometry, transforms)
  │
  ├── rendering:   soorat (GPU/wgpu), prakash (PBR/optics), ranga (image processing)
  ├── audio:       dhvani (engine), naad (synthesis), shravan (codecs),
  │                goonj (acoustics), garjan (environmental), ghurni (mechanical)
  ├── voice:       svara (formant), shabda (G2P), prani (creature vocals)
  ├── physics:     impetus (rigid body, collision, raycasting)
  ├── fluids:      pravash (SPH, shallow water)
  ├── dynamics:    bijli (EM), dravya (materials), ushma (thermo), pavan (aero)
  │
  ├── ai:          hoosh (LLM inference)
  ├── behavior:    bhava (personality), bodh (psychology), mastishk (neuro), jantu (ethology)
  ├── scripting:   kavach (WASM sandbox)
  ├── multiplayer: majra (pub/sub relay)
  ├── navigation:  raasta (pathfinding, navmesh)
  │
  ├── biology:     sharira (physiology), jivanu (micro), rasayan (biochem), vanaspati (botany)
  ├── chemistry:   kimiya (reactions), khanij (geology), tanmatra (atomic), kana (quantum)
  ├── astronomy:   falak (orbits), jyotish (planetary), tara (stellar), brahmanda (cosmo), badal (weather)
  └── world:       itihas (history), sankhya (calendars), varna (language), pramana (statistics)
```

## Consumers

| Crate | Role |
|-------|------|
| [joshua](https://github.com/MacCracken/joshua) | Simulation layer — headless AI-driven game worlds |
| [salai](https://github.com/MacCracken/salai) | Visual editor — scene editing, asset preview |

## Feature Flags

### Engine Core

| Feature | Dependencies | Description |
|---------|-------------|-------------|
| `rendering` | soorat, prakash, ranga | GPU rendering, PBR optics, image processing |
| `audio` | dhvani, naad, shravan, goonj, garjan, ghurni | Audio engine, synthesis, codecs, acoustics, environmental/mechanical sounds |
| `voice` | svara, shabda, prani | Formant synthesis, grapheme-to-phoneme, creature vocals |
| `physics` | impetus | Rigid bodies, collision detection, raycasting |
| `physics-3d` | impetus (3D) | 3D physics backend |
| `fluids` | pravash | SPH and shallow water simulation |
| `dynamics` | bijli, dravya, ushma, pavan | Electromagnetism, materials, thermodynamics, aerodynamics |
| `ai` | hoosh, reqwest, tokio | LLM inference integration |
| `behavior` | bhava, bodh, mastishk, jantu | Personality, psychology, neuroscience, ethology |
| `scripting` | kavach, tokio | WASM script sandbox via wasmtime |
| `multiplayer` | majra | Networked state sync, relay messaging |
| `navigation` | raasta | Pathfinding, navmesh, steering |

### Science

| Feature | Dependencies | Description |
|---------|-------------|-------------|
| `biology` | sharira, jivanu, rasayan, vanaspati | Physiology, microbiology, biochemistry, botany |
| `chemistry` | kimiya, khanij, tanmatra, kana | Chemistry, geology, atomic physics, quantum mechanics |
| `astronomy` | falak, jyotish, tara, brahmanda, badal | Orbital mechanics, planetary positions, stellar physics, cosmology, weather |
| `world` | itihas, sankhya, varna, pramana | History, calendars, languages, statistics |

## Build

```sh
cyrius deps                                # vendors lib/, hisab included
cyrius build src/main.cyr build/kiran
cyrius test
build/kiran check tests/scenes/room.cyml   # looks for mistakes in a scene
build/kiran run tests/scenes/room.cyml     # puts it into a world, and says what is there
```

[CONTRIBUTING.md](CONTRIBUTING.md) has the checks for all three targets.

## License

GPL-3.0-only — see [LICENSE](LICENSE).
