# Conflicts with 1.1.0

Every place where Rust 1.1.0 gives something else than exact mathematics or its own documentation, with both values. Accuracy wins ([plan](kiran-port-plan.md), §3.4). A row that changes an answer, and not only its digits, needs the maintainer's word
before it is built.

"Exact" is worked out from the same inputs by the [oracle](../guides/oracle.md), by two methods, and rounded to the format that is stored. `scripts/oracle/cross.py` holds every row that can be calculated against the exact value printed here. The values of
1.1.0 were read off the crate itself. An "ulp" is the distance to the next number of the format.

**State**: C1 to C31 are from the plan, C32 to C52 from the sweep of the core (phase 0.4) and C53 to C75 from the sweep of the rest (phase 0.5), C76 and C77 from phase 4.2, C78 and C79 from phase 5.3, C80 from phase 5.5, C81 and C82 from phase 6.1, C83 from phase 6.2, C84 and C85 from phase 6.3, C86 from phase 6.4, C87 to C89 from phase 7.1, C90 and C91 from phase 7.2, C92 from phase 7.3, C93 from phase 7.4, C94 and C95 from phase 8.1, C96 and C97 from phase 8.2, C98 to C100 from phase 9.1, C101 to C103 from phase 9.2, C104 to C106 from phase 9.3, and C107 from phase 10.2, all in December 2026. All of them are accepted.

## A. The answer itself changes

### Accepted

C1, C2, C5 and C83 were accepted with the plan (its decisions D3, D4 and D5, and §4.3), C3 to C12 with the rule that accuracy wins, C32 to C36, C53 to C58, C76 to C82 and C84 to C86 by the maintainer on 2026-12-29, and C87 to C97, C99 to C102 and C104 to C107 by them on 2026-12-30. C98 follows from C55, and C103 from the plan's D8.

| # | Call | Rust 1.1.0 | Exact | Cause |
|---|---|---|---|---|
| **C1** | `FollowController::follow`, smoothing 5, target 1 m away, after 1 s | 0.9957873 at 30 fps<br>0.9945964 at 60 fps<br>0.9938351 at 144 fps | 0.993262 at any rate | `smoothing·dt` in place of `1 − e^(−smoothing·dt)` (D3) |
| | the same, one frame of 0.25 s | 1.0 | 0.7134952 | |
| **C2** | `GameClock`, step 1/60 s, `tick(1.0)`: steps consumed | 59 (`pending_fixed_steps` says 60) | 60 | repeated subtraction (D4) |
| | step 0.1 s, `tick(0.7)` | 7 (pending says 6) | 6 | the f64 0.1 is a little more than 1/10 |
| | step 0.1 s, `tick(1.0)` | 10 | 9 | the same; 10 with D4's rate form |
| **C3** | `RoomAcoustics::from_room`, a 10 × 8 × 3 m concrete room turned by 45° | volume 486.00003 m³<br>RT60 14.598136 s | volume 240 m³<br>RT60 7.208955 s | the volume of the bounding box is used for every room. Exact: the volume the walls enclose |
| **C4** | `AABB::is_visible`, default camera, box from (2.9780054, 3.7024512, 7.4049025) to x = 3.5405025 | culled | visible | f32 rounding at the frustum's edge. 2,207 of 600,000 boxes placed on that edge were culled wrongly. The documentation promises "a visible box is never culled" |
| **C5** | scene file, physics body at `[0.1, 9.81]` | 0.10000000149011612, 9.8100004196167 | 0.1, 9.81 | the f64 position is read through f32 (D5) |
| **C6** | `AnimState`, 1 s blend at 60 fps: the tick on which it ends | 61 | 60 | f32 running sum |
| **C7** | `AnimState`, 0.25 s blend at 0.1 s per tick: time in the new clip when the blend ends | 0.1 | 0.3 | the whole tick is counted, not the part after the blend's end, which is 0.050000004. Since C79 the new clip runs from the beginning of the blend, 0.3 s |
| **C8** | `SoundSource::step_fade`, fade-out at 60 fps: ticks until it stops | 61 for 1 s, 121 for 2 s | 60, 120 | f32 running sum |
| **C9** | `NetInterpolation::advance`, 60 × 1/60 | 0.9999997, not complete | 1, complete | the same |
| **C10** | `FluidEmitter`, 1 particle/s, 60 ticks of 1/60 s | 0 | 1 | the same. 140 of 756 rate, tick and length combinations gave a wrong count |
| | 3 particles/s, 36,000 ticks of 0.02 s | 2160 | 2159 | |
| **C11** | `InterestArea::contains`, radius 1, point (0.6, 0.8, 0) | inside | outside (distance 1.00000002) | f32 squares |
| | radius 1.9e19, point 2e19 away | inside | outside | the squares overflow |
| **C12** | `MaterialBody::aluminum`, Young's modulus | 69 GPa | 68.9 GPa | no source in 1.1.0. 68.9 is the Aluminum Association's value for 6061-T6, as cited by dravya 2.0.1. The other three numbers agree, and so do all four of steel |

