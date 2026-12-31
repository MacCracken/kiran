# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]

The port to Cyrius, which becomes 2.0.0 ([port plan](docs/development/kiran-port-plan.md)).

### Added
- **tests** — `scripts/fuzz_more.py` lets the fuzzers begin with other numbers than their own
- **port** — phase 0.1: `cyrius.cyml` on cyrius 6.7.24 with hisab 3.6.0, a program that says where the port stands, a first suite, and CI on x86_64, aarch64 and Windows
- **port** — phase 0.2: the seven probes ([answers](docs/development/probes.md)), a suite on callbacks, trait objects and closures, and tools to run a probe on three targets and to measure which features fit together
- **port** — phase 0.3: the [oracle](docs/guides/oracle.md), which says what 51 functions have to give. Each is worked out by two methods, in exact fractions and with MPFR, and CI holds them against each other
- **port** — phase 0.4: the core of 1.1.0 held against the oracle, and the [register of conflicts](docs/development/conflicts.md) with 21 new rows
- **port** — phase 0.5: the same for physics, sound, network, colour and the sciences, with 23 new rows. goonj 2.4.0 and raasta 2.1.0 are right in all that the port asks of them
- **port** — phase 0.6: the [ledger](docs/development/ledger.md) of all tests and public items of 1.1.0, and `scripts/gates.sh` with every check, which CI runs. 30 planted faults show that each check can fail
- **core** — phase 1.1: `kiran_error_text` and the codes `KIRAN_ERR_*`. The texts name what is wrong, in kiran's own words and no longer 1.1.0's: `there is no such entity: 3v1` ([ADR 009](docs/adr/009-errors-with-their-text-inside.md)); logging under `-D KIRAN_LOGGING`; the bundle `dist/kiran.cyr`
- **core** — phase 1.2: exact sums of f32s, of their products and of f64s ([ADR 008](docs/adr/008-exact-running-sums.md)), triple-double arithmetic, and `tests/answers.cyr`, by which the oracle judges the port on every target
- **scene** — scene files in **CYML and TOML**, loaded into one record and written as either, with nothing lost between the two: `kiran_scene_load`, `kiran_scene_write`, `kiran_scene_free` ([ADR 010](docs/adr/010-scenes-in-cyml-and-toml.md)). CYML is a list of entries with a text for each; TOML has 1.1.0's layout. bayan reads both, and a mistake is told with its line
- **core** — JSON for messages and components is what the compiler generates ([ADR 011](docs/adr/011-json-by-the-compiler.md)); `KiranMaterial` is the first type that has it
- **world** — phase 2.1: entities, and components that are found by their type: `kiran_spawn`, `kiran_set(world, e, &health, err)`, `kiran_get<Health>(world, e)`, `kiran_query<Health>`, and `kiran_mark_changed<Health>` ([ADR 007](docs/adr/007-component-ids-and-order.md)). The address of a component stays good for as long as it is there. An id that is kept after its entity is gone never means another one, and who is gone is told from who never was (C32)
- **world** — phase 2.2: resources, events, bundles and commands, each by its type: `kiran_set_resource`, `kiran_resource<Gravity>`, `kiran_publish` and `kiran_drain<Hit>`, `kiran_bundle_with`, `kiran_commands_spawn` and `kiran_commands_apply`. A bundle is given whole or not at all, and so is each command
- **world** — phase 2.3: systems, as a function (`kiran_scheduler_add_fn`) or a type that says what it does (`KiranSystem`), in four stages, with `kiran_scheduler_after` and `kiran_scheduler_before`; states such as a menu (`KiranState`, `kiran_states_go`); and `KiranArchetypes`, which keeps entities with the same types together. One circle of systems no longer costs the others their order (C34). A system or a state can fail: it is told by its name, and the others still run
- **world** — phase 2.4: `KiranClock`, which adds up the time of a game without any error: `kiran_clock_tick`, `kiran_clock_consume`, `kiran_clock_pending`, and a step as a length (`kiran_clock_set_timestep`) or as a rate in whole numbers (`kiran_clock_set_rate`). A second at once is 60 steps and no longer 59 (C2), and an hour at 144 frames a second is 3600 s (C14)
- **core** — phase 3.1: `KiranFloats`, a growing list of f32s that is moved, scaled and added to by whole blocks, with sums and dot products to the nearest f32 (C24, C51); `KiranPoints2` and `KiranPoints3`, a list for each axis; and `KiranPool`, which hands out objects that were given back, by their type
- **core** — phase 3.2: `KiranJobs`, threads for work that is spread over the processor's cores: `kiran_jobs_scope` does many jobs and waits for them, `kiran_jobs_submit` lets one be done some time, and `kiran_cores` says how many cores there are. What comes out is the same for any number of threads. A job can fail, and the one with the smallest number is told
- **scene** — phase 4.1: `KiranTransform` and `KiranGlobalTransform`, on hisab's `HVec3f`, `HQuatf` and `HMat4f`: `kiran_transform_matrix`, and `kiran_propagate_transforms` for all of a world. Each element is the f32 nearest to the exact one, also after a chain of 64 (C17) and where parts cancel out (C42). Entities that hang on others: `kiran_set_parent`, `kiran_remove_parent` and `kiran_despawn_tree`. A child whose parent was written by hand is moved along (C33)
- **scene** — phase 4.2: a scene from its file into a world: `kiran_scene_load_file` and `kiran_scene_spawn`, below another entity if need be, whole or not at all. An entity gets a `KiranName`, a `KiranTransform`, and a `KiranLight`, `KiranTags`, a `KiranMaterial` and a `KiranNote` (its text in CYML) if it or its prefab has one. `kiran_scene_check` lists the mistakes that spawning passes over, each with the way to its entity: `entity 'table/lamp': there is no such prefab: lmap`. Sounds and bodies go to whoever asks for them by `kiran_scene_handle`
- **scene** — phase 4.3: `kiran_scene_save` writes entities of a world as a scene, in CYML or TOML. An entity keeps the id and the digits that it had in its file. `kiran_scene_update` brings a scene that has changed into a world where the earlier version is: who is still in it stays who they are, by their id or their name, others come and go, and without memory nothing has changed. A handler is told what of a sound or a body is another now
- **scene** — `turn` and `size` in scene files, for entities and prefabs: `turn = [0, 0, 1, 60]` is an axis and degrees ([ADR 010](docs/adr/010-scenes-in-cyml-and-toml.md)). `kiran_turn_set` and `kiran_turn_get` do the same for a quaternion, to the nearest f32 and back to the last bit
- **reload** — `KiranSceneReloader` loads a scene again when its file changes, and leaves all as it is when the file is broken, with the line of the mistake; `KiranShaderReloader` tells the world of shaders that have changed; `KiranWatcher` does it for any file
- **input** — phase 5.1: `KiranInput`, which takes note of keys, the mouse, a gamepad, touches and text (`kiran_input_process(input, KiranKeyPressed(KIRAN_KEY_W), err)`) and says what is held, what was just pressed and how far things have moved. A key has the number that keyboards give it, its HID usage, so what cylander, bhumi or setu send goes in as it is. The mouse's way is rounded once, whatever way it took (C40), and the wheel is added up without any error (C41)
- **input** — `KiranActions`: what the player wants to do, "jump", and the keys, buttons and sticks for it, with their JSON for keys that the player has chosen. A trigger that is pulled and let go within one frame counts as a key does (C36)
- **render** — phase 5.2: `KiranCamera` with `kiran_camera_view`, `kiran_camera_projection` and both in one, `kiran_camera_view_projection`, and `KiranOrthoCamera` for flat games. Each element is one of the two f32s around the exact one, however far away the camera is and whatever cancels out (C18, C43, C44, C49)
- **render** — `KiranFrustum` says which boxes a camera sees: `kiran_frustum_of_camera` once in a frame, then `kiran_frustum_sees` for each `KiranBox`. It goes by the camera itself and not by its rounded matrix, so that a box at the very edge is never left out (C4). `kiran_frustum_of_matrix` and `kiran_box_is_visible` do the same for any matrix (C50)
- **render** — what moves a camera: `KiranOrbit`, `KiranFly` and `KiranFollow`. They add up without any error, so that after hours of small steps the camera is where it should be, at any frame rate (C15, C16, C37 to C39, C45, C52). `KiranFollow` catches up by the exact exponential (C1). A game can write other numbers there at any time, and they go on from those
- **render** — `KiranDraw`, a picture, a mesh, a colour or a camera, as a value; `KiranRenderer`, what a type says to be a renderer; and `KiranNullRenderer`, which draws nothing and remembers what it was told. `KiranSprite`, `KiranMesh` and `KiranRenderConfig` have 1.1.0's JSON
- **animation** — phase 5.3: `KiranAnimState`, which animation somebody plays and how one goes over into the next: `kiran_anim_add`, `kiran_anim_connect`, `kiran_anim_set` for what starts a transition, `kiran_anim_tick` once in a frame, and `kiran_anim_playback` for the clips to show, each with its second and how much of it. Times and blends are added up without any error (C6, C7, C13). It has 1.1.0's JSON, which may be shorter now: the animations are enough
- **animation** — an animation that plays once stops at its end: `kiran_anim_add_once` takes its length, and `kiran_anim_is_over` says when it is there (C78, [ADR 012](docs/adr/012-animations-that-end-and-begin.md))
- **gizmos** — `KiranGizmos`: lines, boxes, balls, rays and points that show what a game knows, for one frame. A resource of the world, so that every system can draw
- **program** — phase 5.5: `kiran run` loads a scene, puts it into a world and says what is there; `kiran check` looks for its mistakes. Both read CYML and TOML. The exit code is 1 for a scene that can't be loaded or, with `check`, has mistakes, and 2 for a wrong command line. An error says what is wrong and where: `kiran: levels/one.cyml: line 3: ...`
- **physics** — phase 6.1: `dist/kiran-physics.cyr`, bodies in 2D on impetus 2.1.0. An entity has a `KiranBody`, a `KiranCollider`, a `KiranBodyPlace` and a `KiranVelocity`; `kiran_physics_register` gives it its body, `kiran_physics_step` moves all of them once and publishes a `KiranCollision` for each two that have met or parted, and `kiran_physics_push`, `kiran_physics_hit` and `kiran_physics_raycast` do what their names say. The same game goes the same way every time and on every target. The third number of a place is the game's, for a layer (C82)
- **physics** — phase 6.2: `dist/kiran-physics-3d.cyr`, the same in three dimensions, on impetus's 3D bundle. The calls are the same; a `KiranBodyPlace` has a quaternion and a `KiranVelocity` three spins, so that a body turns about any axis and stays as it lies when the game moves it (C83). `kiran_body_place_turn` turns one around an axis by degrees
- **physics** — bodies from a scene: `kiran_physics_start(world, 0, err)` before it is spawned. A body is where its entity is in the world, turned and as large as that, also on tables that hang on others (C81, [ADR 013](docs/adr/013-bodies-from-a-scene.md)). `turn` and `size` in a scene count for it as well
- **physics** — `kiran_physics_outlines` says where all colliders are, for an editor: with hulls (C53), from the bodies themselves (C54), and each number within 1 ulp (C73)
- **scene** — `kiran_scene_handle_saving`: who knows what a sound or a body is by now says it when a scene is saved. A handler is told how an entity is turned and how large it is, that the scene has moved something above it, and that an entity goes
- **fluids** — phase 6.3: `dist/kiran-fluids.cyr`, water as drops on pravash 2.2.0. `kiran_fluid_pool` makes a pool in which water comes to rest, flat or deep, `kiran_fluid_fill` fills it, and `kiran_fluid_flow` lets it flow for as long as a frame or a step takes. An entity with a `KiranFluidEmitter` is a tap: its drops come out where it is and the way it is turned, and it waits when there are as many as it may have (C84, [ADR 014](docs/adr/014-taps-and-things-that-float.md)). How many are due is counted without any error (C10). 1,000 drops take 27 ms for a 60th of a second on one core
- **fluids** — `dist/kiran-fluid-bodies.cyr`, for 2D and 3D: after `kiran_fluid_carry` water lifts, rights and slows the bodies of entities that have a `KiranFluidBody`, takes them along where it flows, and is pushed out of their way, with splashes (C85). `kiran_fluid_body_calm` lets one leave the water alone. `kiran_fluid_body_buoyancy` works out the lift alone, as 1.1.0 did, to the nearest f32 (C29, C71)
- **navigation** — phase 6.4: `dist/kiran-navigation.cyr`, people who go somewhere, on raasta 2.1.0. An entity with a `KiranNavAgent` is sent to a place with `kiran_nav_go_over_grid` or `kiran_nav_go_over_mesh`, and `kiran_nav_walk` lets everybody walk for a frame: they arrive, at any frame rate, and step aside for each other if they have a `radius` (C86, [ADR 015](docs/adr/015-people-who-walk.md)). Whether a point is reached goes by the exact distance (C58). A hundred people take 0.1 ms, or 0.5 ms close together
- **navigation** — `dist/kiran-navigation-bodies.cyr`, for 2D and 3D: after `kiran_nav_carry` those who have a body walk as one, stop at walls, push crates and come back when they are knocked away. `kiran_nav_walker` makes a body one that doesn't fall over and isn't held by the floor
- **audio** — phase 7.1: `dist/kiran-audio.cyr`, which makes the **finished sound** of a world on dhvani 2.12.5 (C87, [ADR 016](docs/adr/016-sound-that-is-finished.md)). After `kiran_audio_start(world, 48000, err)`, `kiran_audio_render(world, out, frames, err)` fills `out` with left and right of all that is heard, and gives the same to the last bit however many frames one asks for at a time. An entity with a `KiranSoundSource` is heard from where it is: left and right by its direction (C88), and quieter in a straight line down to `max_distance` (C20). `kiran_sound_play`, `kiran_sound_stop`, `kiran_sound_fade_in` and `kiran_sound_fade_out` do what they say, without a click, and a loop is in time after hours. 32 sounds take 0.9 ms for a block that is heard for 21. Bringing it to a loudspeaker comes with 2.1.0. For now a game with sound has to be built without `dce = true` on x86_64, as cyrius 6.7.24 refuses it otherwise, though nothing is wrong
- **audio** — `dist/kiran-audio-files.cyr`: sounds from WAV, FLAC, AIFF, Ogg with Opus, MP3, AAC and M4A files, by shravan 2.12.7, on every target, and not yet from Ogg with Vorbis; and `kiran_audio_save`, which writes finished sound as a WAV file. A sound of a file or of the game's own (`kiran_audio_give`) has 134,217,728 samples at most, so that a small file can't ask for hours
- **audio** — `dist/kiran-audio-made.cyr`: sounds that come from no file, by garjan 2.9.0 and ghurni 2.8.1. A `KiranEnvironmentSound` is thunder, rain, wind, fire, water, what is all around, footsteps or a blow, and a `KiranMechanicalSound` an engine, a motor, gears, a turbine, a chain or a belt that turns as fast as `rpm` says. The new word `of` says what of: `{"kind": "Footstep", "of": "Snow", ...}`. Thunder comes as late as it is far away
- **audio** — `dist/kiran-audio-bodies.cyr`: with `kiran_audio_hear_bodies` a `KiranSoundTrigger` is set off when bodies meet or part. `kiran_sound_action` sets off those that wait for a word
- **audio** — phase 7.2: `dist/kiran-acoustics.cyr`, **rooms, walls and doors that are heard** (C90, [ADR 017](docs/adr/017-rooms-that-are-heard.md)). After `kiran_acoustics_start(world, err)` a room (`KiranRoom`) echoes by its size and what it is of, a wall (`KiranWall`) muffles by its mass, an open door (`KiranDoor`) lets sound through that then comes from there, what comes nearer is heard higher, and rain gets dull indoors. Each can be turned off, and without rooms nothing changes to the last bit. A room of any shape has the air that its walls enclose (C3). 32 sounds in a room take 1.7 ms for a block that is heard for 21, and 1.1 without one
- **audio** — the numbers behind that, each to the nearest f32: `kiran_wall_loss` (C63), `kiran_door_energy` (C56, C64), `kiran_source_gain` for who speaks to whom (C56, C62), `kiran_sound_shifted_at` (C59), `kiran_sound_intensity` (C60), `kiran_acoustics_absorption` (C23), and `KiranReverb`, an echo of one's own (C65). Rooms, walls and sources have 1.1.0's JSON
- **scene** — a level can say `room`, `wall`, `door`, `weather` and `machine`: `room = { size = [20, 6, 12], of = "tile", floor = "carpet" }`, in CYML and TOML ([ADR 017](docs/adr/017-rooms-that-are-heard.md)). `kiran check` knows their words: `entity 'Hall': room.of can't be concreet, only: concrete, carpet, ...`. Rain, wind, fire and engines begin with the level, and weather without a `position` is everywhere
- **voice** — phase 7.3: `dist/kiran-voice.cyr`, **figures that speak and animals that call** (C92, [ADR 018](docs/adr/018-figures-that-speak.md)), on svara 3.15.0, shabda 3.3.0 and prani 2.4.0. After `kiran_voices_start(world, err)` an entity with a `KiranVoiceSource` says what `kiran_speak` gives it, one text after the other, from where it is, and `speaking` goes off at the end; set it to false to cut them off. `kiran_voice_text` tells what is being said, for subtitles. Each name varies the voice of a man, a woman or a child a little, a game can have voices of its own (`kiran_voices_profile`), and texts can be in six languages (`kiran_voices_language`). A block that is heard for 21 ms takes 1.8 to 2.9 ms with eight who speak at once
- **voice** — an entity with a `KiranCreatureVoiceSource` calls: `kiran_vocalize(world, wolf, "howl", err)`, or what it is about, such as "alarm". There are thirteen species and eleven single animals, all equally loud, and no two of a kind sound the same. `arousal` and `fatigue` are heard. Eight wolves that howl at once take 1.5 to 2.3 ms of a block
- **scene** — a level can say `voice`: `voice = { profile = "guard", of = "female", rate = 1.1 }`, or `voice = { species = "wolf" }`. Whoever has no `position` is a narrator, who is heard everywhere
- **media** — phase 7.4: `dist/kiran-media.cyr`, **films whose time goes on and whose sound is heard** (C93, [ADR 019](docs/adr/019-films-without-pictures.md)). After `kiran_media_start(world, err)` an entity with a `KiranMediaSource` that is `KIRAN_MEDIA_PLAYING` has its `position_secs` move on with the sound, is heard from where the screen is, or in stereo everywhere after `kiran_media_flat`, begins again if it is `looping`, and is `KIRAN_MEDIA_FINISHED` at its end. `kiran_media_play`, `kiran_media_pause` and `kiran_media_stop` do what they say, a game can write another `position_secs`, and `kiran_media_probe` says how long a film is. MP4 and QuickTime with AAC or ALAC, and every sound file. The pictures wait for tarang
- **render** — phase 8.1: `dist/kiran-models.cyr` and `dist/kiran-rendering.cyr`, which **draw all that is visible** (C94, [ADR 020](docs/adr/020-levels-that-are-seen.md)), on soorat 2.4.0 and mabda 4.5.4. After `kiran_stage_start(world, err)`, `kiran_stage_draw(world, renderer, width, height, err)` once in a frame draws every entity with a `KiranModel`, from a `.glb` or `.gltf` file or as a box, ball, cylinder or plane, with light and shadow, and with all pictures that a file has of a surface: colour, metal and roughness, bumps, shade and glow. Figures move as their `KiranAnimState` says, bent by the graphics card; `KiranPicture` are on the screen, and the lines of `KiranGizmos` on top. `kiran_stage_begin` leaves the frame open for things of the game's own. `kiran_soorat_open` draws into a picture, which `kiran_soorat_save` writes as a PNG, and `kiran_soorat_open_window` into a window. A thousand things of two shapes take 5.5 ms of the processor in a frame of 1280 × 720, and twenty moving figures of 10,000 corners each 1.7 ms. Drawing is for Linux; what there is to see is worked out on every target
- **render** — `KiranLight` is a lamp, a sun or a spotlight, with a colour, a distance and an angle (C95). A level without any light has soft daylight
- **scene** — a level can say `model`, `picture`, `light`, `camera` and `film`: `model = { source = "guard.glb" }`, `light = { of = "sun", intensity = 0.8 }`. `light_intensity` is a white lamp, as short as before. Prefabs can have these words too
- **program** — `kiran-show` looks at a level or a model, in a window on a Wayland desktop or into a PNG without a screen. It is a program of its own, which `scripts/graphics.sh` builds ([guide](docs/guides/graphics.md))
- **render** — phase 8.2: `KiranColorGrading`, the look of what a camera sees, on its entity or as a resource (C96, [ADR 021](docs/adr/021-how-a-picture-looks.md)). All seven settings are seen on the screen; a stop of the exposure is twice the light
- **images** — `dist/kiran-images.cyr`, on ranga 2.5.0: `KiranFilters` on an entity shows its picture, or that of its material, brighter, grey, inverted, blurred, sharper and so on (C97), after `kiran_images_start(world, err)`. For pictures in memory there are `kiran_filters_apply`, `kiran_grading_apply`, and `KiranFrameHistogram` with `kiran_histogram_average`, to the nearest number (C67). `kiran_soorat_pixels` hands out the last frame. A hundred entities with filters take 0.06 ms in a frame; the first time a picture of 1024 × 1024 takes 1 to 50 ms for most of them
- **scene** — a level can say `grading = { exposure = -0.5 }` beside a `camera`, and `filters = ["grayscale", { blur = 3 }]`; prefabs can too
- **network** — phase 9.1: `dist/kiran-net.cyr`, **several machines and one world** (C100, [ADR 022](docs/adr/022-several-machines.md), [guide](docs/guides/multiplayer.md)). `kiran_net_listen(world, 7777, err)` on one machine, `kiran_net_connect(world, "192.168.1.5", 7777, err)` on the others, and `kiran_net_step(world, dt, err)` once in a frame on all. Whoever is shared, by `shared = true` in a level or by `kiran_net_share`, is in the same place and turned the same way everywhere, comes and goes everywhere, and hangs on the same one. Others go there smoothly; whom a player steers (`kiran_net_give`) moves at once on their machine, and is put right by the difference when the server says otherwise. It works on Linux and Windows, over lines that lose a quarter of all packets. Not encrypted, and without passwords
- **network** — messages arrive once and in the order in which they were said: `kiran_net_tell` for whatever a game has to say, `kiran_net_input` for what a player does. Each side knows from whom one is. A component goes as its text: `kiran_net_component_to_json` and `kiran_net_component_from_json`
- **network** — all of 1.1.0's parts, for a game with a connection of its own: `KiranNetState` with its lists, majra's relay (`kiran_net_relay`), snapshots and deltas, `KiranInterestArea` (C11), `KiranNetInterpolation` (C9, C21, C27), `KiranPredictionBuffer` (C28, C57), `KiranClockSync` (C19) and `KiranReliableChannel`, which now can hand messages on in their order (`kiran_channel_take`, `kiran_channel_next`, C55, C98). `KiranWire` is for one that only has another way for packets
- **scene** — a level can say `shared = true`, for entities and prefabs. `kiran_scene_spawn_prefab` spawns one more from a prefab while a game goes on
- **scripts** — phase 9.2: `dist/kiran-script.cyr`, **scripts that are told something and answer** (C101, [ADR 023](docs/adr/023-scripts-that-answer.md), [guide](docs/guides/scripts.md)). A script is a WebAssembly module, in any language that compiles for WASI. It is told a message, whose script it is, where that entity is and what it said last, and answers with a new state, messages, and commands for its own entity: `move`, `turn`, `play`, `say`, `animate` and `leave`. `kiran_script_tell(world, door, str_from("use"), str_from(""), err)` when something happens, and `kiran_scripts_run(world, err)` once in a frame. The game goes on meanwhile, and answers have their effect in the order of the questions; `kiran_scripts_wait` waits for them, for tests (C102). For Linux, with `wasmtime` installed
- **scripts** — `kiran_script_handle` lets a game do a command in its own way. `kiran_script_exec` runs a module by itself. `dist/kiran-script-audio.cyr` and `dist/kiran-script-voice.cyr` let scripts play sounds and speak
- **scene** — a level can say `script = { source = "scripts/door.wasm", state = "closed" }`, for entities and prefabs, and what a script remembers is saved. `kiran check` tells of a script that isn't there (`kiran_scene_check_files`)
- **scene** — `kiran_turn_further` turns a quaternion further by another one, to the nearest f32
- **ai** — phase 9.3: `dist/kiran-ai.cyr`, **figures that a language model answers for** (C106, [ADR 024](docs/adr/024-figures-that-are-asked.md), [guide](docs/guides/language-models.md)). `kiran_ask(world, guard, str_from("May I come in?"), err)` comes back at once, and some seconds later there is a `KiranAnswer`, with what the guard says or why there is nothing. A `KiranCharacter` says who a figure is. With `dist/kiran-ai-voice.cyr` whoever has a voice says it aloud. It takes a hoosh 3, which can want a token (`kiran_daimon_token`), and works on Linux and Windows
- **dynamics** — phase 10.1: `dist/kiran-dynamics.cyr` with 1.1.0's `KiranEmField`, `KiranMaterialBody`, `KiranThermalBody` and `KiranAeroSurface`, and their JSON; and three bundles that let things act by them ([ADR 025](docs/adr/025-heat-blows-and-wings.md), [guide](docs/guides/dynamics.md)):
  - `dist/kiran-heat.cyr`, on ushma 2.1.0: **what is hot cools down, glows, and warms up what it touches; ice melts, water boils and freezes**. `kiran_heat_start(world, 293.15, err)`, and `kiran_heat_run(world, dt, err)` once in a frame or once in a second. A `KiranPhaseChange` tells what has melted. With `dist/kiran-heat-bodies.cyr` bodies that touch warm each other
  - `dist/kiran-wear.cyr`, on dravya 2.2.0: **bodies that hit each other wear and break**, by how fast, heavy, large and stiff they are. `kiran_wear_start(world, err)`, and a `KiranBroken` for whoever breaks
  - `dist/kiran-wings.cyr`, on pavan 2.1.1, in 3D: **wings that carry**, stall and turn what they sit on, in wind (`kiran_wings_wind`). A game steers with `kiran_aero_angle`. `kiran_wing_force` gives the force on one wing alone
