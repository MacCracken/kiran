# From 1.1.0 to 2.0.0

For whoever has a game or a tool on the Rust crate `kiran = "1"`. 2.0.0 is the same engine in Cyrius: everything that 1.1.0 has is there, under names that follow from the old ones. Three things are different:

1. [how a call looks](#how-a-call-looks), as Cyrius has no methods and no exceptions,
2. [what happens by itself](#what-happens-by-itself-now): much of what 1.1.0 only worked out, 2.0.0 does,
3. [numbers](#numbers-that-are-different): where 1.1.0 was off, 2.0.0 is exact.

Every old name with its new one is in the [ledger](../development/ledger.md#public-items). Levels in TOML load as they are, but for the [few things below](#levels).

## How a call looks

| 1.1.0 | 2.0.0 |
|---|---|
| `World::new()` | `var t, w = kiran_world_new(&err);` |
| `world.insert_component(e, Health(100.0))?` | `kiran_set(world, e, &health, err)?;` |
| `world.get_component::<Health>(e)` | `kiran_get<Health>(world, e)`, an address, or 0 |
| `for (e, h) in world.query::<Health>()` | `kiran_query<Health>(world, &q); while (kiran_query_next(&q) == 1) { … }` |
| `SoundSource::new("a.wav").with_volume(0.5)` | `kiran_sound_init(&s, str_from("a.wav"));` and `kiran_sound_volume(&s, 0.5);` |
| `Result<T, KiranError>` | `Ok` or `Err` with a value, and a `KiranError` that the caller brings: `var t, v = f(…, &err);`, and `kiran_error_text(&err)` says what is wrong |
| `Option<T>` | 0 for nothing, or the call says so |
| `impl System for Movement` | `impl KiranSystem for Movement`, or any function with `kiran_scheduler_add_fn` |
| a value that goes out of scope | `kiran_…_drop(&it)` for what owns something, and `kiran_world_free(world)` for all that a world has |
| `features = ["physics"]` | a bundle in `[deps]`, and an `include` ([below](#features-are-bundles)) |

- **A value that is given to a world is copied into it**, together with what it owns. Whoever gave it doesn't drop it.
- **The address of a component is good for as long as the component is there.** Nobody notices by themselves that something was written there: a `KiranChanges` is what the `ChangeTracker` was, and `kiran_mark_changed<Health>(&changes, e, tick, err)` tells it.
- **Whatever takes memory can fail**, and says so: a function that returns 1 or 0, or `Ok` or `Err`. The compiler warns of a result that nobody looks at.
- **Nothing in kiran ends the program**, as before.

[`docs/examples/`](../examples/) has whole programs, among them the counterparts of 1.1.0's eight, and [making a game](making-a-game.md) goes through one.

## Features are bundles

A game includes the core, `kiran.cyr`, and the bundles that it wants, each behind the libraries that it stands on. The comment over each `[lib.…]` in [`cyrius.cyml`](../../cyrius.cyml) says which those are.

| Feature | Bundles |
|---|---|
| none | `kiran` |
| `rendering` | `kiran-models`, `kiran-images`, `kiran-rendering` |
| `audio` | `kiran-audio`, and `-files`, `-made` (weather and machines), `kiran-acoustics` (rooms and walls), `kiran-audio-bodies` (sounds of blows), `kiran-loudspeaker` |
| `voice` | `kiran-voice` |
| `media` | `kiran-media` |
| `physics`, `physics-3d` | `kiran-physics` or `kiran-physics-3d`, one of the two |
| `fluids` | `kiran-fluids`, and `kiran-fluid-bodies` for what floats |
| `navigation` | `kiran-navigation`, and `kiran-navigation-bodies` for people who walk as bodies |
| `dynamics` | `kiran-dynamics`, and `kiran-heat`, `kiran-heat-bodies`, `kiran-wear`, `kiran-wings` for what they do |
| `behavior` | `kiran-behavior`, `kiran-creatures`, `kiran-brain` |
| `ai` | `kiran-ai`, and `kiran-ai-voice`, `kiran-ai-behavior` |
| `scripting` | `kiran-script`, and `kiran-script-audio`, `kiran-script-voice` |
| `multiplayer` | `kiran-net` |
| `biology` | `kiran-biology`, and `kiran-plants` |
| `chemistry` | `kiran-chemistry`, and `kiran-decays` |
| `astronomy` | `kiran-astronomy`, and `kiran-orbits`, `kiran-weather` with `-heat`, `-wings`, `-bodies`, `-plants`, `-audio` behind it |
| `world` | `kiran-lore`, and `kiran-chance` |
| `full` | there is none: a program that large doesn't compile ([what fits](making-a-game.md#how-large-a-game-can-be)) |

1.1.0 also re-exported its libraries. A game includes those itself now, as they are.

## What happens by itself now

In 1.1.0 many components were numbers that a game had to do something with. Here a bundle does it, from the moment that its `…_start` is called and its `…_step` or `…_run` once in a frame. **Without the start all is as in 1.1.0**, so a game that does something of this by itself leaves that call out.

| What | begins with | Conflict |
|---|---|---|
| Taps make water, and what is lighter than it floats and makes waves | `kiran_fluid_flow`, `kiran_fluid_carry` | C84, C85 |
| People walk along their paths, and step aside for each other | `kiran_nav_start` | C86 |
| Sounds are heard, end, and no longer say that they are `playing`; rain, thunder and engines as well | `kiran_audio_start`, `kiran_audio_make_sounds` | C87, C88 |
| Walls muffle, rooms echo, and what goes past changes its pitch | `kiran_acoustics_start` | C90 |
| Figures speak and animals call | `kiran_voices_start` | C92 |
| A film has a time that goes on, and a sound | `kiran_media_start` | C93 |
| All that is visible is drawn, with one call | `kiran_stage_start`, `kiran_stage_draw` | C94, C95 |
| Exposure, grading and filters are seen | with the renderer, and `kiran_images_start` | C96, C97 |
| Machines are connected, and what is `shared` keeps in step | `kiran_net_listen`, `kiran_net_connect` | C99, C100 |
| Scripts are told something and answer, beside the game | `kiran_scripts_start` | C101, C102 |
| Figures ask a language model, and the answer is an event | `kiran_ask` | C106 |
| Plants grow, germs multiply, what is radioactive gets weaker, runners tire | `kiran_plants_start`, `kiran_germs_start`, `kiran_decays_start`, `kiran_runners_start` | C108 to C111 |
| Planets go round, and weather is felt and heard | `kiran_orbits_start`, `kiran_weather_start` | C112, C113 |
| Chance draws numbers | `kiran_chance_start` | C114 |

## What behaves otherwise

Each was a mistake of 1.1.0, or is what its own documentation says. Those that a game may have got used to come with what to do.

| | 1.1.0 | 2.0.0 | What to do |
|---|---|---|---|
| **C1** a camera that follows | catches up by `smoothing · dt`, so by the frame rate | by `1 - e^(-smoothing · dt)`, the same at any rate | at 60 frames a second a `smoothing` of 5.22 comes as near as 5 did |
| **C2** the clock, a second at once in steps of 1/60 | 59 steps | 60 | nothing. A step such as 0.1 s is exact as a rate: `kiran_clock_set_rate` |
| **C115** a frame that took too long | all of it is caught up, however many steps that takes | a quarter of a second of it counts (since 2.0.1) | whoever lets much time pass at once on purpose: `kiran_clock_set_most(clock, F64_INFINITY, &err)` |
| **C116** a level's file that changes while the game runs | all of its entities are made anew | only what the file says differently changes (since 2.0.2) | nothing. To begin a level anew: `kiran_scene_reloader_load` once more |
| **C117** what the game has hung on an entity of a level that goes | stays, without a parent | goes along (since 2.0.2) | take off before what is to stay |
| **C118** a word in a level that nobody knows | passed over | passed over, and told by `kiran check` and in the log (since 2.0.2) | let words of your own begin with an underscore |
| **C32** an entity that is gone | "does not exist" or "already despawned", by whether its place is taken | always gone already | |
| **C33** a child whose `Parent` was written by hand | has no place, or an old one | goes with its parent | |
| **C34** systems that wait for each other in a circle | all of their stage lose their order | only those of the circle do | |
| **C78** an animation that plays once | goes on for ever | stops at its end | say how long it is |
| **C79** an animation behind a blend | begins when the blend is over | begins along with it | take the blend's length off times that were set by the old beginning |
| **C82** the third number of a body's place in 2D | set to 0 by each step | the game's | |
| **C83** a body in 3D | knows only its turn around z | turns freely | read the quaternion and not an angle |
| **C88** how far to the side a sound is | by metres | by the direction | `kiran_audio_pan` still gives the old number |
| **C91** the front of an `AcousticSource` | in the world | seen from its entity, and turns with it | write it as seen from there |
| **C103** a script's memory | without a limit | limited, as said | say more, if it needs more |
| **C104, C105** daimon | as it was | as it is since 2.6 | |
| **C107** a mood in words | the strongest feeling, without its sign | bhava's name of the mood and its sentences | |

## Levels

TOML levels of 1.1.0 load. Different is:

- **A file's name ends with `.toml` or `.cyml`.** [CYML](levels.md#the-two-forms) is the second way to write one.
- **`position` is seen from the entity that something hangs on** (C77), so a lamp goes with its table. There is no `Position` any more: read that of the `KiranTransform`, or the `KiranGlobalTransform` for the place in the world. A body stands where its entity does, and is as large (C81).
- **What a prefab says is only a default** (C76). An entity that says `position = [0, 0, 0]` is there. Leave the line out to take the prefab's.
- **A sound with `looping = true` begins by itself** (C89). `kiran_sound_stop` after spawning keeps it silent.
- **`light_intensity` is a white lamp**, and a level without any light has daylight (C95).
- **`kiran check` finds more**, and counts what entities have from their prefabs (C80).

## Messages and saved data

JSON of components has 1.1.0's names and reads the same. Messages between machines are another matter: they say how an entity is turned and who is gone (C99), so machines with 1.1.0 and with 2.0.0 don't understand each other.

## Numbers that are different

2.0.0 gives the number nearest to the exact one, or one of its two neighbours, and the same bits on every machine ([ADR 006](../adr/006-one-error-limit.md)). Sums that go on for hours don't drift ([ADR 008](../adr/008-exact-running-sums.md)). Most values differ from 1.1.0's in the last digits only. **A test that compares with a printed value of 1.1.0 fails**, and has to take the new one.

These are off by more, or decide something. The [register](../development/conflicts.md) has every row, with its cause.

| | 1.1.0 | 2.0.0 |
|---|---|---|
| **C3** the air in a concrete room of 10 × 8 × 3 m that is turned by 45° | 486 m³, echo 14.6 s | 240 m³, 7.21 s |
| **C4** a box at the very edge of the picture | can be left out | is drawn |
| **C6, C8, C9** a blend, a fade of 1 s, or 60 steps to another machine's place, at 60 frames a second | over after 61 | after 60 |
| **C10** a tap with 3 drops a second, 36,000 frames of 0.02 s | 2,160 drops | 2,159 |
| **C11, C58** a point at a distance of 1.00000002 from a circle of radius 1 | inside, arrived | outside, on the way |
| **C12** aluminium | 69 GPa | 68.9 GPa, as the Aluminum Association has it |
| **C13** an animation's time after an hour | 3597.2 s | 3600.0 s |
| **C14** the clock after an hour at 144 frames a second | 3599.999999964 s | 3600 s |
| **C24** 1e8 + 1 - 1e8 + 1 as f32s | 1 | 2 |
| **C5** a body at `[0.1, 9.81]` in a level | 0.10000000149, 9.8100004196 | 0.1, 9.81 |

## What is not there any more

- **`FrameArena`**: the stdlib's arena does the same (`arena_new`, `arena_alloc`, `arena_reset`), but doesn't set memory to 0.
- **`Position`**: see [levels](#levels).
- **The re-exports** of other libraries.
- **`full`**, see [above](#features-are-bundles).
- **The crate.** 1.1.0 stays on crates.io and gets no more releases. 2.0.0 comes as a git tag, for `[deps]` in a `cyrius.cyml`.