In C32 to C36 and C53 to C57 the documentation of 1.1.0 says one thing and the code does another. "Right" is what the port does.

| # | Call | Rust 1.1.0 | Right | Cause |
|---|---|---|---|---|
| **C32** | `World::despawn` of an entity that is despawned already<br>`insert_component` and `set_parent` on one | "entity 0v0 does not exist" (`EntityNotFound`). Once the slot is used again, `despawn` says "has already been despawned" | `EntityDespawned` every time ("this entity is gone already" in the port). `EntityNotFound` is left for an entity that there never was | whether the slot is free is looked at before the generation. `EntityDespawned` is documented as "already despawned (stale handle)" |
| **C33** | `propagate_transforms`, a child whose `Parent` was set by hand and that is not on the parent's `Children` list | no `GlobalTransform` at all, or for ever the last one it had | parent × child, as for every other | documented for "every entity that has a `Transform`". The walk only follows `Children`. The port goes by `Parent`; entities in a circle have no root and still get none. `despawn_recursive` goes by the lists, as in 1.1.0: a child that is on none stays, and hangs on nobody from then on |
| **C34** | `Scheduler`: "late" after "early", and in the same stage "a" after "b" and "b" after "a" | late, early, a, b | early, late, a, b | one circle throws away every constraint of its stage. Documented: "respects before/after ordering constraints". Only those of the circle cannot be respected. Who waits runs as soon as it can, so "late" comes right behind "early"; 1.1.0 would have put it behind "a" and "b" as well |
| **C35** | `AssetRegistry::register` of a file that is not there yet, and written later | never reported by `poll_changes`, and its size stays 0 | reported once it is there | documented: "register an asset and start watching it". A watched file that goes missing and returns is reported already |
| **C36** | `ActionMap::is_action_just_pressed`, a trigger that goes from 0 to 1 and back to 0 within one frame | false. For a key that is pressed and released within one frame it is true | true for both | documented: pressed "when the axis crosses the threshold". Only its values at the end of two frames are compared |
| **C53** | `PhysicsEngine::debug_shapes`, a convex hull | no shape | its outline, as a kind of its own | documented "for all registered colliders". `DebugShapeKind` has no hull, so it is left out in silence |
| **C54** | `debug_shapes`, a ball registered at (3, 4), whose entity has no `PhysicsPosition` | drawn at (0, 0) | drawn at (3, 4) | documented as "world-space position". The body knows where it is, and only the component is asked |
| **C55** | `ReliableChannel`, messages 1, 3, 2 arriving in this order | handed on as 1, 3, 2 | 1, 2, 3 | documented: "guaranteed delivery with ordering". `receive` only tells a repeated message from a new one. The port keeps it as it is, and adds a call that takes a message and hands on those whose turn it is |
| **C56** | `AcousticSource::gain_toward`, a cardioid looking along −z, a listener toward (3, 0, −3)<br>`AcousticPortal`, a normal of length 2 | 1.0, as if it stood in front<br>4 times the energy | 0.8535534, as for (1, 0, −1) of length 1<br>the same as with length 1 | goonj wants directions of length 1. kiran's documentation doesn't say so, and nothing checks it. The port brings both to length 1 |
| **C57** | `PredictionBuffer::new(0)`, after five records | holds 1 | holds 0 | documented "with the given capacity" |
| **C58** | `NavAgent::step`, at (0.6, 0), waypoint (0, 0.8), radius 1 | arrived | on the way (distance 1.00000002) | f32 squares, as in C11 |

C76, C77 and C79 to C81 are what 1.1.0 meant to do, C78, C84 to C87, C89, C90, C92 to C97, C99 to C101, C103 and C106 are what it left undone, in C82 it does something else than its own comment says, C88 is another measure, C91 another meaning, C102 another time, and C104 and C105 follow daimon, which has moved. The maintainer wants something else.