- **behavior** — phase 10.2: `dist/kiran-behavior.cyr`, on bhava 3.2.0 ([ADR 026](docs/adr/026-feelings-and-drives.md), [guide](docs/guides/behavior.md)): `KiranPersonality`, who somebody is and how they feel. A `KiranMoodStimulus` gets to them with `kiran_moods_step(world, dt)`, and what they feel goes again by itself, at any number of frames a second alike. `kiran_personality_prompt` puts both into words (C107). `KiranCognition`, and how long it takes to choose, how hard something is to hit and how much is still known: `kiran_decision_time`, `kiran_movement_time`, `kiran_retention`
- **ai** — `dist/kiran-ai-behavior.cyr`: after `kiran_answers_feel(world)` a language model knows with each question how the figure is and how it feels just then
- **creatures** — `dist/kiran-creatures.cyr`, on jantu 2.2.0: **animals that follow their drives**. `KiranCreature` has nine. After `kiran_creatures_start(world, err)`, `kiran_creatures_step(world, dt, err)` lets hunger, thirst and tiredness grow and fear come with whoever is near and has the tag that an animal fears, and a `KiranDriveChanged` tells when it wants something else most. A frame for a hundred takes 0.17 ms
- **brain** — `dist/kiran-brain.cyr`, on mastishk 2.1.0: `KiranNeuralState`, a brain for an entity, whose time a game lets go by
- **world** — one speed of time for all that is slower than a game: `kiran_world_set_speed(world, 60.0, err)` makes a minute an hour, and 0 stops it. `kiran_world_time_pass` counts it, and `kiran_world_time` tells it
- **scene** — a level can say `personality = { patience = "low" }`, `creature = { hunger = 0.4, afraid_of = "wolf", notices = 20 }` and `character = { about = "You are Tilda." }`, prefabs can too, and a saved level has what is true by then. `kiran check` tells of numbers that have to be whole, or from 0 to 1, and aren't
- **scene** — a level can say `heat`, `breaks` and `wing`: `heat = { of = "water", mass = 0.2, temperature = -5 }`, `breaks = { of = "wood", strength = 8 }`, `wing = { area = 2, angle = 5 }`
- **biology** — phase 10.3: `dist/kiran-biology.cyr` ([ADR 027](docs/adr/027-what-lives-and-what-decays.md), [guide](docs/guides/living-things.md)), four components for plants, germs, legs and cells, and two things that go by themselves (C109, C111):
  - after `kiran_germs_start(world, err)`, `kiran_germs_step(world, err)` lets **germs multiply** until there is no more room for them, or die, and a `KiranMicrobePhaseChanged` tells how far they have got
  - after `kiran_runners_start(world, err)`, `kiran_runners_step(world, dt, err)` sees how far everybody has gone and climbed who has a `KiranPhysiology`, and lets **whoever runs get tired**: by their speed and mass, for two legs or four. `fatigue` says how much, `breathless` whether they are out of breath, and `kiran_runner_effort` how hard something would be
