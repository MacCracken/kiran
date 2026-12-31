# Kiran Architecture

> This describes the Rust crate 1.1.0, which is being ported ([port plan](../development/kiran-port-plan.md)). What changes in 2.0.0: components are found by their type
> ([ADR 007](../adr/007-component-ids-and-order.md)), scenes are CYML or TOML, read by bayan ([ADR 010](../adr/010-scenes-in-cyml-and-toml.md)), each feature is a bundle of its own (plan §4.1), and there is no `full`. Memory for one frame is the stdlib's `arena_new`, `arena_alloc` and `arena_reset`; 1.1.0 had a `FrameArena` of its own. The page is rewritten as the modules arrive.
>
> There so far, in the order in which `cyrius.cyml` lists them, each using only those before it: `text.cyr` (texts of a limited length), `error.cyr` (codes, texts and the `Err` that every module returns), `sum.cyr` (sums without any error, for all that adds up from frame to frame), `wide.cyr` (triple-doubles, for what is rounded once at the end), `exact.cyr` (products and sums of f32s without any error, for directions and the sides of planes), `files.cyr` (whole files up to a size, and whether a path stays in the working directory), `table.cyr` (values out of a CYML or TOML file, with the line of a mistake, and back), `scene.cyr` (a scene file as records, loaded and written in both formats), `store.cyr` (values of one type for each entity), `world.cyr` (the world: entities, components, resources, queries), `clock.cyr` (how long a game has been running, and how many steps are due), `changes.cyr` (what was marked as changed), `events.cyr` (what was published), `commands.cyr` (bundles, and changes that wait), `scheduler.cyr` (what runs in each step, and in which order), `states.cyr` (what the game is at: a menu, playing), `archetypes.cyr` (components in tables by the types that an entity has, beside the world), `floats.cyr` (lists of f32s, and points by their axes), `pool.cyr` (objects that are used again), `jobs.cyr` (work that is spread over the processor's cores), `hierarchy.cyr` (entities that hang on others), `turn.cyr` (an axis and degrees, and the quaternion of that), `transform.cyr` (where that puts them), `parts.cyr` (what an entity can have besides: name, tags, light, note, surface), `scene_check.cyr` (the mistakes in a scene), `origin.cyr` (what an entity remembers of its scene), `spawn.cyr` (a scene into a world, with handlers for sounds and bodies), `scene_update.cyr` (a changed scene into a world that has an earlier one), `scene_save.cyr` (a world as a scene), `watch.cyr` (files that change), `reload.cyr` (scenes and shaders while the game runs), `input.cyr` (keys, the mouse, a gamepad, touches and text), `actions.cyr` (what the player wants to do, and the keys for it), `camera.cyr` (a camera and its matrices), `frustum.cyr` (boxes, and which of them a camera sees), `controllers.cyr` (what moves a camera), `render.cyr` (what is to be drawn, what a renderer is, and one that only remembers), `animation.cyr` (which animation somebody plays, and how one goes over into the next), `gizmos.cyr` (shapes that show what a game knows), `profiler.cyr` (how long frames take, and the systems in them), `assets.cyr` (a game's files: their numbers, kinds and sizes, and which have changed), `loader.cyr` (reads them, a few in each frame), `preprocess.cyr` (the steps that prepare them before a game runs) and `log.cyr` (events, under `-D KIRAN_LOGGING`). What the command `kiran` does is in `programs/kiran.cyr`, and in no bundle.
>
> A game that has bodies lists one of impetus's two bundles behind the core, and then `dist/kiran-physics.cyr` for two dimensions or `dist/kiran-physics-3d.cyr` for three. The calls are the same but for what a turn is: an angle, or a quaternion. Both have `bodies.cyr` (what an entity says of its body), `physics.cyr` (impetus's world, who has which body in it, and a step), `physics_shapes.cyr` (outlines for an editor) and `physics_scene.cyr` (bodies from a scene, and back into one); and each has its own of `motion_2d.cyr` or `motion_3d.cyr` (where a body is and how fast, and how that goes to impetus and back) and `body_spot_2d.cyr` or `body_spot_3d.cyr` (how a body from a scene is turned). The core knows nothing of them: `kiran_physics_start` puts a `KiranPhysics` into the world and asks the core to be called when a scene has a body (`kiran_scene_handle`) and when one is saved (`kiran_scene_handle_saving`).
>
> A game that has water lists pravash's bundle and `dist/kiran-fluids.cyr`: `fluids.cyr` (what an entity says of a tap or of a thing in the water, the drops, and a step of them) and `taps.cyr` (a flow: taps pour and the water goes on, for as long as it is told). `dist/kiran-fluid-bodies.cyr`, behind that and physics, is `fluid_bodies.cyr`: `kiran_fluid_carry` puts three functions into the `KiranFluid`, which a flow calls when it begins, after each step and when it ends. So neither bundle knows of the other ([ADR 014](../adr/014-taps-and-things-that-float.md)).
>
> A game with people who go somewhere lists raasta's bundle and `dist/kiran-navigation.cyr`: `nav.cyr` (who goes where, and how fast from here) and `walk.cyr` (sends somebody over a grid or a mesh, and lets everybody walk and step aside). `dist/kiran-navigation-bodies.cyr`, behind that and physics, is `walk_bodies.cyr`: `kiran_nav_carry` puts two functions into the `KiranNav`, one that finds somebody's body and one that pushes it ([ADR 015](../adr/015-people-who-walk.md)).
>
> A game that is heard lists abaco's bundle, dhvani-core.cyr and `dist/kiran-audio.cyr`: `sounds.cyr` (what makes a sound, and what sets it off) and `mix.cyr` (`kiran_audio_render`, which makes blocks of left and right of all that is heard). Three more go behind it. `kiran-audio-files.cyr` is `sound_files.cyr`: it gives the `KiranAudio` a function that reads a file by shravan. `kiran-audio-made.cyr` is `sound_made.cyr`: one that adds weather and machines to a block. `kiran-audio-bodies.cyr` is `sound_bodies.cyr`: one that says which collisions there were. So none of them knows another ([ADR 016](../adr/016-sound-that-is-finished.md)).
>
> `dist/kiran-acoustics.cyr` goes behind goonj's bundle and `kiran-audio.cyr`: `acoustics.cyr` (rooms, walls, doors, sources and echoes as numbers) and `rooms.cyr`, which gives the mixer a `KiranHall`: functions that say before each block who is in which room, how each voice is heard from there, and what echoes ([ADR 017](../adr/017-rooms-that-are-heard.md)). In the core, `words.cyr` describes in one line each what a level can say of a room, a wall, a door, weather, a machine and a voice; by that all of them are read, written, checked, copied and compared.
>
> `dist/kiran-voice.cyr` goes behind the bundles of goonj, naad, svara, varna, shabdakosh, shabda and prani, and `kiran-audio.cyr`: `voices.cyr` (who has a voice, and what they are given to say), `speech.cyr` (a text as sounds, one after the other), `calls.cyr` (an animal's call, 5 ms at a time) and `talk.cyr`, which adds them to a block. A voice of the mixer's that is made while it is heard has a `feed`: a function that sees to it before each block that the next samples are there. They are in a ring, of which `mask` says how large it is ([ADR 018](../adr/018-figures-that-speak.md)).
>
> `dist/kiran-media.cyr` goes behind `kiran-audio-files.cyr`: `media.cyr` (which film an entity shows, and how far it is), `film_sound.cyr` (opens a film and decodes its sound, packet by packet) and `films.cyr`, which adds films to a block and lets their time go on by it ([ADR 019](../adr/019-films-without-pictures.md)). The three bundles that add something to a block besides files each have a place among the mixer's `makers`, in a fixed order.
>
> A game that is seen lists soorat-gltf.cyr, sankoch-zlib.cyr, chitra.cyr and `dist/kiran-models.cyr`: `looks.cyr` (what is seen of an entity, and how a level says it), `models.cyr` (reads a model from its file: pieces, surfaces, bones, movements), `figures.cyr` (where the bones of a figure are, as an animation says; the card bends it by them), `shelf.cyr` (each shape, picture and surface once, with a number) and `stage.cyr` (tells a `KiranRenderer` in each frame what there is to see). None of it needs a graphics card. `dist/kiran-images.cyr` goes behind it and ranga.cyr: `filters.cyr` (lists of filters; `kiran_images_start` puts a function into the shelf that says which picture an entity with filters shows) and `tones.cyr` (colour grading of a picture in memory, and how bright one is); the settings of a grading are the core's `grading.cyr`, since the renderer is told of them ([ADR 021](../adr/021-how-a-picture-looks.md)). `dist/kiran-rendering.cyr` goes behind it, with soorat-gpu-gltf.cyr in the place of soorat-gltf.cyr: `reflections.cyr` (a table for light from all sides), `soorat.cyr` (the renderer: what it is told, as in 1.1.0) and `card.cyr` (what it has on the graphics card, and a frame). A program that draws has mabda's starter for its beginning ([ADR 020](../adr/020-levels-that-are-seen.md), [guide](../guides/graphics.md)).
>
> A game for several machines lists majra-relay.cyr and `dist/kiran-net.cyr`: `net.cyr` (who this machine is, messages, and the lists in which they wait), `net_text.cyr` (messages as JSON, read strictly), `net_sync.cyr` (snapshots, what has changed, smoothing, prediction, clocks), `net_channel.cyr` (messages that arrive in their order, for a game with a connection of its own), `net_wire.cyr` (what packets go through: UDP, or a `KiranWire`), `net_line.cyr` (the connection: who joins, pieces, what is sent again) and `net_share.cyr` (what is the same everywhere: who is shared, who that is on each machine, and whom a player steers). In a step the server first says what is new, then what the game says, then who is gone, and takes what has come last; so a game that reads its messages between two steps has acted on them before the next one tells of it ([ADR 022](../adr/022-several-machines.md), [guide](../guides/multiplayer.md)).
>
> A game with scripts lists kavach-wasm.cyr and `dist/kiran-script.cyr`: `script.cyr` (who has a script, messages, the lists in which they wait, and the limits), `script_answer.cyr` (what a script is told, how its answer is read, and what each command does) and `script_run.cyr` (modules in kavach's sandbox, the threads that wait for them, a frame of all scripts, and `script` in levels). `kiran-script-audio.cyr` and `kiran-script-voice.cyr` join it with sounds and voices. In a frame the answers that are there have their effect, from the first question on up to one that isn't answered yet, then the next questions are asked; what scripts tell each other is for the frame after that ([ADR 023](../adr/023-scripts-that-answer.md), [guide](../guides/scripts.md)).
>
> A game with figures that are asked lists hoosh-client.cyr and `dist/kiran-ai.cyr`: `daimon.cyr` (the addresses, a client that waits for its answers, registering with daimon, and what goes wrong) and `ask.cyr` (who a figure is, questions with a thread each, and answers as events). `kiran-ai-voice.cyr` lets figures say their answers. A question belongs to its thread until it is over, and then to the game; when the game goes first, the thread gives it back ([ADR 024](../adr/024-figures-that-are-asked.md), [guide](../guides/language-models.md)).
>
> A game in which things get hot, break or fly lists `dist/kiran-dynamics.cyr`: `dynamics.cyr` (what things are made of, how hot they are, what heat does to them, and the numbers of a wing). On that go ushma.cyr and `kiran-heat.cyr`: `heat.cyr` (heat between two and to the air, exact in time); `kiran-heat-bodies.cyr`: `heat_bodies.cyr` (bodies that touch warm each other); dravya.cyr and `kiran-wear.cyr`: `wear.cyr` (blows, and what they leave); and pavan.cyr and `kiran-wings.cyr`: `wings.cyr` (the force on each wing, and one set of equations for all of a body). The last three go along with each step of physics by `kiran_physics_along` ([ADR 025](../adr/025-heat-blows-and-wings.md), [guide](../guides/dynamics.md)).
>
> A game with people and animals that feel something lists bhava-f64.cyr and `dist/kiran-behavior.cyr`: `behavior.cyr` (who somebody is, how they feel, and both in words) and `cognition.cyr` (how they think, and three laws for how long that takes); jantu.cyr and `kiran-creatures.cyr`: `creatures.cyr` (needs that grow, fear of who comes near, and which drive is the strongest); and mastishk.cyr and `kiran-brain.cyr`: `brain.cyr`, a brain for whoever has one. `kiran-ai-behavior.cyr` joins the first with questions to a language model: `ask_moods.cyr` gives the asker a function that says how a figure is and feels. Needs go by the time of the world, which `world_time.cyr` has in the core ([ADR 026](../adr/026-feelings-and-drives.md), [guide](../guides/behavior.md)).
>
> A game with living things or chemistry lists `dist/kiran-biology.cyr`, which needs no library: `biology.cyr` (plants, germs, legs and cells, as numbers), `germs.cyr` (germs that multiply until there is no more room) and `runners.cyr` (who gets tired, by how far kiran sees them go and climb); vanaspati.cyr and `kiran-plants.cyr` behind it: `plants.cyr` (plants that grow by the light of each day of the year, their entities with them); and `kiran-chemistry.cyr`: `chemistry.cyr` (solutions, rocks and what is radioactive, as numbers), with tanmatra.cyr and `kiran-decays.cyr` behind it: `decays.cyr` (half-lives). Plants, germs and stones ask `world_time.cyr` how much of the world's time has gone by, and which day of the year it is ([ADR 027](../adr/027-what-lives-and-what-decays.md)).
>
> A game with a sky lists `dist/kiran-astronomy.cyr`, which needs no library: `astronomy.cyr` (what goes round, and the weather of a place, as numbers); falak.cyr and `kiran-orbits.cyr` behind it: `orbits.cyr` (Kepler's equation, falak's answer brought to every digit); and badal.cyr and `kiran-weather.cyr`: `sky.cyr` (the sun by date, hour and latitude, how bright it is, and how warm the hour and the season are) and `weather.cyr` (climates that go over into each other and fade at their edges, what is felt at a place, and lightning). A run of the weather makes a list of all climates, the widest first, and whoever asks goes through that from the widest to the innermost. What weather does is in bundles of one module each, `weather_heat.cyr`, `weather_wings.cyr`, `weather_bodies.cyr`, `weather_plants.cyr` and `weather_sound.cyr`: each gives a function to the other side that asks for the air at a place. The renderer knows nothing of weather: it asks the core's `KiranSky` for the place of its camera. `kiran-lore.cyr`: `lore.cyr` (cultures and sources of chance, as numbers and texts), with pramana.cyr and `kiran-chance.cyr` behind it: `chance.cyr` (a row of random numbers for each source) ([ADR 028](../adr/028-planets-weather-and-chance.md), [guide](../guides/sky-and-weather.md)).

## Overview

Kiran is an AI-native game engine that orchestrates AGNOS shared crates into a unified development framework. It owns the ECS, game loop, scene management, and integration layer — delegating physics, rendering, audio, networking, and scripting to specialized crates.

## Module Structure

```
src/
├── Core (always available)
│   ├── world.rs       — ECS world, Entity, EntityAllocator, GameClock, EventBus, Scheduler
│   ├── scene.rs       — scene format, hierarchy, prefabs, materials, spawning
│   ├── input.rs       — KeyCode, MouseButton, InputState, edge-triggered queries
│   ├── render.rs      — Renderer trait, Camera, controllers (Orbit/Fly/Follow), NullRenderer
│   ├── reload.rs      — FileWatcher, SceneReloader, ShaderReloader, apply_scene_diff
│   ├── profiler.rs    — FrameProfiler (per-system timing, EMA, slow frame detection)
│   ├── asset.rs       — AssetRegistry, AssetHandle, AssetType, hot reload
│   ├── animation.rs   — Animation system
│   ├── archetype.rs   — Archetype storage, separate from World
│   ├── gizmos.rs      — Debug visualization
│   ├── job.rs         — Thread pool to use inside systems
│   ├── pool.rs        — Object pooling
│   ├── state.rs       — State management
│   ├── script.rs      — Core scripting types
│   ├── lib.rs         — crate root, feature-gated module declarations, re-exports
│   └── main.rs        — CLI binary (kiran run/check)
│
├── Feature-gated modules
│   ├── gpu.rs         — soorat rendering bridge (feature: rendering)
│   ├── audio.rs       — dhvani audio integration (feature: audio)
│   ├── acoustics.rs   — spatial audio pipeline (feature: audio)
│   ├── voice.rs       — speech and creature voice synthesis (feature: voice)
│   ├── physics.rs     — impetus physics bridge (feature: physics)
│   ├── fluids.rs      — fluid simulation (feature: fluids)
│   ├── dynamics.rs    — electromagnetic/thermal/material dynamics (feature: dynamics)
│   ├── net.rs         — majra multiplayer (feature: multiplayer)
│   ├── personality.rs — behavior trees, emotion, neural (feature: behavior)
│   ├── ai.rs          — hoosh AI client (feature: ai)
│   ├── nav.rs         — pathfinding/navigation (feature: navigation)
│   ├── biology.rs     — biological simulation (feature: biology)
│   ├── chemistry.rs   — chemical simulation (feature: chemistry)
│   ├── astronomy.rs   — celestial mechanics (feature: astronomy)
│   └── lore.rs        — world history/culture (feature: world)
│
├── examples/          — scene_loader, game_loop and one demo each for physics, audio,
│                        scripting, multiplayer, behavior and dynamics
│
├── tests/
│   ├── integration.rs
│   └── cli.rs
│
└── benches/
    ├── engine.rs      (requires rendering)
    ├── personality.rs (requires behavior)
    ├── dynamics.rs    (requires dynamics)
    ├── biology.rs     (requires biology)
    ├── science.rs     (requires chemistry, astronomy, world)
    └── voice_bench.rs (requires voice)
```

## Data Flow

```
Scene file → load_scene() → spawn_scene() → World (entities + components)
                                                ↓
                                           Scheduler.run()
                                                ↓
                        ┌─────────┬──────────┬──────────┬─────────┐
                        │  Input  │ Physics  │  Logic   │ Render  │
                        │ (clear  │ (step,   │ (scripts,│ (submit │
                        │  frame, │  sync,   │  AI,     │  draw   │
                        │  poll)  │  raycast)│  audio)  │  cmds)  │
                        └─────────┴──────────┴──────────┴─────────┘
```

## ECS Design

- **Entity**: u64 packed (upper 32 = generation, lower 32 = index)
- **Components**: `Vec<Option<Box<dyn Any>>>` per TypeId, indexed by entity index — O(1)
- **Resources**: `HashMap<TypeId, ResourceEntry>` with integrated change tracking
- **Events**: typed event bus, publish/drain pattern

## Feature Gates (16 gates, 46 optional deps)

| Feature | Optional Deps | Description |
|---------|---------------|-------------|
| `rendering` | soorat, prakash, ranga | GPU rendering pipeline, PBR, color science |
| `audio` | dhvani, naad, shravan, goonj, garjan, ghurni | Audio engine, synthesis, codecs, spatial audio, reverb |
| `voice` | svara, shabda, prani | Speech synthesis, phonetics, voice character |
| `physics` | impetus | Rigid body physics, collision detection |
| `physics-3d` | impetus (3d feature) | Extends `physics` with 3D-specific support |
| `fluids` | pravash | SPH and shallow-water fluid simulation |
| `dynamics` | bijli, dravya, ushma, pavan | Electromagnetic, material, thermal, wind dynamics |
| `ai` | hoosh, reqwest, tokio | AI inference client with async runtime |
| `behavior` | bhava, bodh, mastishk, jantu | Behavior trees, perception, neural networks, creature AI |
| `scripting` | kavach, tokio | WASM scripting sandbox with async runtime |
| `multiplayer` | majra | Relay networking, state synchronization |
| `navigation` | raasta | Pathfinding, navmesh, steering |
| `biology` | sharira, jivanu, rasayan, vanaspati | Anatomy, microbiology, biochemistry, botany |
| `chemistry` | kimiya, khanij, tanmatra, kana | Reactions, mineralogy, molecular, particle |
| `astronomy` | falak, jyotish, tara, brahmanda, badal | Orbital mechanics, astro-observation, stars, cosmology, clouds |
| `world` | itihas, sankhya, varna, pramana | History, demographics, culture, measurement |
| `full` | (all of the above) | Every feature gate enabled |

## Always-On Dependencies (8)

| Crate | Purpose |
|-------|---------|
| hisab | Math types (Vec3, Mat4, Quat) via glam re-exports |
| serde + serde_json | Serialization |
| toml | Scene file format; in 2.0.0 bayan |
| anyhow + thiserror | Error handling |
| tracing | Structured logging |
| crossbeam-channel | Lock-free message passing |
| clap | CLI argument parsing |
| tracing-subscriber | Log output (CLI binary) |

## Consumers

- **joshua** — simulation layer (depends on kiran)
- **salai** — editor (depends on kiran)