| # | Call | Rust 1.1.0 | Port | Why |
|---|---|---|---|---|
| **C76** | `spawn_scene`, an entity with `position = [0, 0, 0]` whose prefab has `[5, 0, 0]` | at (5, 0, 0) | at (0, 0, 0) | 1.1.0 can't tell 0, 0, 0 from no position, and takes the prefab's. The port knows what the file says; what a prefab says is a default, for what the entity doesn't say itself |
| **C77** | `spawn_scene`, a lamp at `[0, 1, 0]` on a table at `[5, 0, 0]`; the table is moved to (−2, 0, 7) | `Position` (0, 1, 0), and no `Transform`: the lamp is nowhere near the table, and stays where it is | `KiranTransform` (0, 1, 0), seen from the table: the lamp is at (5, 1, 0), and then at (−2, 1, 7) | 1.1.0 gives an entity from a scene a `Position` that knows nothing of its parent. The port has one kind of place, and no `Position` |
| **C78** | `AnimNode::once`, a clip of 0.5 s, 60 ticks of 1/60 s | its time is 0.9999997 and goes on; whoever draws it begins again | 0.5, where it stays, and `kiran_anim_is_over` | nothing reads the mark `looping`. The port stops at the length that the game gives ([ADR 012](../adr/012-animations-that-end-and-begin.md)) |
| **C79** | `AnimState`, a blend of 0.3 s, after 9 ticks of 1/60 s: how far the new animation is | not told, and it begins when the blend is over | 0.15 | the new one runs since its blend began ([ADR 012](../adr/012-animations-that-end-and-begin.md)) |
| **C80** | `kiran check`, a scene with two lamps that have their light and their tag from a prefab | `Lights: 0`, `Tagged: 0` | `Lights: 2`, `Tagged: 2` | only what stands at the entity itself is counted. The port counts what each will have in the world |
| **C81** | `spawn_scene`, a crate with a body at `[0, 1, 0]` on a table at `[5, 0, 0]`, the table with `size = [2, 2, 2]` | the body is at (0, 1), and its box as large as written | at (5, 2), and twice as large | the place of the entity itself is taken for that in the world. A size is new in the port, and the maintainer wants it to count for bodies as well ([ADR 013](../adr/013-bodies-from-a-scene.md)) |
| **C82** | `physics_step` in 2D, a body at (5, 20, −10), or a layer that the game writes into the third number | 0 there after the first step | −10, and the layer | a comment in `physics.rs` says that a game may keep a layer there; the step writes back what a 2D body has, which is 0 |
| **C83** | `physics-3d`, a crate that has tipped onto its back, by 90° around x; then the game moves it by 1 m | it stands upright again, and its spin around x and y is gone | it lies on its back, 1 m farther | impetus gave out one angle, that around z, and took one. Documented as a limitation. The port keeps the whole turn, as a quaternion |
| **C84** | a `FluidEmitter` of 60 particles/s on an entity at (0.5, 0.9), and `step_fluid_system` for a second | no particle; `particles_to_emit` says how many a game has to make | 60, from (0.5, 0.9) and the way the entity is turned | nothing joins the emitter to the simulation. The maintainer wants it joined ([ADR 014](../adr/014-taps-and-things-that-float.md)) |
| **C85** | a `FluidBody` half as heavy as water, with a rigid body, in a pool | it falls to the bottom; `compute_buoyancy` says how strongly it would be lifted | it floats, half under water, and makes waves | the same |
| **C86** | two `NavAgent`s with a path to where the other one is, for as long as that takes | both stand where they are; `step` says which way they should go | both are there, and have passed each other | nothing moves an agent. The maintainer wants them to walk, and to step aside ([ADR 015](../adr/015-people-who-walk.md)) |
| **C87** | a `SoundSource` that is `playing`, a second long, after two seconds<br>an `EnvironmentSound` or a `MechanicalSound` | nothing is heard, and `playing` is still true: `AudioEngine::advance` only moves the clock | it was heard, and `playing` is false<br>rain, thunder and engines are heard | nothing makes a sound of them. The maintainer wants kiran to make the finished one ([ADR 016](../adr/016-sound-that-is-finished.md)) |
| **C88** | how far to the side a sound is, 5 m to the right and 5 m ahead, with a largest distance of 50 m | `spatial_pan` 0.1, nearly in the middle | 0.3827 of it on the left and 0.9239 on the right, as for anything at 45° | metres to the side in shares of the largest distance, so that a sound with a long reach is always in the middle. The maintainer wants the direction to count. `kiran_audio_pan` still gives 1.1.0's number |
| **C89** | a sound of a scene with `looping = true`, once the scene is spawned | silent until the game plays it | plays | `playing` is false for every sound from a scene. The maintainer wants those that loop to begin by themselves |
| **C90** | a sound behind a `WallTransmission`, in a world with a `RoomAcoustics`, an `AcousticPortal`, or going past at 30 m/s | nothing of that is heard: each is a number that a game can ask for | muffled, with an echo, through the opening, and 10 % higher as it comes | nothing brings the numbers together with the sound. The maintainer wants them to be heard by themselves ([ADR 017](../adr/017-rooms-that-are-heard.md)) |
| **C91** | `AcousticSource::front` of an entity that has turned by 90° | documented as "world space": it stays, until the game writes another one | it turns with the entity | somebody who turns speaks to somebody else. For an entity that isn't turned both are the same |
| **C92** | `VoiceSource::speaking` after `process_speech_requests` with "Halt!", a second later; `CreatureVoiceSource::vocalizing` the same | `true`, for good: nothing takes it back, and nothing is heard | `false`: it was said in 0.6 seconds, and heard from where the figure is | 1.1.0 hands the texts to the game and re-exports the libraries that could say them. The maintainer wants them to be heard ([ADR 018](../adr/018-figures-that-speak.md)). Without `kiran_voices_start` it is as in 1.1.0 |
| **C93** | `MediaSource` with a film of 1.5 seconds, set to `Playing`, two seconds later | `Playing` at second 0, for good: nothing plays it, and nothing is heard | `Finished` at second 1.5: its sound was heard from where the entity is | 1.1.0 only has the component. The maintainer wants its time to go on and its sound to be heard, and the pictures to wait for tarang ([ADR 019](../adr/019-films-without-pictures.md)). Without `kiran_media_start` it is as in 1.1.0 |
| **C94** | `SooratRenderer` between `begin_frame` and `end_frame`, told of a mesh and a sprite | they are in a list, and nothing is drawn: `end_frame` counts the frame | a picture of them, with light and shadow, once the renderer has a graphics card; and `kiran_stage_draw` tells it of all that is visible in a world | nothing in 1.1.0 says what a mesh's number stands for, nor draws. The maintainer wants one call that draws a level ([ADR 020](../adr/020-levels-that-are-seen.md)). Without a card it is as in 1.1.0 |
| **C95** | an entity of a scene with `light_intensity = 0.8`, and a scene without any light | a number that nobody looks at | a white lamp where the entity is; and soft daylight from above | the scene format says how bright, and not what. The maintainer has settled it ([ADR 020](../adr/020-levels-that-are-seen.md)) |
| **C96** | `ColorGrading` with an exposure of 1, as a resource or on a camera, as its comment says | the frame is as before: nothing looks at it | twice the light on the screen | 1.1.0 only applies it to pixels in memory, by hand. The maintainer wants the exposure to be seen, and the rest once soorat could, which was the same day ([ADR 021](../adr/021-how-a-picture-looks.md)). By hand it is as in 1.1.0 |
| **C97** | `TextureProcessor` with `Invert` on an entity with a red texture | red: nothing looks at it, though its comment says that the texture is processed when it is loaded | cyan | the same: it only works by hand. The maintainer wants it to work by itself ([ADR 021](../adr/021-how-a-picture-looks.md)) |
| **C98** | `ReliableChannel::send`: one message that need not arrive, then one that has to | numbers 1 and 2 | 1 and 1: each kind counts by itself | the other side can't tell a message that has to arrive and is late from one that was lost and need not come, so it can't hand them on in their order, as documented (C55) |
| **C99** | `StateSnapshot`, `StateDelta` as JSON | an entity has a place and an owner; nothing says who is gone | it has a `rotation` as well, and a delta says who is `removed`. A message of 1.1.0 is refused, as a field is missing | the maintainer wants turns and who goes to be the same everywhere ([ADR 022](../adr/022-several-machines.md)). `apply_delta` lets those go |
| **C100** | `NetState::send`, and another machine | the message is in a list, and nothing takes it out; the relay tells it to listeners in the same program | once `kiran_net_listen` and `kiran_net_connect` were called it arrives there, and what is shared keeps in step | 1.1.0 has the parts, and no connection. The maintainer wants one ([ADR 022](../adr/022-several-machines.md)). Without those two calls it is as in 1.1.0 |
| **C101** | `run_scripts`, a module that writes `open`, and a message `use` for its entity | the module isn't told anything; `open` is on the program's output, and the state stays | it is told the message, its state and its entity; the state is `open`. A table in its place is an answer with a state, messages and commands, and one that isn't right, or no UTF-8, has no effect | the maintainer wants scripts that are told something and answer ([ADR 023](../adr/023-scripts-that-answer.md)). Without a module the payload is the new state, as in 1.1.0 |
| **C102** | `run_scripts`, when a module runs | the frame waits for it | the game goes on, and the answer has its effect some frames later. After `kiran_scripts_wait` it is as in 1.1.0 | each takes 6 ms now, of a frame's 16.7. The maintainer wants it so ([ADR 023](../adr/023-scripts-that-answer.md)) |
| **C103** | `ScriptConfig::max_memory` of 16 MB, a module that wants 32 | it gets them: nothing looks at the limit | it is stopped, and changes nothing | 1.1.0's own comment says that it is a limit; kavach has one now |
| **C104** | `DaimonClient::register`, and daimon 2.6 | `POST /v1/agents/register` with capabilities and a version, and an id that is a text: 404 | `POST /v1/agents` with the name and a type, and an id that is a number: 1 | daimon has moved, and the maintainer wants it spoken to as it is ([ADR 024](../adr/024-figures-that-are-asked.md)). An id can't lead out of its address any more, as 1.1.0 had to look out for |
| **C105** | `DaimonClient::heartbeat` after a restart of daimon | `POST /v1/agents/…/heartbeat`, which there isn't any more: it fails each time, and the game has to know why | it asks daimon whether it knows the program by its number and its name, and registers again if not | the same |
| **C106** | a guard in a world is asked something | the game waits for a future, and builds the rest | `kiran_ask` comes back at once, and a `KiranAnswer` comes some seconds later. An answer has two minutes, and hoosh can want a token | 1.1.0 has only the call. The maintainer wants figures that answer ([ADR 024](../adr/024-figures-that-are-asked.md)) |
| **C107** | `Personality::compose_prompt` for somebody with a joy of -0.8 | `Current mood: Joy (intensity: 0.80)` | `Current mood: melancholy (intensity: 0.80)`, and how somebody in that mood talks | 1.1.0 names the strongest feeling and drops its sign. The maintainer wants bhava's names of moods and its sentences ([ADR 026](../adr/026-feelings-and-drives.md)) |
| **C108** | an oak of 5 m, a year of the world later | 5 m, and shown as large as before | 5.4 m, and as much larger; in winter it hardly grows | 1.1.0 has the number and nothing that moves it. The maintainer wants plants that grow ([ADR 027](../adr/027-what-lives-and-what-decays.md)) |
| **C109** | `Microbe::new("E. coli", 1000.0, 1e9)` with a growth rate of 0.5 an hour, a day later | 1,000 | 139,973,563 | the same: germs multiply until there is no more room |
| **C110** | `RadioactiveSource` of cobalt 60 with 1,000,000 decays a second, 5.27 years later | 1,000,000 | 500,000 | the same: half of it in each half-life |
| **C111** | `Physiology::new(70.0)` for somebody who sprints at 7 m/s for half a minute | a `fatigue` of 0 | 0.61, and half of that after half a minute of rest | the same: who runs gets tired, by speed, weight and climbs |
| **C112** | `CelestialBody::circular("Moon", 7.342e22, 3.844e8)` on an earth of 5.9722e24 kg, ten days later | a `true_anomaly` of 0 | 2.302830, more than a third of the way round, and its entity is there | the maintainer decided (2026-12-30) that planets go round: by Kepler's laws, in the time that their masses or the game say |
| **C113** | `WeatherZone::standard().with_temperature(281.15)` at three in the afternoon of the first day of spring, at 45° north | 281.15 K for ever, and nobody feels it | 286.08 K, and 277 at three in the morning; what is hot cools by it, and its wind and its rain act | the maintainer decided (2026-12-30) that weather is felt and heard |
| **C114** | `StochasticSource::poisson(3.0)` | a `last_sample` of 0 for ever | a number for each draw, 3 on average | the maintainer decided (2026-12-30) that chance draws numbers |
| **C115** | `GameClock`, step 1/60 s, a frame of 8 hours: steps consumed | 1,728,000 | 15, a quarter of a second; all of them after `kiran_clock_set_most(clock, F64_INFINITY)` | the maintainer decided (2026-12-31, 2.0.1) that a game doesn't catch up a long frame |
| **C116** | `SceneReloader::poll_and_reload`, after the light of a lamp was changed in the file; the game had moved the guard from 1 to 20 and taken a coin away | another guard, at 1, and the coin is there again | the same guard, at 20, and no coin; the lamp has its new light | the maintainer decided (2026-12-31, 2.0.2) that only what the file says differently changes ([ADR 029](../adr/029-a-level-that-changes-while-it-runs.md)) |
| **C117** | the same, and `apply_scene_diff`, for what the game has hung on an entity that goes | it stays, without a parent | it goes along | the maintainer decided (2026-12-31, 2.0.2) |
| **C118** | `validate_scene` of an entity with `positoin = [0, 1, 0]` | no mistake; it stands at (0, 0, 0) | "there is no such word: positoin (position?)"; it stands there as well | the maintainer decided (2026-12-31, 2.0.2) that an unknown word is a mistake, unless it begins with an underscore |