- **plants** — `dist/kiran-plants.cyr`, on vanaspati 2.2.0: **plants that grow** (C108), more in summer than in winter and less where it is dry, and their entities with them. `kiran_plants_start(world, err)` and `kiran_plants_step(world, err)`; a `KiranPlantStageChanged` tells of each new stage, and `grows_to` and `grown_after` make a plant of one's own
- **chemistry** — `dist/kiran-chemistry.cyr`, solutions, rocks and what is radioactive; and `dist/kiran-decays.cyr`, on tanmatra 2.2.0: **what is radioactive gets weaker** (C110) with `kiran_decays_step(world, err)`. `kiran_isotope_half_life` knows 114 isotopes
- **world** — a world has a date and a place: `kiran_world_set_date(world, 172.0, 60.0, err)`, `kiran_world_day` and `kiran_world_latitude`. It begins on the first day of spring at 45° north
- **scene** — a level can say `plant = { species = "oak", height = 3 }`, `germs = { species = "E. coli", count = 1000, most = 1000000 }`, `decays = { isotope = "Co-60", activity = 1000 }` and `runner = { mass = 70 }`
- **orbits** — phase 10.4: `dist/kiran-orbits.cyr`, on falak 2.1.1 ([ADR 028](docs/adr/028-planets-weather-and-chance.md), [guide](docs/guides/sky-and-weather.md)): **planets and moons go round** (C112) the entity that they hang on, by Kepler's laws and the time of the world. `kiran_orbits_start(world, err)` and `kiran_orbits_step(world, err)`; `kiran_orbit_period` says how long one takes, which for real masses follows from them
- **weather** — `dist/kiran-weather.cyr`, on badal 2.2.0: **weather that is felt** (C113). `kiran_weather_start(world, err)`, `kiran_weather_run(world, dt, err)`, and `kiran_weather_around(world, entity, out)` for how it is somewhere. Climates fade into each other at their edges, changes go over in hours, the temperature follows the hour and the season, and a `KiranWeatherChanged` and a `KiranLightning` tell what happens
  - **it acts by itself**, each with a bundle and one call: `kiran_heat_by_weather`, `kiran_wings_by_weather`, `kiran_physics_by_weather` (wind pushes bodies whose `mass` is said), `kiran_plants_by_weather` (rain waters them) and `kiran_audio_hear_weather` (rain, wind and thunder)
  - **the sun crosses the sky** of a world that has no sun of its own, dimmed by clouds; `kiran_sun_way` and `kiran_sun_light` for a game that draws itself
