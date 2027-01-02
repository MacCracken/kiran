# Architecture

kiran is a library for games: a world of entities, what they have, and what happens to them in each frame. It owns that world, the loop's parts, scenes and what joins the rest. Mathematics, physics, sound, drawing and the sciences are other libraries' work, one for each ([plan §1.3](../development/kiran-port-plan.md)).

## A core and bundles

- **The core**, `dist/kiran.cyr`, needs hisab and the stdlib, and knows nothing of what comes behind it.
- **Each other bundle** does one thing and stands on at most a few libraries. A game includes the ones it wants, in the order that `cyrius.cyml` gives.
- **What joins two bundles is a third one.** Water and bodies don't know of each other; `kiran-fluid-bodies.cyr` gives each what it needs of the other, as functions that the one calls. So nobody pays for what they don't use.
- **No file includes another.** The order is that of `modules` in `cyrius.cyml`. A file uses the types of those before it; functions can stand anywhere, and those for the log and a few others stand behind.

There is no bundle with everything: such a program is larger than what the compiler takes ([what fits](../guides/making-a-game.md#how-large-a-game-can-be)).

## A frame

```
a scene file ─ kiran_scene_load ─ kiran_scene_spawn ─→ the world
                                                          │
 kiran_game_frame, or kiran_game_play                      │
                                                          │
   in each step   the parts that go along ─ input ─ physics ─ game logic ─ what waits is done
                                              │        │          │
                                  keys, mouse,   kiran_bodies_   people, scripts,
                                  gamepads       step and what   heat, plants,
                                                 goes along      weather

   in each picture   the parts that go along ─ render ─ kiran_propagate_transforms ─ kiran_stage_draw
                     (kiran_bodies_show)          │
                                      cameras, animations, kiran_audio_render
```

`game.cyr` is the loop ([ADR 031](../adr/031-the-loop-of-a-game.md)). A game puts its calls into systems, or into a loop of its own. Each bundle has a `…_start`, which puts its resource into the world and says what a level can say of it, and a `…_step`, `…_run` or `…_flow` for a step.

## The world

- **An entity** is a number: its place in the lower 32 bits, and how many had that place before in the upper ones. So an old number never means somebody else.
- **Components are found by their type** ([ADR 007](../adr/007-component-ids-and-order.md)): a type says its name by the trait `KiranComponent`, and how to give back what it owns. Each has a store of its own, in pages, so a component stays where it is for as long as it is there.
- **Resources** are the same, one for each type and world.
- **Events** wait in a list for each type. Several systems can read them, each from where it was last, and the loop lets old ones go; or somebody drains them.
- **Order is by index**, that of the entities or of the first registration, and never by an address or a hash. The same game gives the same bits on every machine.
- **Sums that go on are exact** ([ADR 008](../adr/008-exact-running-sums.md)), and what is stored is rounded once ([ADR 006](../adr/006-one-error-limit.md)).

## The core

In the order of `cyrius.cyml`:

| Module | What it has |
|---|---|
| `text.cyr` | texts of a limited length |
| `error.cyr` | codes, texts and the `Err` that every module returns |
| `sum.cyr` | sums without any error, for all that adds up from frame to frame |
| `wide.cyr` | triple-doubles, for what is rounded once at the end |
| `exact.cyr` | products and sums of f32s without any error, for directions and the sides of planes |
| `files.cyr` | whole files up to a size, and whether a path stays in the working directory |
| `table.cyr` | values out of a CYML or TOML file, with the line of a mistake, and back |
| `keys.cyr` | the words in a scene that nobody knows, and those of somebody's own |
| `scene.cyr` | a scene file as records, loaded and written in both formats |
| `scene_make.cyr` | the same records, put together by a program |
| `store.cyr` | values of one type for each entity |
| `world.cyr` | the world: entities, components, resources, queries |
| `clock.cyr` | how long a game has been running, and how many steps are due |
| `changes.cyr` | what was marked as changed |
| `events.cyr` | what was published |
| `commands.cyr` | bundles, and changes that wait |
| `scheduler.cyr` | what runs in each step, and in which order |
| `states.cyr` | what the game is at: a menu, playing |
| `archetypes.cyr` | components in tables by the types that an entity has, beside the world |
| `floats.cyr` | lists of f32s, and points by their axes |
| `pool.cyr` | objects that are used again |
| `jobs.cyr` | work that is spread over the processor's cores |
| `hierarchy.cyr` | entities that hang on others |
| `turn.cyr` | an axis and degrees, and the quaternion of that |
| `transform.cyr` | where that puts them |
| `parts.cyr` | what an entity can have besides: name, tags, light, note, surface |
| `scene_check.cyr` | the mistakes in a scene, and the files that it names |
| `origin.cyr` | what an entity remembers of its scene |
| `spawn.cyr` | a scene into a world, with handlers for sounds and bodies |
| `scene_update.cyr` | a changed scene into a world that has an earlier one, and a changed file |
| `scene_save.cyr` | a world as a scene |
| `watch.cyr` | files that change |
| `reload.cyr` | scenes and shaders while the game runs |
| `input.cyr` | keys, the mouse, a gamepad, touches and text |
| `actions.cyr` | what the player wants to do, and the keys for it |
| `game.cyr` | the loop: steps, pictures, input that is handed over, a pause |
| `camera.cyr` | a camera and its matrices |
| `frustum.cyr` | boxes, and which of them a camera sees |
| `controllers.cyr` | what moves a camera, in code |
| `sight.cyr` | where a place is on the picture, and who is under a pixel ([ADR 036](../adr/036-what-is-under-a-pixel.md)) |
| `follow.cyr` | a camera that goes along behind somebody, as a level says it ([ADR 033](../adr/033-a-camera-that-goes-along.md)) |
| `player.cyr` | whom keys and mouse move, as a level says it ([ADR 037](../adr/037-whom-keys-and-mouse-move.md)) |
| `values.cyr` | numbers and texts of a game by their names, which texts over the picture say |
| `menus.cyr` | what texts and menus are in a level, which menu is open, and what a button does |
| `render.cyr` | what is to be drawn, what a renderer is, and one that only remembers |
| `animation.cyr` | which animation somebody plays, and how one goes over into the next |
| `gizmos.cyr` | shapes that show what a game knows |
| `profiler.cyr` | how long frames take, and the systems in them |
| `assets.cyr` | a game's files: their numbers, kinds and sizes, and which have changed |
| `loader.cyr` | reads them, a few in each frame, or by other threads |
| `preprocess.cyr` | the steps that prepare them before a game runs |
| `log.cyr` | events, under `-D KIRAN_LOGGING` |

What the command `kiran` does is in `programs/kiran.cyr`, what its `run` plays in `programs/play.cyr`, and the viewer in `programs/show.cyr`. None of them is in a bundle. The program has bodies in three dimensions besides the core.

## Bodies

A game that has bodies lists one of impetus's two bundles behind the core, and then `dist/kiran-physics.cyr` for two dimensions or `dist/kiran-physics-3d.cyr` for three. The calls are the same but for what a turn is: an angle, or a quaternion. Both have `bodies.cyr` (what an entity says of its body), `physics.cyr` (impetus's world, who has which body in it, and a step), `physics_shapes.cyr` (outlines for an editor), `physics_scene.cyr` (bodies from a scene, and back into one) and `bodies_shown.cyr` (a body and its entity in one place, and on its way between two steps; [ADR 030](../adr/030-a-body-and-its-entity-in-one-place.md)); and each has its own of `motion_2d.cyr` or `motion_3d.cyr` (where a body is and how fast, and how that goes to impetus and back), `body_spot_2d.cyr` or `body_spot_3d.cyr` (how a body from a scene is turned), and `shown_2d.cyr` or `shown_3d.cyr` (how its entity is turned, seen from what that hangs on). The core knows nothing of them: `kiran_physics_start` puts a `KiranPhysics` into the world and asks the core to be called when a scene has a body (`kiran_scene_handle`) and when one is saved (`kiran_scene_handle_saving`).

## Water

A game that has water lists pravash's bundle and `dist/kiran-fluids.cyr`: `fluids.cyr` (what an entity says of a tap or of a thing in the water, the drops, and a step of them) and `taps.cyr` (a flow: taps pour and the water goes on, for as long as it is told). `dist/kiran-fluid-bodies.cyr`, behind that and physics, is `fluid_bodies.cyr`: `kiran_fluid_carry` puts three functions into the `KiranFluid`, which a flow calls when it begins, after each step and when it ends. So neither bundle knows of the other ([ADR 014](../adr/014-taps-and-things-that-float.md)).

## People who go somewhere

A game with people who go somewhere lists raasta's bundle and `dist/kiran-navigation.cyr`: `nav.cyr` (who goes where, and how fast from here) and `walk.cyr` (sends somebody over a grid or a mesh, and lets everybody walk and step aside). `dist/kiran-navigation-bodies.cyr`, behind that and physics, is `walk_bodies.cyr`: `kiran_nav_carry` puts two functions into the `KiranNav`, one that finds somebody's body and one that pushes it ([ADR 015](../adr/015-people-who-walk.md)).

## Sound

A game that is heard lists abaco's bundle, dhvani-core.cyr and `dist/kiran-audio.cyr`: `sounds.cyr` (what makes a sound, and what sets it off) and `mix.cyr` (`kiran_audio_render`, which makes blocks of left and right of all that is heard). Three more go behind it. `kiran-audio-files.cyr` is `sound_files.cyr`: it gives the `KiranAudio` a function that reads a file by shravan. `kiran-audio-made.cyr` is `sound_made.cyr`: one that adds weather and machines to a block. `kiran-audio-bodies.cyr` is `sound_bodies.cyr`: one that says which collisions there were. So none of them knows another ([ADR 016](../adr/016-sound-that-is-finished.md)).

In kiran's loop `sound_steps.cyr`, in the same bundle, makes the sound in each step, and `sound_later.cyr` lets other threads read its files ([ADR 035](../adr/035-files-that-are-read-beside-the-game.md)). `dist/kiran-loudspeaker.cyr` goes behind it and the stdlib's vani: `loudspeaker.cyr` (the line between the game and a card, and its thread) and `sound_card.cyr` (the card itself, on Linux). See [ADR 034](../adr/034-a-loudspeaker-beside-the-game.md).

## Rooms

`dist/kiran-acoustics.cyr` goes behind goonj's bundle and `kiran-audio.cyr`: `acoustics.cyr` (rooms, walls, doors, sources and echoes as numbers) and `rooms.cyr`, which gives the mixer a `KiranHall`: functions that say before each block who is in which room, how each voice is heard from there, and what echoes ([ADR 017](../adr/017-rooms-that-are-heard.md)). In the core, `words.cyr` describes in one line each what a level can say of a room, a wall, a door, weather, a machine and a voice; by that all of them are read, written, checked, copied and compared.

## Voices

`dist/kiran-voice.cyr` goes behind the bundles of goonj, naad, svara, varna, shabdakosh, shabda and prani, and `kiran-audio.cyr`: `voices.cyr` (who has a voice, and what they are given to say), `speech.cyr` (a text as sounds, one after the other), `calls.cyr` (an animal's call, 5 ms at a time) and `talk.cyr`, which adds them to a block. A voice of the mixer's that is made while it is heard has a `feed`: a function that sees to it before each block that the next samples are there. They are in a ring, of which `mask` says how large it is ([ADR 018](../adr/018-figures-that-speak.md)).

## Films

`dist/kiran-media.cyr` goes behind `kiran-audio-files.cyr`: `media.cyr` (which film an entity shows, and how far it is), `film_sound.cyr` (opens a film and decodes its sound, packet by packet) and `films.cyr`, which adds films to a block and lets their time go on by it ([ADR 019](../adr/019-films-without-pictures.md)). The three bundles that add something to a block besides files each have a place among the mixer's `makers`, in a fixed order.

## What is seen

A game that is seen lists soorat-gltf.cyr, sankoch-zlib.cyr, chitra.cyr and `dist/kiran-models.cyr`: `looks.cyr` (what is seen of an entity, and how a level says it), `models.cyr` (reads a model from its file: pieces, surfaces, bones, movements), `figures.cyr` (where the bones of a figure are, as an animation says; the card bends it by them), `shelf.cyr` (each shape, picture and surface once, with a number) and `stage.cyr` (tells a `KiranRenderer` in each frame what there is to see). None of it needs a graphics card. `dist/kiran-images.cyr` goes behind it and ranga.cyr: `filters.cyr` (lists of filters; `kiran_images_start` puts a function into the shelf that says which picture an entity with filters shows) and `tones.cyr` (colour grading of a picture in memory, and how bright one is); the settings of a grading are the core's `grading.cyr`, since the renderer is told of them ([ADR 021](../adr/021-how-a-picture-looks.md)). `dist/kiran-rendering.cyr` goes behind it, with soorat-gpu-gltf.cyr in the place of soorat-gltf.cyr: `reflections.cyr` (a table for light from all sides), `soorat.cyr` (the renderer: what it is told, as in 1.1.0) and `card.cyr` (what it has on the graphics card, and a frame). A program that draws has mabda's starter for its beginning ([ADR 020](../adr/020-levels-that-are-seen.md), [guide](../guides/graphics.md)).

`dist/kiran-window.cyr` goes behind takhti.cyr, setu.cyr and cylander.cyr: `window.cyr` takes what happens in a window over into the game ([ADR 038](../adr/038-a-level-that-is-played-in-a-window.md)). `programs/kiran_play.cyr` has it all together.

`dist/kiran-menus.cyr` goes behind kiran-models.cyr, sadish.cyr, rupa.cyr, rekha.cyr, kashi_font_data.cyr, setu.cyr and dhancha.cyr ([ADR 039](../adr/039-menus-and-texts-over-the-picture.md)): `letters.cyr` makes a picture of a text, and `menu_show.cyr` the widgets of the menu that is open, and puts both over the picture. What a menu does is in the core: `values.cyr` and `menus.cyr`.

## Several machines

A game for several machines lists majra-relay.cyr and `dist/kiran-net.cyr`: `net.cyr` (who this machine is, messages, and the lists in which they wait), `net_text.cyr` (messages as JSON, read strictly), `net_sync.cyr` (snapshots, what has changed, smoothing, prediction, clocks), `net_channel.cyr` (messages that arrive in their order, for a game with a connection of its own), `net_wire.cyr` (what packets go through: UDP, or a `KiranWire`), `net_line.cyr` (the connection: who joins, pieces, what is sent again) and `net_share.cyr` (what is the same everywhere: who is shared, who that is on each machine, and whom a player steers). In a step the server first says what is new, then what the game says, then who is gone, and takes what has come last; so a game that reads its messages between two steps has acted on them before the next one tells of it ([ADR 022](../adr/022-several-machines.md), [guide](../guides/multiplayer.md)).

## Scripts

A game with scripts lists kavach-wasm.cyr and `dist/kiran-script.cyr`: `script.cyr` (who has a script, messages, the lists in which they wait, and the limits), `script_answer.cyr` (what a script is told, how its answer is read, and what each command does) and `script_run.cyr` (modules in kavach's sandbox, the threads that wait for them, a frame of all scripts, and `script` in levels). `kiran-script-audio.cyr` and `kiran-script-voice.cyr` join it with sounds and voices. In a frame the answers that are there have their effect, from the first question on up to one that isn't answered yet, then the next questions are asked; what scripts tell each other is for the frame after that ([ADR 023](../adr/023-scripts-that-answer.md), [guide](../guides/scripts.md)).

## Figures that are asked

A game with figures that are asked lists hoosh-client.cyr and `dist/kiran-ai.cyr`: `daimon.cyr` (the addresses, a client that waits for its answers, registering with daimon, and what goes wrong) and `ask.cyr` (who a figure is, questions with a thread each, and answers as events). `kiran-ai-voice.cyr` lets figures say their answers. A question belongs to its thread until it is over, and then to the game; when the game goes first, the thread gives it back ([ADR 024](../adr/024-figures-that-are-asked.md), [guide](../guides/language-models.md)).

## Heat, blows and wings

A game in which things get hot, break or fly lists `dist/kiran-dynamics.cyr`: `dynamics.cyr` (what things are made of, how hot they are, what heat does to them, and the numbers of a wing). On that go ushma.cyr and `kiran-heat.cyr`: `heat.cyr` (heat between two and to the air, exact in time); `kiran-heat-bodies.cyr`: `heat_bodies.cyr` (bodies that touch warm each other); dravya.cyr and `kiran-wear.cyr`: `wear.cyr` (blows, and what they leave); and pavan.cyr and `kiran-wings.cyr`: `wings.cyr` (the force on each wing, and one set of equations for all of a body). The last three go along with each step of physics by `kiran_physics_along` ([ADR 025](../adr/025-heat-blows-and-wings.md), [guide](../guides/dynamics.md)).

## Feelings and drives

A game with people and animals that feel something lists bhava-f64.cyr and `dist/kiran-behavior.cyr`: `behavior.cyr` (who somebody is, how they feel, and both in words) and `cognition.cyr` (how they think, and three laws for how long that takes); jantu.cyr and `kiran-creatures.cyr`: `creatures.cyr` (needs that grow, fear of who comes near, and which drive is the strongest); and mastishk.cyr and `kiran-brain.cyr`: `brain.cyr`, a brain for whoever has one. `kiran-ai-behavior.cyr` joins the first with questions to a language model: `ask_moods.cyr` gives the asker a function that says how a figure is and feels. Needs go by the time of the world, which `world_time.cyr` has in the core ([ADR 026](../adr/026-feelings-and-drives.md), [guide](../guides/behavior.md)).

## What lives and what decays

A game with living things or chemistry lists `dist/kiran-biology.cyr`, which needs no library: `biology.cyr` (plants, germs, legs and cells, as numbers), `germs.cyr` (germs that multiply until there is no more room) and `runners.cyr` (who gets tired, by how far kiran sees them go and climb); vanaspati.cyr and `kiran-plants.cyr` behind it: `plants.cyr` (plants that grow by the light of each day of the year, their entities with them); and `kiran-chemistry.cyr`: `chemistry.cyr` (solutions, rocks and what is radioactive, as numbers), with tanmatra.cyr and `kiran-decays.cyr` behind it: `decays.cyr` (half-lives). Plants, germs and stones ask `world_time.cyr` how much of the world's time has gone by, and which day of the year it is ([ADR 027](../adr/027-what-lives-and-what-decays.md)).

## The sky, weather and chance

A game with a sky lists `dist/kiran-astronomy.cyr`, which needs no library: `astronomy.cyr` (what goes round, and the weather of a place, as numbers); falak.cyr and `kiran-orbits.cyr` behind it: `orbits.cyr` (Kepler's equation, falak's answer brought to every digit); and badal.cyr and `kiran-weather.cyr`: `sky.cyr` (the sun by date, hour and latitude, how bright it is, and how warm the hour and the season are) and `weather.cyr` (climates that go over into each other and fade at their edges, what is felt at a place, and lightning). A run of the weather makes a list of all climates, the widest first, and whoever asks goes through that from the widest to the innermost. What weather does is in bundles of one module each, `weather_heat.cyr`, `weather_wings.cyr`, `weather_bodies.cyr`, `weather_plants.cyr` and `weather_sound.cyr`: each gives a function to the other side that asks for the air at a place. The renderer knows nothing of weather: it asks the core's `KiranSky` for the place of its camera. `kiran-lore.cyr`: `lore.cyr` (cultures and sources of chance, as numbers and texts), with pramana.cyr and `kiran-chance.cyr` behind it: `chance.cyr` (a row of random numbers for each source) ([ADR 028](../adr/028-planets-weather-and-chance.md), [guide](../guides/sky-and-weather.md)).

## Consumers

- **joshua**, the simulation layer, and **salai**, the editor. Both use the Rust crate 1.x until they are ported.