## B. The same answer with fewer wrong digits

| # | Call | Rust 1.1.0 | Exact | ulp |
|---|---|---|---|---|
| C13 | `AnimState::time` after 1 h at 60 fps | 3597.2068 | 3600.0002 | 11,442 |
| | after 4 h | 14355.02 | 14400.001 | 46,061 |
| | 60 ticks from 524,288 s (6 days) | 524288.0: it stands still | 524289.0 | 16 |
| C14 | `GameClock::elapsed`, 1 h at 144 fps | 3599.999999964119 | 3600.0 | 78,903 |
| C15 | `FlyController::fly`, speed 10, yaw 0.7, pitch 0.4, 6,000 ticks of 1/60 s forward, x | 593.3808 | 593.36383 | 278 |
| C16 | `OrbitController::apply`, distance 50, yaw 2, pitch −1.4, target (−7, 49, 3.5), y | −0.27248764 | −0.2724863 | 45 |
| C17 | `propagate_transforms`, 64 levels, each turned by (0.1, 0.2, 0.3, 0.92736185) and moved by (0.1, 1.7, −0.3), worst matrix element | 0.017579243 | 0.017578648 | 319 |
| | its x position | 10.088749 | 10.088756 | 7 |
| C18 | `Camera::view_matrix`, from (3, 7, −2) to (0.1, 0.2, 0.3), worst element | −0.19053471 | −0.19053467 | 2.9 |
| C19 | `ClockSync`, offset after one sample: sent 0.1, server 500.3, received 40.7 ms after 1.7e12 | 479.900146484375 | 479.9000244140625 | — |
| C20 | `AudioEngine::spatial_gain(99.9, 100)` | 0.0009999871 | 0.0009999848 | 20 |
| C21 | `NetInterpolation::current`, 16777216 → 1 at 0.3 | 11744052 | 11744051 | 1 |
| C22 | `ThermalBody::apply_heat`, 1,000 × 0.7 J on 0.3 kg with 4186 J/(kg·K) at 293.15 K | 293.70741360091586 | 293.7074136008918 | 423 |
| C23 | `AcousticsEngine::atmospheric_absorption_at`, 1 kHz, 50 %, 20 °C | 0.0046647293 | 0.0046647317 | 5 |
| C24 | `SimdVec::sum` of 1e8, 1, −1e8, 1 | 1 | 2 | — |
| C25 | scene file, scale `1.0000000596046447753906250000001` | 1.0 | 1.0000001 | rounded twice |
| C37 | `OrbitController::rotate`, 600 × 0.01 rad, yaw | 6.0000424 | 6.0 | 89 |
| C38 | `OrbitController::zoom`, from 50, 400 × 0.1 | 10.000191 | 9.999999 | 201 |
| C39 | `FlyController::rotate`, 1,000 × 0.001 rad, pitch | 0.9999907 | 1.0 | 78 |
| C40 | `InputState::mouse_delta`, 0.1 → 1000.3 → 0.4 | 0.2999999999999545 | 0.30000000000000004 | 820 |
| C41 | `InputState::scroll_delta`, 0.1, 0.2, −0.3 | 5.551115123125783e-17 | 2.7755575615628914e-17 | cancelled |
| C42 | `Transform::matrix`, turned by 90° about z (0, 0, 0.70710677, 0.70710677), first element | 5.9604645e-8 | 3.4228542e-8 | cancelled |
| C43 | `Camera::projection_matrix`, 1 rad, 1.25, 0.1 to 100, first element | 1.46439 | 1.4643902 | 1.2 |
| C44 | `OrthoCamera::projection_matrix`, −16 to 10, −9 to 5, 0.1 to 10, x of the move | 0.23076925 | 0.23076923 | 1.1 |
| C45 | `FlyController::forward`, yaw −2.5, pitch −1, z | −0.4328597 | −0.43285975 | 1.8 |
| C46 | `FrameProfiler::system_averages`, once 1,000,004 ns and then 1,000 × 1,000,000 ns | 1,000,004 ns: it stands still | 1,000,000 ns | 4 ns |
| C47 | `FrameProfiler::slow_frame_percentage`, 209 of 354 | 59.03954802259888 | 59.03954802259887 | 1.3 |
| C48 | `FrameProfiler::overlay_text`, 68.0645 ms | 68.064 | 68.065 | a tie |
| | the same, 273 slow frames of 400 (68.25 %) | 68.2 % | 68.3 % | a tie |
| C59 | `AcousticsEngine::doppler_at_temp`, 100 Hz, −30 and 10 m/s, 30 °C | 112.520355 | 112.52035 | 1.3 |
| C60 | `AcousticsEngine::distance_attenuation`, 0.1 W at 51 m | 3.059495e-6 | 3.0594954e-6 | 1.6 |
| C61 | `RoomAcoustics`, RT60 of 48 m³ and 17 m² | 0.4545882 | 0.45458823 | 1.03 |
| C62 | `AcousticSource::gain_toward`, a cardioid from behind, (0.28, 0, 0.96) | 0.02000001 | 0.020000001 | 5 |
| C63 | `WallTransmission::loss_db`, 10 kg/m² at 4 kHz | 28.18449 | 28.184488 | 1.5 |
| | `coefficient`, 150 mm of concrete at 250 Hz | 8.173066e-5 | 8.173056e-5 | 13 |
| C64 | `AcousticPortal::energy_transfer`, from (−5, 0, 2) through 1 × 2 m at the origin to (3, 0, 3), 250 Hz | 1.01541744e-4 | 1.015417e-4 | 5.5 |
| C65 | `ReverbProcessor::for_room`, 41 × 56.5 × 28 m at 44,100 Hz, the sixth delay line | 10,851 samples | 10,850 | 1 sample |
| C66 | `SoundSource::step_fade`, 9 × 0.1 of 1 s | 0.09999993 | 0.09999999 | 8 |
| C67 | `FrameHistogram::average_luminance`, 70 % at level 35 and 30 % at 110 | 0.2254901960784314 | 0.22549019607843135 | 1.5 |
| C68 | `NavAgent::step`, toward (8, 11) at 3 m/s, x | 1.7645149 | 1.764515 | 1.4 |
| C69 | `Personality::stimulate`, 7 × 0.1 and then 7 × −0.1 | 1.4901161e-8 | 0 | cancelled |
| C70 | `decay_all_moods`, 600 frames of 0.02 | 5.440646e-6 | 5.440584e-6 | 136 |
| C71 | `FluidBody::compute_buoyancy`, 0.7 m³, half under water | 3433.5002 | 3433.5 | 1.2 |
| C72 | `PlantState::total_mass`, 0.2, 0.4 and 0.3 kg | 0.9000000000000001 | 0.9 | 1 |
| C73 | `debug_shapes`, body at x = 1 turned by 3 rad, collider 1 m off, x | 0.010007503399554585 | 0.010007503399554543 | 24 |

