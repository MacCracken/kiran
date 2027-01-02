# Getting started with kiran's own code

This is for whoever works on kiran. Whoever makes a game with it begins with [making a game](making-a-game.md), and whoever has one on the Rust crate with [from 1.1.0](from-1.1.0.md).

## Build

```sh
cyrius deps                              # vendors lib/, hisab included
cyrius build src/main.cyr build/kiran
build/kiran check tests/scenes/room.cyml # looks for mistakes in a scene; `show` says who is in it, and `run` plays it
cyrius test                              # tests/*.tcyr
```

## Layout

- `src/` — the library, and `main.cyr`, where the program begins. `[lib]` in `cyrius.cyml` names the core's modules in their order, from the first one on, and `[lib.physics]`, `[lib.physics-3d]`, `[lib.fluids]`, `[lib.fluid-bodies]`, `[lib.navigation]`, `[lib.navigation-bodies]`, `[lib.audio]`, `[lib.audio-files]`, `[lib.audio-made]`, `[lib.acoustics]`, `[lib.voice]`, `[lib.media]`, `[lib.audio-bodies]`, `[lib.models]`, `[lib.images]`, `[lib.rendering]`, `[lib.net]`, `[lib.script]`, `[lib.script-audio]`, `[lib.script-voice]`, `[lib.ai]` and `[lib.ai-voice]` those of the others.
- `dist/` — the bundles, as games list them: `kiran.cyr`, the core, `kiran-physics.cyr` or `kiran-physics-3d.cyr`, `kiran-fluids.cyr`, `kiran-fluid-bodies.cyr` for what floats, `kiran-navigation.cyr`, `kiran-navigation-bodies.cyr` for people who walk as bodies, `kiran-audio.cyr`, and `kiran-loudspeaker.cyr`, `kiran-audio-files.cyr`, `kiran-audio-made.cyr`, `kiran-acoustics.cyr`, `kiran-voice.cyr`, `kiran-media.cyr` and `kiran-audio-bodies.cyr` for sound files, weather and machines, rooms and walls, voices, films, and collisions that are heard, in this order; and `kiran-models.cyr`, `kiran-images.cyr` and `kiran-rendering.cyr` for all that is seen; and `kiran-net.cyr` for several machines; and `kiran-script.cyr` for scripts, with `kiran-script-audio.cyr` and `kiran-script-voice.cyr` for their sounds and speech; and `kiran-ai.cyr` for figures that a language model answers for, with `kiran-ai-voice.cyr` for their voices; and `kiran-dynamics.cyr` with `kiran-heat.cyr`, `kiran-heat-bodies.cyr`, `kiran-wear.cyr` and `kiran-wings.cyr` for what gets hot, breaks and flies; and `kiran-behavior.cyr`, `kiran-creatures.cyr` and `kiran-brain.cyr` for who feels and wants something, with `kiran-ai-behavior.cyr` for moods in questions. `cyrius distlib --all` writes them, and then says that all but the core don't compile: it tries them without what they stand on. The gate `dist` builds a program with all of them.
- `tests/` — the suites (`.tcyr`), benchmarks (`.bcyr`) and fuzzers (`.fcyr`), what the program says (`program.txt`), and the scenes for that. `tests/logging/` is compiled with logging, `tests/physics/` with impetus and the bundle for physics in 2D, `tests/physics_3d/` with those for 3D, `tests/physics_logging/` with physics and logging, `tests/fluids/` with pravash and the bundle for fluids, `tests/fluid_bodies/` and `tests/fluid_bodies_3d/` with that, physics and what floats, `tests/nav/`, `tests/nav_logging/`, `tests/nav_bodies/` and `tests/nav_bodies_3d/` the same for navigation, and `tests/audio/`, `tests/audio_made/`, `tests/audio_bodies/`, `tests/audio_logging/`, `tests/acoustics/`, `tests/voice/`, `tests/voice_logging/`, `tests/media/` and `tests/media_logging/` for sound, and `tests/models/`, `tests/images/`, `tests/rendering/` and `tests/rendering_logging/` for what is seen, `tests/net/` and `tests/net_logging/` for several machines, `tests/scripts/`, `tests/scripts_voice/` and `tests/scripts_logging/` for scripts, and `tests/ai/`, `tests/ai_voice/` and `tests/ai_logging/` for language models, with a small server of their own, and `tests/dynamics/`, `tests/dynamics_logging/`, `tests/heat/`, `tests/heat_bodies/`, `tests/wear/`, `tests/wear_3d/` and `tests/wings/` for heat, blows and wings, and `tests/behavior/`, `tests/creatures/`, `tests/brain/` and `tests/ai_moods/` for feelings and drives; the `test.cyml` in each says so. `tests/graphics/` has programs that draw on a graphics card ([how](graphics.md)).
- `programs/kiran.cyr` — what the program does. It is in no bundle, so no game carries it. `programs/show.cyr` is the viewer, `kiran-show`, and `programs/kiran_play.cyr` plays a level in a window, `kiran-play` ([graphics](graphics.md#play-a-level)).
- `docs/examples/` — nine small programs that print what happens, and a level to look at. `scripts/example.sh physics_demo` builds one as a game of its own would be, in `build/examples/`, and runs it.
- `docs/reference/` — every public call, a page for each bundle, written from the comments in the code by `scripts/reference.py`.
- `rust-old/` — the crate 1.1.0, frozen. It says which features there are. It is not a reference for values: those come from exact mathematics and cited sources ([ADR 006](../adr/006-one-error-limit.md)).
- `lib/` — what `cyrius deps --features physics,physics-3d,fluids,navigation,audio,voice,models,images,rendering,multiplayer,scripting,ai,dynamics,behavior,biology,chemistry,astronomy,world,window,menus` vendors. Never edited. The program itself needs what `cyrius deps --features physics-3d` brings.
- `scripts/port-fit.py` — whether a set of features fits in one program.

## A function, from Rust to Cyrius

1. Read it in `rust-old/`: what it promises, its guards, its limits, its tests.
2. Write down where the right value comes from, and add it to the oracle.
3. If 1.1.0 is off, add the conflict with both values. If behaviour changes, the maintainer sees it first.
4. Write the function, its tests and its benchmark, and run them on three targets.
