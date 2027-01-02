# How to make a game

This goes through a small whole game, [`first_game.cyr`](../examples/first_game.cyr): a ball falls through three coins and collects them. Then it says where everything else is.

```sh
bash scripts/example.sh first_game                         # in a checkout of kiran: builds it and plays it
```

## A project

A game is a Cyrius project that lists kiran and what it stands on. In `cyrius.cyml`:

```toml
[package]
name = "first-game"
version = "0.1.0"
cyrius = "6.7.24"

[build]
entry = "src/main.cyr"
output = "build/first-game"

[deps]
stdlib = ["syscalls", "string", "fmt", "alloc", "vec", "str", "io", "args", "fnptr", "result", "math"]

[deps.hisab]
git = "https://github.com/MacCracken/hisab.git"
tag = "3.7.2"
modules = ["dist/hisab.cyr"]

[deps.impetus]
git = "https://github.com/MacCracken/impetus.git"
tag = "2.1.2"
modules = ["dist/impetus.cyr"]

[deps.kiran]
git = "https://github.com/MacCracken/kiran.git"
tag = "2.2.0"
modules = ["dist/kiran.cyr", "dist/kiran-physics.cyr"]
```

`cyrius deps` fetches them into `lib/`, with whatever they need of the stdlib. The tags are those that kiran is tried with, in its own [`cyrius.cyml`](../../cyrius.cyml). In the program they are included in this order, each behind what it stands on:

```cyrius
include "lib/hisab.cyr"
include "lib/kiran.cyr"
include "lib/impetus.cyr"
include "lib/kiran-physics.cyr"
```

What each bundle has and what goes in front of it is in the [reference](../reference/README.md).

## The world

A **world** has **entities**, which are only numbers, and what they have: **components**. What there is once for all is a **resource**. Both are records of the game's own or of kiran's, found by their type:

```cyrius
struct Coin { worth; }
impl KiranComponent for Coin {
    fn component_name(self): cstring { return "Coin"; }
}

var e = kiran_spawn(world, &err)?;
var coin = Coin { 5 };
kiran_set(world, e, &coin, &err)?;                         # copied into the world
var there: *Coin = kiran_get<Coin>(world, e);              # its address in there, or 0
```

A component that owns memory has a `component_drop` as well, which says what gives it back. The world calls it when the entity goes.

A resource is there with `kiran_set_resource`, found with `kiran_resource<KiranClock>(world)`, and taken away with `kiran_remove_resource<KiranClock>(world, 0)`. That works for kiran's own as well: a menu without physics takes the `KiranPhysics` away, and `kiran_physics_start` begins anew. What goes along with its steps, such as wings and wear, has to be started again then, too. A `KiranShelf` only goes once the renderer that shows it is closed.

Everybody who has something is found by a query:

```cyrius
var q: KiranQuery;
kiran_query<Coin>(world, &q);
kiran_query_with<KiranTransform>(&q);                      # and this as well
while (kiran_query_next(&q) == 1) {
    kiran_query_get<Coin>(&q).worth = 10;                  # q.entity is who it is
}
```

## A level

Who is there from the beginning stands in a [level](levels.md), a text file:

```toml
name = "Yard"

[[prefabs]]
name = "coin"
tags = ["coin"]

[[entities]]
name = "Ground"
physics = { body_type = "static", collider = { shape = "box", half_extents = [10, 0.5, 10] } }

[[entities]]
name = "Gold"
prefab = "coin"
position = [0, 2, 0]
physics = { body_type = "static", collider = { shape = "ball", radius = 0.2 } }
```

`physics` is a word of `kiran-physics`. **So its start comes before the level is spawned**, and so does that of every other bundle whose words are in it:

```cyrius
kiran_physics_start(world, 0, &err)?;
var level = kiran_scene_load_file("levels/yard.toml", &err)?;
kiran_scene_spawn(world, level, KIRAN_ENTITY_NONE, default_alloc(), &err)?;
kiran_scene_free(level);
```

A whole game with a window, sound and levels of its own is [Ebbpost](../examples/ebbpost/README.md). Its rules know nothing of the rest, so it can be played without a window as well.

## The loop

**Steps and pictures** are two things. The world goes on in steps of a 60th of a second, which are all alike. A picture comes as often as the screen shows one: there can be no step for a picture, or two. So a game goes the same way on every machine, and without a screen as well. kiran's loop does both:

```cyrius
kiran_game_start(world, &err)?;                            # the loop, and a clock, events, commands and input
kiran_bodies_play(world, &err)?;                           # bodies go along with it
kiran_scheduler_add_fn(kiran_game_systems(world), "jump", KIRAN_STAGE_INPUT, &jump, &err)?;
kiran_scheduler_add_fn(kiran_game_systems(world), "collect", KIRAN_STAGE_GAME_LOGIC, &collect, &err)?;
```

What happens are **systems**: functions that get the world. Those of three stages run in each step, one stage after the other: `KIRAN_STAGE_INPUT`, `KIRAN_STAGE_PHYSICS` and `KIRAN_STAGE_GAME_LOGIC`. Those of `KIRAN_STAGE_RENDER` run once for each picture, after the steps.