C21, C25 and C48 are within the limit: 1.1.0's value is one of the two neighbours, or as near as the other one. They are here because 1.1.0 rounds twice, and so the same half goes up in one case and down in the next: of 20,000 ties in the overlay 9,995
went up. The port rounds once, and a tie away from zero, as `ColorGrading` does.

C59 to C65 are goonj's functions, and C68 is raasta's. Their Cyrius versions, which the port calls, work in f64. They were held against the oracle as well, with one rounding to f32 at the end: goonj 2.4.0 was wrong in none of 4,520 calls, and raasta 2.1.0 in none of
3,004. C69 and C70 are bhava's, and bhava 3.2.0 still keeps a mood in f32 ([plan](kiran-port-plan.md), §9, L15). One decay is within the limit, in all of 20,000; it is the mood that is kept from frame to frame that drifts.

## C. Lost to overflow or underflow, although the result fits

| # | Call | Rust 1.1.0 | Exact |
|---|---|---|---|
| C26 | `AABB::center` of 3e38 and 3.2e38 | ∞ | 3.1e38 |
| C27 | `NetInterpolation::current`, −3e38 → 3e38 at 0.5 | ∞ | 0 |
| C28 | `PredictionBuffer::check_prediction`, (3e19, 4e19, 0) apart | ∞ | 5e19 |
| | (3e-23, 4e-23, 0) apart | 5.293956e-23 | 5e-23 |
| C29 | `FluidBody::compute_buoyancy`, 1e30 m³, 1e10 kg/m³, 1e-5 m/s² | NaN, ∞, NaN | 0, 1e35, 0 |
| C49 | `Camera::view_matrix`, target 2e19 away along x, or 2e-23 | looks along −z | looks along x |
| | `up` of length 2e19 | some other direction is taken for up | up |
| C50 | `AABB::is_visible`, a box beyond the right plane where x and w pass 3.4e38 | visible | culled |
| C51 | `SimdVec::sum` of 3e38, 3e38, −3e38 | ∞ | 3e38 |
| | `SimdVec::dot`, 1e30·1e30 − 1e30·1e30 | NaN | 0 |
| C52 | `FlyController::fly`, speed 1e30, forward 1e10, 1e-10 s | ∞ | 1e30 |
| | `propagate_transforms`, scales 1e30, 1e30 and 1e-30 | ∞ | 1e30 |
| C74 | `SoundSource::step_fade`, a fade in of 1e-39 s, after a frame of 1 s | still silent | at full volume |
| C75 | `NavAgent::step`, a waypoint 2e19 away | stands still | walks at full speed |

