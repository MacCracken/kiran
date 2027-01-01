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
tag = "3.6.2"
modules = ["dist/hisab.cyr"]

[deps.impetus]
git = "https://github.com/MacCracken/impetus.git"
tag = "2.1.1"
modules = ["dist/impetus.cyr"]

[deps.kiran]
git = "https://github.com/MacCracken/kiran.git"
tag = "2.0.1"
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

## A frame

What happens in a frame are **systems**: functions that get the world, in four stages, input, physics, game logic and rendering.

```cyrius
kiran_scheduler_add_fn(&systems, "move", KIRAN_STAGE_PHYSICS, &move, &err)?;
kiran_scheduler_add_fn(&systems, "collect", KIRAN_STAGE_GAME_LOGIC, &collect, &err)?;
...
kiran_clock_tick(kiran_resource_mut<KiranClock>(world), dt);     # how long the last frame was, in seconds
kiran_scheduler_run(&systems, world, &err)?;
```

**Bodies move in steps of one length**, however long the frame was, so that the game goes the same on every machine. The clock says how many are due:

```cyrius
fn move(w: *KiranWorld, err: *KiranError): i64 {
    var clock: *KiranClock = kiran_resource_mut<KiranClock>(w);
    while (kiran_clock_consume(clock) == 1) {
        var t, v = kiran_physics_step(w, err);
        if (t == Err) { return v; }
    }
    return 0;
}
```

**A frame that took too long** counts for a quarter of a second at the most, 15 steps. When a machine wakes up after a night the last frame was eight hours long, and nobody wants to wait for 1.7 million steps: the world stood still meanwhile. `clock.counted` says how much of the frame counts, and whatever moves with the frames and not in steps, such as animations, gets that in place of `dt`. `kiran_clock_set_most(clock, seconds, &err)` changes the limit, and `F64_INFINITY` takes it away, for a program without a screen that plays an hour at once.

What has happened waits as **events** until somebody takes them. Whoever drains a type of event gets all of it, so one system does:

```cyrius
var many = kiran_drain<KiranCollision>(events);
for (var i = 0; i < many; i += 1) {
    var c: *KiranCollision = kiran_drained<KiranCollision>(events, i);
    if (c.kind == KIRAN_COLLISION_STARTED) { ... }         # c.a and c.b have met
}
```

A game's own events are records like components: `kiran_publish(events, &one, &err)`.

While a query goes through the world nobody should come or go. `KiranCommands` writes down what is to change, and `kiran_commands_apply` does it afterwards.

## What goes wrong, and memory

- **A call that can fail** returns `Ok` or `Err` and writes into a `KiranError` what was wrong: `kiran_error_text(&err)`. `?` hands an `Err` on. In a system, 0 is all right, and anything else is a code; the scheduler runs the others all the same and tells which one failed.
- **Results have no type of their own.** For the fields of what comes out of one, a line of the game's does: `fn world_of(p): *KiranWorld { return p; }`.
- **Where a comment says that an address can be 0**, look first.
- **What a world has, it gives back**: `kiran_world_free(world)`. What the game has made by an `…_init` and not given to a world has a `…_drop`.

## Everything else

| For | Start, and in each frame | More |
|---|---|---|
| keys, mouse, gamepad | `kiran_input_process` for each event, `kiran_input_clear_frame` at the end; `KiranActions` gives keys a meaning | [input, actions](../reference/kiran.md#input) |
| bodies | `kiran_physics_start`, `kiran_physics_step` | [physics](../reference/kiran-physics.md) |
| water | a `KiranFluid`, `kiran_fluid_flow` | [fluids](../reference/kiran-fluids.md) |
| people who go somewhere | `kiran_nav_start`, `kiran_nav_walk` | [navigation](../reference/kiran-navigation.md) |
| sound | `kiran_audio_start`, `kiran_audio_render` | [audio](../reference/kiran-audio.md), and [`audio_demo.cyr`](../examples/audio_demo.cyr) |
| what is seen | `kiran_stage_start`, `kiran_stage_draw` | [graphics](graphics.md) |
| animation | a `KiranAnimState`, `kiran_anim_tick` | [animation](../reference/kiran.md#animation) |
| several machines | `kiran_net_listen` or `kiran_net_connect`, `kiran_net_step` | [multiplayer](multiplayer.md) |
| scripts | `kiran_scripts_start`, `kiran_scripts_run` | [scripts](scripts.md) |
| figures that a language model speaks for | `kiran_ask_start`, `kiran_answers_run` | [language models](language-models.md) |
| moods and drives | `kiran_behavior_start`, `kiran_moods_step`; `kiran_creatures_start`, `kiran_creatures_step` | [behavior](behavior.md) |
| heat, blows, wings | `kiran_heat_start`, `kiran_heat_run`; `kiran_wear_start`; `kiran_wings_start` | [dynamics](dynamics.md) |
| plants, germs, what is radioactive | `kiran_plants_start`, `kiran_plants_step` and their like | [living things](living-things.md) |
| planets, weather, chance | `kiran_orbits_start`, `kiran_weather_start`, `kiran_chance_start` | [sky and weather](sky-and-weather.md) |
| saving | `kiran_scene_save` | [levels](levels.md#from-code) |
| files that change while the game runs | `KiranSceneReloader`, `KiranAssets` | [reload, assets](../reference/kiran.md#reload) |
| how long frames take | `KiranProfiler` | [profiler](../reference/kiran.md#profiler) |

kiran has no loop and no window of its own yet; both come with 2.1.0 ([roadmap](../development/roadmap.md#210--a-game-that-runs)). [`game_loop.cyr`](../examples/game_loop.cyr) shows what a loop does, and [graphics](graphics.md) how a program draws.

## How large a game can be

The compiler takes 24 MiB of source, comments and stdlib included, and not everything fits into one program. **Up to about 16.5 MB of bundles do.** With the libraries that they need, in MB:

| | | | |
|---|---|---|---|
| core, with hisab | 5.1 | sound, all of it | 6.4 |
| voices, behind sound | 3.2 | moods, drives, brains | 2.4 |
| people who go somewhere | 1.4 | what is seen, and filters | 1.8 |
| heat, blows, wings | 1.2 | orbits and weather | 0.9 |
| cultures and chance | 0.8 | water | 0.8 |
| bodies | 0.6 | plants and germs | 0.5 |
| scripts | 0.4 | several machines | 0.3 |
| chemistry | 0.3 | language models | 0.1 |

Tried on 2026-12-31: bodies, people who go somewhere, all of sound, what is seen, several machines, scripts and a language model fit together (16.0). So do bodies, sound, voices and what is seen (16.6), and everything but sound, voices, films, the sky and chance (14.8). Bodies, people who go somewhere, sound, what is seen and moods don't (17.7). A game that needs only a part of a group, such as sound without weather and machines, saves the libraries behind the rest.