```cyrius
while (kiran_game_frame(world, seconds, &err)? == 1) { ... }   # with a window: how long the last frame took; then draw
kiran_game_play(world, 600, &err)?;                            # without one: ten seconds, as fast as they go
```

- **In a step** everything moves by `clock.timestep`, and the time is `kiran_world_tick(world)`, in steps. The clock's `delta` and `elapsed` are those of the frames, for what is only seen.
- **What the player does** is handed over by `kiran_game_input(world, KiranKeyPressed(KIRAN_KEY_W), &err)`. A key is "just" pressed once for the steps and once for the pictures, however they fall. So a figure that jumps belongs into `KIRAN_STAGE_INPUT`, and a camera that turns with the mouse into `KIRAN_STAGE_RENDER`.
- **A pause** is `kiran_game_pause(world, 1)`. Pictures go on, with a menu for instance, and no time passes. `kiran_game_ahead(world, 1)` does a single step meanwhile, and `kiran_game_stop(world)` ends the game. An editor that runs a game in its own window uses the same calls.

**A frame that took too long** counts for a quarter of a second at the most, 15 steps. When a machine wakes up after a night the last frame was eight hours long, and nobody wants to wait for 1.7 million steps: the world stood still meanwhile. `clock.counted` says how much of the frame counts, and whatever moves with the pictures and not in steps, such as animations, gets that in place of `delta`. `kiran_clock_set_most(clock, seconds, &err)` changes the limit.

## Where a body is

An entity with a body says twice where it is: its `KiranBodyPlace` is the body's place in the world, in f64s, and its `KiranTransform` is what is drawn, heard and hung on. `kiran_bodies_play` keeps the two in one place:

- **A step moves the body**, and the entity goes along. Between two steps it is drawn a part of the way, so that it moves smoothly on any screen.
- **The game moves the entity** by its `KiranTransform`, and its body goes there at once. Writing the `KiranBodyPlace` does the same; when both are written, that one counts.
- **What hangs on an entity that moves**: walls, doors and lifts go along, which are static or kinematic. A crate is dynamic and goes its own way, so a table that is pulled away leaves it in the air, and it falls.
- **A size** changes what is seen, and not the body. For another size it is registered anew.

A lift that is to carry somebody gets a speed in its `KiranVelocity`. One that is set to a new place in each step gets there by little jumps, which whatever stands on it feels.

Whoever only wants to move the picture, a figure that trembles for instance, hangs it on the entity with the body, as an entity of its own.

## A loop of one's own

A game may do all of this itself. It calls `kiran_clock_tick` with what a frame took, `kiran_physics_step` as long as `kiran_clock_consume` says so, and `kiran_scheduler_run` for its systems, of all four stages at once. Then body and entity are two places which the game copies, or it calls `kiran_bodies_step` and `kiran_bodies_show` for that.

## Events

What has happened waits as **events**. Each system that reads them has a `KiranReader` of its own, and finds what has come since it looked last:

```cyrius
var many = kiran_read<KiranCollision>(events, &reader);    # `reader` is all 0 at first, and kept by the game
for (var i = 0; i < many; i += 1) {
    var c: *KiranCollision = kiran_read_at<KiranCollision>(events, &reader, i);
    if (c.kind == KIRAN_COLLISION_STARTED) { ... }         # c.a and c.b have met
}
```

In the loop an event stays until the end of the frame after the one in which it came, so nobody has to clear them away. `kiran_drain` takes events away, and then nobody else gets them. A game's own events are records like components: `kiran_publish(events, &one, &err)`.

While a query goes through the world nobody should come or go. `KiranCommands` writes down what is to change, and the loop does it after the step, or `kiran_commands_apply` at once.

## What goes wrong, and memory

- **A call that can fail** returns `Ok` or `Err` and writes into a `KiranError` what was wrong: `kiran_error_text(&err)`. `?` hands an `Err` on. In a system, 0 is all right, and anything else is a code; the scheduler runs the others all the same and tells which one failed.
- **Results have no type of their own.** For the fields of what comes out of one, a line of the game's does: `fn world_of(p): *KiranWorld { return p; }`.
- **Where a comment says that an address can be 0**, look first.
- **What a world has, it gives back**: `kiran_world_free(world)`. What the game has made by an `…_init` and not given to a world has a `…_drop`.

## Everything else