`view_matrix` loses the direction from 2^64 (1.8e19) up and from 2^-75 (2.6e-23) down, because the square of the length does not fit into an f32.

## D. Read in the code, not run

The profiler takes its times from the system clock.

| # | Call | Rust 1.1.0 | Exact |
|---|---|---|---|
| C30 | `FrameProfiler::average_fps`, frames of 16,666,666 and 16,666,667 ns | 60.0000024 | 60.0000006 |
| C31 | its default limit, documented as "60fps threshold" | 16.67 ms | 16.6666… ms (1000/60) |

A threshold that is no number falls back to "16.67 ms". That is documented as it is, and stays.

## How often

500 random calls for each function, with inputs as a game has them. "Wrong" is more than 1 ulp off, or another decision.

| Function | Wrong | Worst, ulp |
|---|---|---|
| `Camera::view_matrix` | 359 | 220 |
| `Camera::projection_matrix` | 102 | 1.8 |
| `Camera::view_projection` | 440 | 266 |
| `OrthoCamera::projection_matrix` | 253 | 2.4 |
| `OrbitController::rotate`, up to 59 turns | 333 | 779 |
| `OrbitController::zoom`, up to 59 steps | 183 | 17 |
| `OrbitController::apply` | 181 | 263 |
| `FlyController::rotate`, up to 59 turns | 347 | 312 |
| `FlyController::forward`, `right` | 32 | 1.5 |
| `FlyController::fly`, up to 49 frames | 486 | 4,993 |
| `Transform::matrix` | 421 | 628 |
| `propagate_transforms`, up to 8 levels | 492 | 3,522 |
| `InputState::mouse_delta`, up to 10 moves | 163 | 384 |
| `InputState::scroll_delta`, up to 11 moves | 79 | 40 |
| `GameClock`, up to 89 frames | 209, 6 of them another number of steps | 78,903 after an hour (C14) |
| `AnimState::tick`, up to 89 frames | 385, 5 of them another tick for the end of a blend | — (C7) |
| `SimdVec::sum`, `dot` | 137, 92 | 135 and more |
| `FrameProfiler::system_averages` | 77 | 2 ns |
| `FrameProfiler::slow_frame_percentage` | 4 | 1.1 |