- **astronomy** — `dist/kiran-astronomy.cyr`, the two components for these with 1.1.0's calls and JSON
- **chance** — `dist/kiran-lore.cyr`, cultures and sources of chance, and `dist/kiran-chance.cyr`, on pramana 2.0.3: **chance draws numbers** (C114). `kiran_chance_start(world, seed, err)` and `kiran_chance_draw(world, entity, out, err)`, uniform, normal or Poisson, the same ones for the same seed on every target
- **scene** — a level can say `orbit = { radius = 40, period = 27.3 }` and `climate = { condition = "rain", temperature = 8, wind = [4, 0, 1], reach = 200 }`
- **render** — `KiranSky`, a resource that says how the sky is where the camera is, for whoever makes one
- **physics** — a level can say how heavy a body is: `physics = { body_type = "dynamic", mass = 20, collider = { shape = "box" } }`, in kg, however large it is. Without it a body stays as heavy as its size makes it. A saved level has it as well, also when the game has given it by `kiran_collider_mass`, and `kiran check` tells of one that isn't above 0 ([ADR 013](docs/adr/013-bodies-from-a-scene.md))
- **render** — **lamps and spotlights can throw shadows**: `light = { of = "spot", angle = 40, shadow = true }`, or `shadow` of a `KiranLight`. Without it they throw none, as before; a sun needs no word for it ([ADR 020](docs/adr/020-levels-that-are-seen.md)). A lamp looks again only when something within its `max_distance` changes. Among a hundred things a frame takes 0.79 ms of the processor without lamps, 0.81 with one and 0.89 with seven, and 1.3 and 4.1 when they move in each frame (`tests/graphics/speed.cyr`, 1280 × 720)
- **physics** — `kiran_physics_along(world, before, after, err)` lets a function go along with each step, right before it and right behind it
- **ai** — the calls that wait: `kiran_daimon_infer`, and `kiran_daimon_infer_full` for a request of hoosh's own client. `kiran_daimon_register` and `kiran_daimon_heartbeat` speak to daimon as it is today (C104, C105), and `kiran_daimon_leave` takes the game off its list
- **scene** — sounds of a scene become `KiranSoundSource`s after `kiran_audio_start`, and those with `looping = true` play from the start (C89). They are saved as they are by then
- **profiler** — phase 5.4: `KiranProfiler`, how long frames take and the systems in them: `kiran_profiler_begin` and `kiran_profiler_end`, `kiran_profiler_time` around a system, and `kiran_profiler_text` for the screen. All of it is worked out from whole nanoseconds and rounded once (C30, C46 to C48), and a frame is slow past a 60th of a second to the nanosecond (C31). After the first frames it takes no memory
- **asset** — `KiranAssets`, a number for each file of a game, with its kind and size, and `kiran_assets_poll` for those that have changed, or have come since (C35). A path is the same one however it is written, with `./` or two slashes. CYML files are scenes, as TOML files are
- **asset** — `KiranLoader`, which reads files a few in each frame, in the order in which they were asked for, 256 MiB each at most, and says why one couldn't be read; and `KiranPipeline`, the steps that prepare files before a game runs, with 1.1.0's JSON
- **asset** — `kiran_asset_path_check`: whether a path stays in the working directory once all links are followed, on Linux and Windows, and if not, why. `KIRAN_ERR_FILE` is the code for it. A path to another machine, `\\server\share` on Windows, is refused without asking that machine: 1.1.0 looked there, and Windows sends login data when it does
- **docs** — phase 11.2: guides to [making a game](docs/guides/making-a-game.md), to [levels](docs/guides/levels.md) with every word, and [from 1.1.0](docs/guides/from-1.1.0.md); a [reference](docs/reference/README.md) of all calls, a page for each bundle; and in the [ledger](docs/development/ledger.md#public-items) what each of 1.1.0's 911 public names is called now. The gate holds all of it: links, names of calls, levels by `kiran check`, and that the reference is current. A ninth example, `first_game`
- **examples** — phase 11.1: 1.1.0's eight [examples](docs/examples/), each a small program that prints what happens, and shows what goes by itself now: ice melts in a hot pan, a guard calms down, a script opens a door, and another player's world follows over UDP. `scripts/example.sh dynamics_demo` builds one as a project of its own and runs it, and the gate `examples` holds what they print on three targets
- **benchmarks** — every one of 1.1.0's 119 has a counterpart of the same name, and [speed](docs/development/speed.md) has both columns. 13 are faster and 30 more than five times slower, most of them by nanoseconds. What a large level would notice is on the [roadmap](docs/development/roadmap.md#20x--what-a-game-trips-over)
- **docs** — ADRs [005](docs/adr/005-cyrius-port.md) (the port), [006](docs/adr/006-one-error-limit.md) (one error limit), [007](docs/adr/007-component-ids-and-order.md) (component ids and order) and [008](docs/adr/008-exact-running-sums.md) (exact running sums)

### Changed
- **dependencies** — soorat 2.4.1 and shravan 2.12.10. Checking a model goes over nothing twice: one of 1.5 MB with 2,000 nodes on one bent shape took 7 s, and takes 43 ms
- **voices** — what an animal's voice is made with is called `kiran_creature_voice_init`, `kiran_creature_voice_drop` and so on. A game with voices and with `kiran-creatures` didn't compile, as both had a `kiran_creature_init`
- **models** — the surface of a model is a `KiranModelSurface`. A game with models and with rooms didn't compile, as both had a `KiranSurface`. The stages of systems are the enum `KiranSystemStage`, as `KiranStage` is what is drawn
- **cli** — `kiran check` tells of a `room` and a `wall` without `of`, which never came into being
- **asset** — under Wine on a busy machine `kiran_asset_path_check` could refuse the working directory itself, and what isn't there yet right below it, a few times in 100,000
- **weather** — thunder is heard in its storm. It was so weak that rain drowned all that came from more than half a kilometre away, which nearly all does. Now it is as strong up to a kilometre as right beside one, and weaker from there on
- **heat** — `kiran_kelvin` and `kiran_celsius` are in the core now, for the weather as well
- **scripts** — they run on Windows, by a `wasmtime.exe` beside the game. `kiran_script_runtime` names the `wasmtime` that a game brings along, on Linux as well (kavach 3.14.11, whose bundle for modules, `kavach-wasm.cyr`, takes the place of `kavach.cyr`). A run leaves no memory behind. `scripts/get_wasmtime.sh` fetches the version that kiran is tried with
- **voices** — figures and animals speak in a game with threads. They were silent there
- **dependencies** — naad 2.3.9, garjan 2.9.2, svara 3.15.2 and prani 2.4.2. What a sentence, a call, a step or rain needs is given back in a game with threads as well; a sentence left 0.4 MB behind there
- **dependencies** — dhvani 2.12.8. A block of a film at another rate than the engine's takes 0.74 ms instead of 2.0, and the engine, sound files and films give back all their memory also in a game with threads
- **dependencies** — shravan 2.12.9, ghurni 2.8.2, naad 2.3.8, garjan 2.9.1, vanaspati 2.2.1, dravya 2.2.1 and ushma 2.1.1. An oak takes as long as an oak: 18 m after fifty years, by forestry's tables (`grown_after` makes one quicker). Cast iron holds 960 MPa of a blow, and metals take up to 3 % more or less heat to melt or boil. A sound file with Vorbis in it is told as such. Made sounds are the same to the last bit on every target
- **dependencies** — goonj 2.4.1, svara 3.15.1, prani 2.4.1, majra 2.13.5, impetus 2.1.1, ranga 2.5.1, raasta 2.1.1 and hoosh 3.0.7, which repair what kiran had found in them ([list](docs/development/repairs.md)). Figures speak up to 5 % higher and quiver a little; in 3D bodies turn by the exact rotation, so what turns goes another way than before; filters round to the nearest of 256 levels, and a blur takes a tenth of the time
- **acoustics** — `kiran_room_update` returns 0 without memory. Migration: look at what it returns
- **dependencies** — soorat 2.4.0, hisab 3.6.2, dhvani 2.12.7, shabda 3.6.0, shabdakosh 3.5.0, chitra 1.5.0, majra 2.13.4 and hoosh 3.0.6, all on cyrius 6.7.24. Figures say some 12,000 more English words right, and a program that speaks takes 14 MB less
- There is no `Position` any more. An entity from a scene has a `KiranTransform`: its place is seen from the entity that it hangs on, and it goes where that one goes (C77). Migration: read `position` of the `KiranTransform`, or the `KiranGlobalTransform` for the place in the world
- What a prefab says is a default. An entity whose file says `position = [0, 0, 0]` is there, and no longer where its prefab says (C76). Migration: leave out the `position` of an entity that should take its prefab's
- A scene's file has a name that ends with `.cyml` or `.toml`. 1.1.0 read any name as TOML
- How far to the side a sound is heard goes by its direction and no longer by metres (C88). Migration: `kiran_audio_pan` still gives 1.1.0's number
- A sound that has ended is no longer `playing`, and a scene's sounds that loop begin by themselves (C87, C89). Migration: a game that wants one of them silent at first calls `kiran_sound_stop` after spawning
- A script's memory is limited now (C103), and it is stopped after a number of steps, which is the same on every machine
- Messages of the network say how an entity is turned, and a delta who is gone, so 1.1.0's are refused, and 1.1.0 doesn't read these (C99). `kiran_delta_apply` lets those go who are gone. A handler of `kiran_scene_handle` is told what the scene is called
- The front of a `KiranAcousticSource` turns with its entity, where 1.1.0 has it in the world (C91). Migration: a game that writes a front for the world gives the entity no turn, or writes the front as seen from it
- A camera that follows somebody catches up by `1 - e^(-smoothing·dt)` and no longer by `smoothing·dt`: the same at any frame rate, and a little slower (C1). Migration: at 60 frames a second a `smoothing` of 5.22 comes as near as 5 did
- An animation begins when its blend begins, and no longer when that is over, so each begins earlier by the length of its blend (C79, [ADR 012](docs/adr/012-animations-that-end-and-begin.md)). Migration: a game that has set times by the old beginning takes the blend's length off
- `kiran check` counts the lights and tags that entities have from their prefabs (C80), and `kiran run` tells a scene's mistakes in the same words as `check`, and runs it all the same. 1.1.0 wrote some of them into its log
- The profiler's times are whole nanoseconds, where 1.1.0 had a `Duration`, and its averages are found by a system's name or number: `kiran_profiler_system_average`
- `AnimState::tick` is two calls: `kiran_anim_tick` lets time pass, and `kiran_anim_playback` says what to show, as often as one likes. Migration: call one after the other
- `FrameArena` is not carried over: games use the stdlib's arena, which does the same (`arena_new`, `arena_alloc`, `arena_reset`). It doesn't set memory to 0
- The Rust crate 1.1.0 lies frozen in `rust-old/`, with its scripts and guides. It stays on crates.io

### Security
- **audit** — phase 11.3: five reviews of all code, the simulation with times of every kind, and all 39 fuzzers from 15 other beginnings. What was found, how it was shown and what is done about it is in the [audit](docs/audit/2026-12-31-audit.md), and what is left in the [threat model](docs/development/threat-model.md)
- **network** — anybody with an address could throw all players out. A proof of who one is counts once now, 16 can come in a second, and nobody hears of somebody who hasn't said anything. What strangers, players and servers can ask for in a step is limited. The packets are as before
- **scripts** — a script has one memory, so that `max_memory` is all that it gets, and its file 4 MB at the most (`KIRAN_SCRIPT_FILE_MOST`). Modules made of components, as from `wasm32-wasip2`, don't run. A message's kind and target have 256 bytes at the most, and 256 places are only for what the game says
- **levels** — on Windows a path like `\??\UNC\server\share` is refused as well, by which a level could make it connect to another machine. A small level can't stop a game for minutes any more by hanging thousands on each other, or by numbers, tags and children
- **log**, **cli** — characters above 127 that move a cursor become `_` too, in a level's names as in players'
- **release** — the job that builds can't write to the repository, and takes the installer of the version that it is pinned to
- **asset** — checking a path never connects to another machine (`\\server\share`)
- What comes from other machines is read strictly, and as a whole or not at all. A stranger has no place before they have shown that they get what is sent to their address, a player can't speak for another one, and only the server says where somebody is. The [threat model](docs/development/threat-model.md) has the list
- A script's answer is read strictly, and as a whole or not at all. It moves its own entity and nobody else's, and what it writes to the log is one line
- A value in the log can't have line breaks any more, wherever it comes from: a player on another machine could have added lines that look like others, by their name

### Fixed
- **audio** — a sound at another rate than the engine's doesn't hold the game up: a minute at 44,100 Hz took 3 s before it was heard, and takes 10 ms. The rest is done while it is heard, and `kiran_audio_load` does all of it ahead. The samples are the same
- **audio** — a sample that is no number is silence, and doesn't silence a room for good. A room that turns keeps its echo. 128 sounds that are heard once play at a time, `KIRAN_SOUNDS_ONCE`. A sound that is faded in begins at its beginning
- **voices** — 64 texts wait for a figure at the most, `KIRAN_SPEECH_WAITS`, and `kiran_speak` returns 0 for one more. They speak again after a second `kiran_audio_start`
- **world** — a world that is freed waits for its jobs first, and what goes with it may still look at everything
- **scene** — what a handler has failed with is asked for again with the next update. What is saved can be loaded, or is an `Err`. A filter that kiran doesn't know stays in its level
- **hierarchy** — taking away many children of one parent is linear, and the list of one whose children come and go doesn't grow
- **scheduler** — a system doesn't run twice in the step in which another one is added
- **orbits**, **germs**, **plants**, **sound** — four numbers that were wrong for very long times, very small counts, or by how much sound is fetched at a time
- **acoustics** — a room that is open at two ends that face each other was taken for closed, and echoed for a part of its air
- **physics** — a step without memory was told as if it had happened. `kiran_physics_step` returns `Err` now, and no time has passed
- **net** — a world gives majra's relay back with the rest
- **physics** — in 3D a quaternion that is brought to length 1 was rounded twice where one of its numbers is 10^300 times smaller than the largest, and could be 1.09 ulp off
- **world** — several threads may read components and resources at once. The place where a world remembers the last types it was asked for could give one thread another type's data
- The LICENSE notice said "or any later version". It now says version 3 only, as `Cargo.toml` and the README do.

## [1.1.0] - 2026-12-23

Update to Rust 1.100 and current dependencies, plus a full P(-1) audit of all
modules. There are 115 new unit tests; most of them fail on the 1.0.0 code.

### Breaking
- **audio** — `SoundSource` has a new public field, `fading_out`. Migration: add `fading_out: false` to struct literals, or end them with `..SoundSource::default()`. Saved sources still load
- **voice** — `process_speech_requests` and `process_vocalize_requests` return the accepted requests as a `Vec`. They used to drop the text, so nothing could be synthesized. Migration: use the result, or discard it with `let _ =`
- **scene** — `set_parent` returns an error if it would make an entity its own ancestor, or if either entity is not alive. Migration: handle the error; cycles used to end in a stack overflow
- **asset** — `AsyncAssetLoader` rejects files outside the working directory, as `AssetRegistry` already did. Migration: start the game in the directory that holds its assets
- **toolchain** — the minimum supported Rust version is 1.100. None was declared before

### Added
- **scene** — `despawn_recursive` despawns an entity with all its descendants and their physics bodies
- **audio** — `SoundSource::play` starts a source at full level, also after a fade out
- **scene** — `load_scene_file` reads a scene file of at most 10 MB and refuses pipes and devices
- **scene** — `validate_scene` lists mistakes that spawning papers over: unknown prefabs, body types and collider shapes, duplicate prefab names, bad numbers
- **benches** — transform propagation, frustum culling and the physics step

### Changed
- **deps** — all dependencies updated within their major version, among them impetus 1.4, soorat 1.2, goonj 1.4, hoosh 1.3, raasta 1.1, itihas 1.5, toml 1.2 and tokio 1.55. `cargo audit` reports 35 vulnerabilities, down from 76; all of them are in wasmtime 42, see *Security*
- **cli** — `kiran check` runs `validate_scene`, prints the problems and exits with an error if there are any. Entity counts include children
- **reload** — `SceneReloader::load_and_watch` on a file that is already loaded replaces its entities. It used to spawn a second set
- **physics** — changes to `PhysicsPosition` and `Velocity` move the body on the next `physics_step`. They used to be overwritten or ignored, so kinematic bodies could not be moved. Each axis counts on its own: setting the horizontal speed keeps a jump impulse. A component added after the first step is filled in from the engine
- **physics** — removing a body wakes what it touched and publishes `PhysicsCollisionEvent::Stopped`
- **asset** — `validate_asset_path` rejects paths it cannot resolve. It used to accept them
- **scripting** — a script that fails keeps its state. The message payload used to replace it
- **scripting** — documented what kavach 1.0 does not do: it has no memory limit, does not capture output and cannot pass data to or from a module
- **world** — documented that `Scheduler::run_parallel` has no effect
- **ci** — the MSRV job builds with Rust 1.100. It named 1.85, but `rust-toolchain.toml` made it use stable. The fuzz targets are compiled, and a failing benchmark run fails its job
- **release** — the release workflow compares the tag with `VERSION`, `Cargo.toml` and the changelog before it builds anything, attaches the binaries with checksums to the GitHub release, and uses the changelog as release notes. Only the job that creates the release can write to the repository
- **advisories** — `cargo audit` and `cargo deny` ignore the 35 open wasmtime 42 advisories by ID, because no Rust release of kavach will fix them. `cargo deny` also ignores six about unmaintained indirect dependencies. New advisories still fail
- **deny.toml** — a local `cargo deny check` covers optional dependencies, as CI already did. It used to pass over them
- **cargo** — `serde_json` is only pulled in by the `ai` and `multiplayer` features
- **cargo** — added `rust-version` and docs.rs metadata; removed `homepage`, which repeated `repository`

### Fixed

#### Core
- **world** — components of a despawned entity could be read, changed and removed through its old handle once the slot was reused
- **world** — a slot whose generation counter overflowed made old handles valid again; it is now retired
- **world** — a resource change in the same tick as `clear_resource_changed` went unnoticed
- **world** — `Commands` that name an entity despawned in the meantime are skipped
- **world** — `ChangeTracker` mixed up an entity with a later one in the same slot
- **world** — a NaN or infinite frame time stopped `GameClock` for good; a zero timestep made `while clock.consume_fixed()` endless
- **archetype** — inserting an entity twice, or one type twice, put rows and entities out of step
- **job** — a panicking job killed its worker and made `JobPool::scope` wait forever; calling `scope` from a job could deadlock; failing to start a thread panicked
- **profiler** — a history size of 0 or a negative threshold panicked
- **input** — `action_axis` ignored mouse and gamepad buttons; axis bindings never counted as just pressed
- **animation** — finishing a transition reset the trigger of another one with the same target; a transition to a missing state is ignored

#### Scenes and assets
- **scene** — `propagate_transforms` overflowed the stack on parent cycles and on deep hierarchies
- **scene** — children of an entity without `Transform` never got a `GlobalTransform`
- **scene** — `save_scene` lost children, sounds, physics and positions held only in `Transform` or `PhysicsPosition`. Hierarchies too deep to load again are an error
- **scene** — `instance_scene` with a dead parent left half of the scene behind
- **reload** — `apply_scene_diff` ignored prefabs, children, sounds and physics, and mixed up entities with the same name. It now changes only what the scene defines: what the game attached or reparented stays, and so does a sound or physics body whose definition is the same
- **reload** — reloading a scene left the children of the old entities behind; a file replaced by one with an older modification time was not noticed; a scene that failed to load on reload was not logged
- **asset** — `AsyncAssetLoader` loaded the newest request first; the size limit was not enforced while reading

#### Integrations
- **physics** — bodies of despawned entities stayed in the simulation; registering an entity twice left its first body behind
- **physics** — debug shapes ignored the offset of a collider
- **audio** — `fade_out` faded back in; a deserialized source was silent; NaN reached the mixer
- **render** — `AABB::is_visible` culled large boxes around the camera or across the view; `view_matrix` was NaN when looking straight up or at its own position, and `FlyController::right` when looking straight up or down
- **gpu** — `ColorGrading::exposure` had no effect
- **net** — a trimmed sequence number was accepted a second time; retransmits came in random order; a delta missed a change of owner; interpolation started at the origin
- **scripting** — `exec_wasm` and dropping the engine panicked on a thread of a tokio runtime; failures were silent
- **ai** — an error reply from daimon counted as a successful registration, with the ID "unknown"; requests had no time limit
- **navigation** — an agent with an arrival radius of 0 never arrived; a NaN position used up the whole path
- **dynamics** — compression never yielded a material; cooling went below absolute zero
- **fluids** — `FluidEmitter` ignored `max_particles`; a failing step was silent

#### Tooling
- **bench-history.sh** — reported success when the benchmarks failed to run, left out benchmarks with three-part names, and stopped before writing `benchmarks.md`
- **fuzz** — `fuzz_input` did not compile

### Security
- **scripting** — do not run untrusted WASM modules. kavach 1.0.1 is its last Rust release and requires wasmtime 42, which has 35 open advisories, sandbox escapes among them, and gets no more fixes. Not fixed; see the [threat model](docs/development/threat-model.md)
- **scripting** — `exec_wasm` runs the resolved path it checked, not the original one, which leaves less room to swap in a symbolic link
- **reload** — `SceneReloader` checks a path again on every reload
- **asset** — `AsyncAssetLoader` checks a path right before reading it
- **net** — entities with NaN or infinite positions are taken out of messages, both when building and when receiving them; the inbox is limited to 64 MB. 4096 messages of a megabyte each used to fit
- **ai** — an agent ID from the network cannot change the path of a request
- **pool** — `FrameArena::alloc_slice` returned misaligned slices, and its size check could overflow. Both were undefined behaviour reachable from safe code

### Performance

Medians of the 1.0.0 and 1.1.0 benchmarks run in turns on a busy machine;
differences below about 20% are noise.

- job/scope_1000_jobs: 517 µs → 39.8 µs (−92%)
- job/scope_100_jobs: 144 µs → 7.7 µs (−95%)
- render/fly_controller_move: 35 ns → 7.3 ns (−79%)

Fixes that cost time:

- asset/register_100_assets: 1.00 ms → 4.76 ms. The files do not exist, and paths of missing files are now checked too
- scene/spawn_10_entities: 3.0 µs → 6.2 µs, and scene/spawn_100_entities: 32 µs → 46 µs. Entities remember their definition, which reloading needs
- reload/diff_update_10: 10.1 µs → 19.5 µs. Children, sounds and physics are compared
- physics/step_100_bodies: 105 µs → 130 µs. Changed components are handed to the engine
- hierarchy/propagate_1000_transforms: 192 µs → 258 µs. Safe on cycles and deep hierarchies
- render/aabb_is_visible_100: 2.1 µs → 3.2 µs, and render/camera_view_projection: 45 ns → 86 ns. Correct in the cases listed under Fixed

## [1.0.0] - 2026-04-01

### Added

#### Ecosystem Integration
- **46 optional dependencies** across 16 cohesive feature gates (up from 11 deps / 10 gates)
- **rendering** — prakash (PBR optics, spectral color, atmosphere) + ranga (pixel buffers, blend modes, filters, compositing)
- **audio** — naad (synthesis), shravan (codecs: WAV/FLAC/Ogg), garjan (environmental sounds), ghurni (mechanical sounds)
- **voice** — new feature gate: svara (formant synthesis), shabda (G2P), prani (creature vocals)
- **dynamics** — new feature gate: bijli (EM fields), dravya (material science), ushma (thermodynamics), pavan (aerodynamics)
- **behavior** — expanded from bhava-only to include bodh (psychology), mastishk (neuroscience), jantu (ethology)
- **biology** — new feature gate: sharira (physiology), jivanu (microbiology), rasayan (biochemistry), vanaspati (botany)
- **chemistry** — new feature gate: kimiya (reactions), khanij (geology), tanmatra (atomic physics), kana (quantum mechanics)
- **astronomy** — new feature gate: falak (orbital mechanics), jyotish (planetary positions), tara (stellar), brahmanda (cosmology), badal (weather)
- **world** — new feature gate: itihas (history), sankhya (calendars), varna (languages), pramana (statistics)

#### ECS Components
- `EnvironmentSound`, `MechanicalSound` — procedural audio components (garjan/ghurni)
- `VoiceSource`, `CreatureVoiceSource` — vocal synthesis components (svara/prani)
- `Cognition`, `NeuralState`, `CreatureBehavior` — behavior components (bodh/mastishk/jantu)
- `EmField`, `MaterialBody`, `ThermalBody`, `AeroSurface` — dynamics components
- `Physiology`, `Microbe`, `MetabolicProfile`, `PlantState` — biology components
- `ChemicalBody`, `GeologicalBody`, `RadioactiveSource` — chemistry components
- `CelestialBody`, `WeatherZone` — astronomy components
- `CultureProfile`, `StochasticSource` — world-building components
- `SpeechRequest`, `VocalizeRequest` — voice event types

#### Documentation
- Doc comments on all 403 public items (types, functions, fields, variants)
- 27 doc tests across core + all wiring modules (up from 2)
- 4 architectural decision records (ECS storage, TOML scenes, WASM sandbox, feature isolation)
- Threat model documenting security surface and mitigations
- Guides: usage patterns, testing strategy, performance tuning
- 6 runnable examples (physics, audio, scripting, multiplayer, behavior, dynamics)

#### Infrastructure
- Fuzz testing: 4 targets (scene loading, world operations, input, asset paths)
- Supply-chain verification via cargo-vet (`supply-chain/` + Makefile `vet` target)
- 4 new benchmark suites (dynamics, biology, science, voice) — 8 total
- README rewritten with badges, full architecture tree, 16-gate feature table
- Architecture overview updated for all 28 modules and 46 deps

### Changed
- **license** — GPL-3.0 → GPL-3.0-only (SPDX-correct) across Cargo.toml, README, CLAUDE.md, deny.toml
- **feature `personality`** → renamed to **`behavior`** (now includes bodh, mastishk, jantu)
- **feature `acoustics`** → folded into **`audio`** (goonj now part of audio gate)
- **deps** — all AGNOS crates updated to 1.x stable (hisab 1.4, impetus 1.3, soorat 1.0, etc.)
- **deps** — criterion 0.5 → 0.8 (migrated `criterion::black_box` → `std::hint::black_box`)
- **deps** — toml 0.8 → 1.1, reqwest 0.12 → 0.13
- **deny.toml** — removed deprecated `GPL-3.0` SPDX, removed stale RUSTSEC-2024-0436 advisory ignore, trimmed unused license allowances

### Fixed
- **audio** — eliminated `unwrap()` in `apply_trigger` (replaced with safe `if let` chain)

### Security
- **scripting** — path validation on WASM loading (canonicalization + cwd boundary check)
- **scripting** — bounded message buffers (MAX_SCRIPT_MESSAGES = 1024)
- **assets** — path traversal protection (reject `..` components, validate canonicalized paths)
- **assets** — file size limit before loading (MAX_ASSET_FILE_SIZE = 256 MB)
- **scene** — TOML input size limit (MAX_SCENE_TOML_SIZE = 10 MB)
- **network** — bounded inbox/outbox (MAX_INBOX_SIZE = MAX_OUTBOX_SIZE = 4096)
- **network** — bounded dedup set with auto-trim (MAX_DEDUP_ENTRIES = 16384)
- **network** — message field validation (node ID length, entity list size, payload size)
- **network** — documented authentication requirements for PlayerJoin/PlayerLeave

### Quality
- 84.03% test coverage (2237/2662 lines) — above 80% target
- 587 unit tests + 27 doc tests — 0 failures
- 8 benchmark suites across all feature domains
- All 16 feature gates compile independently — zero cross-gate leaks
- Clean: fmt, clippy (-D warnings), docs (-W missing_docs), deny, audit

## [0.26.3] - 2026-03-26

### Added
- **acoustics** — Goonj 1.0 integration via new `acoustics` feature flag
  - `AcousticsEngine` resource: BVH-accelerated occlusion queries, distance attenuation, Doppler shift, atmospheric absorption
  - `RoomAcoustics` component: room geometry/materials with cached RT60
  - `AcousticSource` component: directivity patterns (omni, cardioid, supercardioid, tabulated)
  - `AcousticPortal` component: frequency-dependent sound transmission through openings
  - `WallTransmission` component: mass-law transmission loss through walls
  - `ReverbProcessor` resource: FDN-based real-time late reverberation
  - Re-exports: impulse response generation, ambisonics encoding (B-Format/HOA), coupled room decay, diffraction, materials

### Changed
- **deps** — Switched raasta, pravash, soorat from local path deps to crates.io versions
- **deps** — Pinned kavach to 1.0.1 (fixes `ExternalizationGate` compile error without `process` feature)

## [0.23.3] - 2026-03-23

### Added

#### Engine Core
- ECS world with generational entity allocator (u64: generation + index).
- Vec-arena component storage — O(1) access by entity index (replaced HashMap).
- Cached entity count (O(1)), `Entity::from_id()`, `has_component<T>()`.
- Singleton resources with tick-based change detection (`is_resource_changed`, `clear_resource_changed`).
- `GameClock` with fixed timestep + variable render, accumulator pattern.
- Typed `EventBus` (publish/drain by type).
- `System` trait + `SystemStage` enum (Input → Physics → GameLogic → Render).
- `Scheduler` — stage-ordered system execution, `FnSystem` closure wrapper.

#### Scene
- TOML scene format with entities, position, light, tags, materials, sound, physics.
- `Parent`/`Children` components with hierarchy helpers (`set_parent`, `remove_parent`).
- Recursive child spawning from TOML (`[[entities.children]]`).
- `PrefabDef` templates with inheritance (`[[prefabs]]` + `prefab = "name"`).
- `Material` component (color, texture path).
- `PhysicsDef`/`ColliderDef` for TOML-driven physics spawning (ball/box/capsule/segment).
- `SoundDef` for TOML-driven audio sources.
- `skip_serializing_if` on optional/empty fields for clean TOML output.
- `PartialEq` on `SceneDefinition`, `EntityDef`, `RenderConfig`.

#### Input
- Full `KeyCode` enum (A-Z, digits, arrows, modifiers, F-keys, punctuation).
- `MouseButton` with edge-triggered queries (`is_mouse_button_just_pressed/released`).
- Scroll accumulation, mouse position tracking.
- Serde roundtrip for all input event variants.

#### Rendering
- `Renderer` trait (init, begin_frame, submit, end_frame, shutdown).
- `Camera` with view/projection matrices, `OrbitController`, `FlyController`, `FollowController`.
- `NullRenderer` for headless testing.
- `SooratRenderer` — GPU-accelerated renderer via soorat (`rendering` feature).
- Full soorat re-export: sprites, meshes, PBR materials, shadows, post-processing, skeletal animation, debug lines, terrain, text, UI, render targets, lights.

#### Audio (`audio` feature)
- dhvani `AudioEngine` resource with graph + clock.
- `SoundSource` component with builder API.
- `AudioListener` component, spatial gain/pan calculations.
- `SoundTrigger` component with collision/action → sound mapping.
- `process_sound_triggers()` system with EventBus integration.

#### Physics (`physics` feature)
- impetus `PhysicsEngine` resource with body/collider registration.
- `RigidBody`, `Collider`, `Velocity`, `PhysicsPosition` components.
- `physics_step()` system — step simulation, sync positions, publish collision events.
- `raycast()` returning `RaycastHit` with entity mapping.
- `debug_shapes()` — wireframe DebugShape generation (Circle/Box/Capsule/Segment).
- `spawn_particle()` for impetus particle integration.
- `physics-3d` feature — impetus 3D backend, segment/convex hull colliders.
- Collider-to-entity reverse HashMap (O(1) collision event lookup).

#### Scripting (`scripting` feature)
- `Script` component (WASM source, enabled, JSON state).
- `ScriptEngine` resource with inbox/outbox messaging and frame counters.
- kavach WASM execution — wasmtime + fuel metering + timeout.
- `run_scripts()` — auto-detects .wasm sources, kavach execution, fallback to message state.

#### Multiplayer (`multiplayer` feature)
- majra `NetState` resource with Relay, node identity, peer management.
- `NetRole` (Server/Client), `NetOwner` component, `Replicated` marker.
- `NetMessage` enum (StateSnapshot, StateDelta, InputReplication, PlayerJoin/Leave).
- `build_snapshot()`, `build_delta()` (adaptive linear/HashMap), `apply_snapshot()`, `apply_delta()`.
- `InputMessage` for input replication.

#### AI (`ai` feature)
- `DaimonClient` for agent registration, heartbeat, hoosh LLM inference.
- `DaimonConfig` with configurable endpoints.

#### Hot Reload
- `FileWatcher` — polling-based mtime change detection.
- `SceneReloader` — load + watch, auto-despawn/respawn on file change.
- `ShaderReloader` — watches .wgsl files, publishes `ShaderChanged` events.
- `apply_scene_diff()` — in-place scene updates (add/remove/update by name).

#### Profiler
- `FrameProfiler` — per-system timing, EMA averages, slow frame detection.
- `time_system()` closure-based timing, frame history, FPS calculation.

#### Asset Pipeline
- `AssetRegistry` — path → typed `AssetHandle` mapping.
- `AssetType` auto-inference from file extension (Texture/Sound/Scene/Shader/Model/Script).
- Hot reload integration via `FileWatcher`, dirty tracking.

#### Examples
- `examples/scene_loader.rs` — load TOML scene, walk hierarchy, print entity tree.
- `examples/game_loop.rs` — scheduler, input, profiling, player movement.

### Changed
- **Breaking:** Flattened from workspace (6 crates) to single crate with feature flags.
- **Breaking:** Component storage: HashMap → Vec arena (O(1) access by entity index).
- **Breaking:** `glam` replaced with `hisab` (hisab re-exports glam types).
- Resource storage consolidated: 3 HashMaps → 1 (ResourceEntry with integrated change tracking).
- Mouse buttons now have edge-triggered queries.
- `Entity::from_id(u64)` added for safe reconstruction.
- `World::has_component<T>()` added.
- Benchmark target requires `rendering` feature (`required-features`).

### Fixed
- `spatial_gain` overflow — negative distance produced gain > 1.0.
- `SoundTrigger.source` ignored by trigger processor.
- Entity generation bug in `run_scripts` (hardcoded generation 0).
- `run_scripts` never called `record_exec()`.
- `is_resource_changed` false for newly inserted resources at tick 0.
- Redundant `LightComponent` double-lookup in CLI.
- `set_parent` self-parenting now rejected with error.
- `watch_directory` skips bad entries instead of failing.
- `render_target.rs` — removed panicking `unwrap()` in GPU readback.
- `apply_trigger` — compare kind before cloning (avoid unnecessary String allocation).
- `apply_scene_diff` — uses `spawn_entity_def` directly (avoids temporary SceneDefinition allocation).
- Tokio runtime reused across `exec_wasm` calls (was creating per-call).

### Performance
- `get_component`: 33ns → 14ns (2.4x faster, Vec arena).
- `insert_component`: 50ns → 30ns (1.7x faster).
- `spawn_100_entities`: 11.3µs → 5.0µs (2.3x faster).
- `iterate_components` (1000 entities): 39µs → 3.5µs (11x faster).
- `entity_count`: O(n) → O(1) (0.24ns).
- `get_resource_mut`: 27ns → 14ns (consolidated ResourceEntry).

## [0.1.0] - 2026-03-22

### Added
- Initial scaffold with workspace architecture (6 crates).
- ECS world, generational entity allocator, typed component storage.
- TOML scene format, input handling, renderer trait.
- Impetus physics bridge, daimon AI client, CLI.