| For | Start, and in each frame | More |
|---|---|---|
| keys, mouse, gamepad | `kiran_game_input` for each event; the word `player` in a level moves a figure by them ([levels](levels.md#who-is-played-the-core-in-kirans-loop)), and `KiranActions` gives keys another meaning | [input, actions](../reference/kiran.md#input) |
| bodies | `kiran_physics_start`, `kiran_bodies_play` once | [physics](../reference/kiran-physics.md) |
| water | a `KiranFluid`, `kiran_fluid_flow` | [fluids](../reference/kiran-fluids.md) |
| people who go somewhere | `kiran_nav_start`, `kiran_nav_walk` | [navigation](../reference/kiran-navigation.md) |
| sound | `kiran_audio_start`, and `kiran_loudspeaker_start` for a loudspeaker ([ADR 034](../adr/034-a-loudspeaker-beside-the-game.md)); `kiran_audio_read_behind` and `kiran_audio_ready`, so that no picture waits for a file | [audio](../reference/kiran-audio.md), [loudspeaker](../reference/kiran-loudspeaker.md), and [`audio_demo.cyr`](../examples/audio_demo.cyr) |
| what is seen | `kiran_stage_start`, `kiran_stage_draw` | [graphics](graphics.md) |
| who is clicked, and names over heads | `kiran_sight_set`, `kiran_sight_ray`, `kiran_sight_hit`, `kiran_sight_point` | [sight](../reference/kiran.md#sight) |
| animation | a `KiranAnimState`, `kiran_anim_tick` | [animation](../reference/kiran.md#animation) |
| several machines | `kiran_net_listen` or `kiran_net_connect`, `kiran_net_step` | [multiplayer](multiplayer.md) |
| scripts | `kiran_scripts_start`, `kiran_scripts_run` | [scripts](scripts.md) |
| figures that a language model speaks for | `kiran_ask_start`, `kiran_answers_run` | [language models](language-models.md) |
| moods and drives | `kiran_behavior_start`, `kiran_moods_step`; `kiran_creatures_start`, `kiran_creatures_step` | [behavior](behavior.md) |
| heat, blows, wings | `kiran_heat_start`, `kiran_heat_run`; `kiran_wear_start`; `kiran_wings_start` | [dynamics](dynamics.md) |
| plants, germs, what is radioactive | `kiran_plants_start`, `kiran_plants_step` and their like | [living things](living-things.md) |
| planets, weather, chance | `kiran_orbits_start`, `kiran_weather_start`, `kiran_chance_start` | [sky and weather](sky-and-weather.md) |
| saving | `kiran_scene_save_from`, `kiran_scene_save` | [levels](levels.md#from-code) |
| files that change while the game runs | `KiranSceneReloader`, `KiranAssets` | [reload, assets](../reference/kiran.md#reload) |
| texts over the picture, and menus | `kiran_menus_start`, `kiran_value_set`, `KiranPressed`, `kiran_level_asked` | [levels](levels.md#texts-and-menus-kiran-menus), [ADR 039](../adr/039-menus-and-texts-over-the-picture.md) |
| how long frames take | `KiranProfiler` | [profiler](../reference/kiran.md#profiler) |

`kiran-play` plays a level in a window ([graphics](graphics.md)), and [Ebbpost](../examples/ebbpost/README.md) is a small game with rules, sound and a window of its own. [`game_loop.cyr`](../examples/game_loop.cyr) is the smallest game with a loop, and [graphics](graphics.md) says how a program draws.

## How large a game can be

The compiler takes 24 MiB of source, comments and stdlib included, and not everything fits into one program. **Up to about 18 MB of bundles do**, with the modules of the stdlib that they ask for and no others. With the libraries that they need, in MB:

| | | | |
|---|---|---|---|
| core, with hisab | 5.4 | sound, all of it | 6.5 |
| voices, behind sound | 3.2 | moods, drives, brains | 2.5 |
| people who go somewhere | 1.4 | what is seen, and filters | 1.9 |
| heat, blows, wings | 1.2 | orbits and weather | 1.0 |
| cultures and chance | 0.8 | water | 0.8 |
| bodies | 0.7 | plants and germs | 0.5 |
| scripts | 0.4 | several machines | 0.3 |
| chemistry | 0.3 | language models | 0.1 |

Tried on 2027-01-02: bodies, people who go somewhere, all of sound, what is seen, several machines, scripts and a language model fit together (16.8). So do bodies, all of sound, voices and what is seen (17.9). Bodies, people who go somewhere, sound, what is seen and moods don't (18.6). The compiler takes 1,024 kinds of records as well: everything but sound, voices, films, the sky and chance fits (15.5), and no longer when plants and chemistry come to it. A game that needs only a part of a group, such as sound without weather and machines, saves the libraries behind the rest.

## What has to come along with a game

kiran is under the GPL, version 3 only, and so is a game that is built with it. Three libraries hold work of others, whose texts have to lie beside the program or in its documentation:

| A game with | brings along | from |
|---|---|---|
| sound files or the sound of films (shravan) | [`LICENSE-THIRD-PARTY`](https://github.com/MacCracken/shravan/blob/2.12.11/LICENSE-THIRD-PARTY) and [`COPYING`](https://github.com/MacCracken/shravan/blob/2.12.11/COPYING), for what is ported from libopus, FFmpeg and others | its release, as files |
| voices (shabdakosh) | [`LICENSE-CMUDICT`](https://github.com/MacCracken/shabdakosh/blob/3.5.0/LICENSE-CMUDICT), for the dictionary of how words are spoken | its repository |
| the letters of `rekha_face_data.cyr` | [`LICENSE-LiberationFonts`](https://github.com/MacCracken/rekha/blob/1.3.1/fonts/LICENSE-LiberationFonts), for Liberation Sans | its repository |

In the source the first two stand at the top of what they belong to, in `lib/shravan.cyr` and `lib/shabdakosh.cyr`.