| `doppler_at_temp` | 86 | 2.4 |
| `distance_attenuation` | 26 | 1.6 |
| `RoomAcoustics`, RT60 | 4 | 1.2 |
| `atmospheric_absorption_at` | 461 | 58 |
| `gain_toward` | 29 | 36 |
| `WallTransmission` | 436 | 34 |
| `AcousticPortal::energy_transfer` | 468 | 1,698 |
| `ReverbProcessor::for_room` | 4 | 1 sample |
| `SoundSource::step_fade` | 41 | 33 |
| `AudioEngine::spatial_gain` | 33 | 451 |
| `NetInterpolation` | 80 | 274 |
| `InterestArea::contains` | 14, all another decision | — |
| `PredictionBuffer::check_prediction` | 123, 3 of them another decision | ∞ for 113 |
| `ClockSync` | 453 | — (C19) |
| `FluidEmitter`, up to 89 frames | 1, another number of particles | — |
| `FluidBody::compute_buoyancy` | 167 | ∞ or NaN for 53 |
| `ThermalBody::apply_heat`, up to 59 times | 244 | 9 |
| `PlantState::total_mass` | 7 | 1 |
| `debug_shapes`, where a collider is | 20 | 19 |
| `FrameHistogram::average_luminance` | 94 of 300 | 7 |
| `NavAgent::step`, the velocity | 103 | 2.1 |
| `Personality::stimulate`, up to 29 times | 132 | 496 |
| `decay_all_moods`, up to 599 frames | 480 | 261 |
| `emotional_intensity` | 7 | 1.2 |

