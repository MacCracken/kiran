# Kiran

[![CI](https://github.com/MacCracken/kiran/actions/workflows/ci.yml/badge.svg)](https://github.com/MacCracken/kiran/actions/workflows/ci.yml)
[![License: GPL-3.0-only](https://img.shields.io/badge/License-GPL--3.0--only-blue.svg)](LICENSE)

**Kiran** (Sanskrit: किरण, ray of light) is a game engine for AGNOS in [Cyrius](https://github.com/MacCracken/cyrius). It runs on Linux, on x86_64 and ARM, and on Windows. A level is a text file, and much of what a game would otherwise have to write happens by itself: figures speak, ice melts, deer fear the wolf, plants grow, and thunder comes after its lightning.

> **Status: 2.0.0 is being finished.** All of the Rust crate 1.1.0 is ported ([state](docs/development/state.md), [plan](docs/development/kiran-port-plan.md)); the hardening pass and the release are left. Until then `kiran = "1"` on crates.io is the released version, and gets no more changes.

The same game gives the same numbers, to the last bit, on x86_64, ARM and Windows, and every function is within one unit in the last place of the exact result ([ADR 006](docs/adr/006-one-error-limit.md)).

## A level

```toml
name = "Yard"

[[entities]]
name = "Hall"
position = [0, 3, 0]
room = { size = [20, 6, 12], of = "wood" }                 # it echoes

[[entities]]
name = "Guard"
position = [4, 0, 0]
voice = { of = "female" }
model = { source = "models/guard.glb" }

[[entities]]
name = "Deer"
position = [40, 0, 5]
creature = { hunger = 0.4, afraid_of = "wolf" }

[[entities]]
name = "Valley"
climate = { condition = "rain", temperature = 8, wind = [4, 0, 1] }
```

`kiran check levels/yard.toml` finds the mistakes in it. [All words](docs/guides/levels.md)

## A game

```cyrius
kiran_physics_start(world, 0, &err)?;
var level = kiran_scene_load_file("levels/yard.toml", &err)?;
kiran_scene_spawn(world, level, KIRAN_ENTITY_NONE, default_alloc(), &err)?;
...
kiran_clock_tick(kiran_resource_mut<KiranClock>(world), dt);
kiran_scheduler_run(&systems, world, &err)?;
```

[Making a game](docs/guides/making-a-game.md) goes through a whole small one, with its `cyrius.cyml`. There are [nine examples](docs/examples/) to run, and a [reference](docs/reference/README.md) of all calls.

## What there is

The core needs [hisab](https://github.com/MacCracken/hisab) and the stdlib. Everything else is a bundle of its own in `dist/`, and a game lists those that it wants, each with the library behind it.

| | Bundles | Stands on |
|---|---|---|
| Entities, levels, input, cameras, animation, jobs, assets, saving | `kiran` | hisab |
| Bodies in 2D or 3D, and what floats | `kiran-physics`, `-physics-3d`, `-fluids`, `-fluid-bodies` | impetus, pravash |
| People who find their way and walk it | `kiran-navigation`, `-navigation-bodies` | raasta |
| Sound: files, weather and machines, rooms and walls, blows, films | `kiran-audio`, `-audio-files`, `-audio-made`, `-acoustics`, `-audio-bodies`, `-media` | dhvani, shravan, goonj, naad, garjan, ghurni |
| Figures that speak and animals that call | `kiran-voice` | svara, shabda, prani |
| Models, light and shadow, filters, colour grading | `kiran-models`, `-images`, `-rendering` | soorat, ranga, chitra |
| Several machines, scripts, figures that a language model speaks for | `kiran-net`, `-script`, `-ai` | majra, kavach, hoosh |
| Heat, blows that break, wings | `kiran-dynamics`, `-heat`, `-heat-bodies`, `-wear`, `-wings` | ushma, dravya, pavan |
| Moods, drives, brains | `kiran-behavior`, `-creatures`, `-brain`, `-ai-behavior` | bhava, jantu, mastishk |
| Plants, germs, what is radioactive | `kiran-biology`, `-plants`, `-chemistry`, `-decays` | vanaspati, tanmatra |
| Planets, the sun, weather, chance | `kiran-astronomy`, `-orbits`, `-weather` and what it does, `-lore`, `-chance` | falak, badal, pramana |

**What it doesn't have yet**: a loop and a window of its own, menus, pictures of films, and sight of rain and lightning. When each comes is on the [roadmap](docs/development/roadmap.md). The renderer runs on Linux only, and [not every combination](docs/guides/making-a-game.md#how-large-a-game-can-be) fits into one program.

## From 1.1.0

[The guide](docs/guides/from-1.1.0.md) says how a call looks now, what happens by itself, and which numbers are different. TOML levels load as they are, but for a few things that it names. The Rust crate lies frozen in [`rust-old/`](rust-old/README.md).

## Working on kiran

```sh
cyrius deps                                # vendors lib/, hisab included
cyrius build src/main.cyr build/kiran
cyrius test
```

[CONTRIBUTING.md](CONTRIBUTING.md) has the checks, [getting started](docs/guides/getting-started.md) the layout, and the [overview](docs/architecture/overview.md) how it is built.

## Who uses it

[joshua](https://github.com/MacCracken/joshua), the simulation layer, and [salai](https://github.com/MacCracken/salai), the editor. Both use 1.x until they are ported.

## License

GPL-3.0-only, see [LICENSE](LICENSE).