For `contains`, `check_prediction` and `compute_buoyancy` a third of the calls had numbers of any size. That is where most of their errors lie.

A whole matrix counts as one call, and the worst values are elements that nearly cancel. `FollowController::follow` is not in the table, because D3 changes its formula.

## Looked at, no conflict

- `archetype`, `asset`, `gizmos`, `job`, `reload`, `state`, `ai`, `astronomy`, `chemistry`, `lore`, `media`, `script` and `voice` calculate nothing that is rounded. Where their documentation and their code part, there is a row above
- `AABB::from_center`, `center`, `contains_point`, `intersects`. `is_visible` in 500 random cameras; its errors lie on the edge (C4)
- Numbers in scene files that are kept as f64, and every position that `save_scene` writes, which `load_scene` reads back to the bit
- The exposure table of `ColorGrading` (all 256,256 combinations of −5 to 5 stops and 256 levels), the two luminance limits, `speed_of_sound`, `spatial_pan`, the volume of a mix bus, `position_secs`, `PlantState::mature`, and the standard atmosphere's 288.15 K and 101,325 Pa
- `near` equal to `far`, or a box of no width in `OrthoCamera`: there is no right value. 1.1.0 gives ∞ or NaN
- An entity that loses its `Transform` keeps its last `GlobalTransform`. Nothing is documented against it
- A waypoint nearer than 2^-23 (1.2e-7) with a smaller arrival radius: raasta documents it as reached and gives no velocity, in Rust and in Cyrius. In 1.1.0 the agent then stands there and never arrives. The port counts it as reached
- `SimdVec::new().sum()` is −0.0 in 1.1.0, and 0.0 in the port. The two are equal

**Orders that 1.1.0 leaves to chance.** They come from hash maps: `AssetRegistry::assets_of_type` gave 43 different orders in 50 runs, and `AssetRegistry::poll_changes`, `FileWatcher::poll_changes` and `SceneReloader::poll_and_reload` go through the
same kind of map. The last decides which indices new entities get. The port takes the order of registration ([ADR 007](../adr/007-component-ids-and-order.md)).

`PhysicsEngine::debug_shapes` gave 40 different orders in 50 runs, and `physics_step` goes through its bodies in such an order.

**Left to the libraries.** Where kiran only passes a call on, the library decides, and the check is that both give the same bits: the steps of impetus and pravash, `ranga`'s filters, the samples of goonj's reverberation, hoosh and kavach (the plan, §3.2 and M10).

## Repeat it

`scripts/oracle/sweep.py PROGRAM` sends calls to a program and holds its answers against the oracle. For these sweeps the program was a small one around the frozen crate, built outside `rust-old/` and not kept, as no Rust goes into the tooling. From M1 on it is the
port's own.
