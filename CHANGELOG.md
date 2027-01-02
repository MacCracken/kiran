# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]

## [2.2.0] - 2027-01-02

Menus, and texts over the picture, said by a level and working without a program; scenes that a program puts together; and newer libraries, among them an impetus in which crates come to rest. A 3D level in which something touches goes another way than in 2.1.0, by little for most; no level and no game has to be changed.

### Breaking
- **physics** — impetus 2.1.2: **in three dimensions what is flat lies flat.** A crate comes to rest, also after a nudge; a tower of ten stands; a crate holds against a push as its friction says, where it held a third of that; and lifts carry who sleeps on them, in 2D as well. So a 3D level in which something touches goes another way than in 2.1.0, by little for most. Migration: no level and no code has to be changed. Whoever holds a 3D game to keys or numbers that were written down writes them down anew, as the third round of Ebbpost was; worlds in which nothing touches give the same bits. It takes more time while crates settle: a step with 100 of them in towers of five takes 2.6 ms in the first second, where it was 1.3, and 1.4 ms in the fourth, where it was 1.3; one by one 1.9 and 1.4 ms, where it was 1.1 and 1.0 (the lowest of six runs each, in turns, on a Ryzen 7 5800H at a load of 5). Balls take what they took

### Added
- **scene** — menus and texts over the picture ([ADR 039](docs/adr/039-menus-and-texts-over-the-picture.md), [guide](docs/guides/levels.md#texts-and-menus-kiran-menus)): the words `text`, `menu`, `button`, `slider` and `tick`. A button goes on, begins the level again, quits, opens another menu or goes to another level without any program behind it. New bundle: `kiran-menus`, on dhancha, rekha and sadish, for Linux and AGNOS
- **scene** — scenes that a program puts together ([guide](docs/guides/levels.md#a-level-that-a-program-puts-together)), as 1.1.0's `SceneDefinition` could be: `kiran_scene_new`, `kiran_scene_add`, `kiran_scene_add_prefab`, `kiran_scene_use`, `_tag`, `_note`, `_place`, `_turn`, `_size`, and `kiran_scene_say` for every other word of a level. joshua asked for it
- **world** — values by their names, `kiran_value_set`, `kiran_value_say` and `kiran_value`: a text says them in `{}`, and sliders and ticks set them. `volume` is how loud everything is
- **program** — `kiran-play` shows the menus of a level, and goes from one level to the next when they ask for it
- **examples** — Ebbpost says at the top of the picture what there is to do and how long the tide is out, and Escape opens its menu
- **render** — `kiran_shelf_put` and `kiran_shelf_take`: pictures of a program's own beside those from files

### Changed
- **input** — Escape opens the menu of a level that has one for it. In all others it gives the mouse back, as before
- **scene** — in TOML the note of an entity can be called `note`. `text` in quotes is still one
- **scripts** — a program for the graphics card is compiled without its comments (`scripts/lean.py`), which were 9.6 of the 22.9 MB of `kiran-play`. It is the same to the byte
- **wear** — how hard two have met is asked of impetus (`contact`), also of two that part again within a step, where kiran took the direction from their speeds
- **deps** — nine libraries are new, all on the same cyrius: hisab 3.7.2, dhvani 2.12.11, garjan 2.9.3, shravan 2.12.11, soorat 2.6.0, chitra 1.6.0, ranga 2.5.3, bhava 3.2.3 and badal 2.3.0. kiran's sounds and numbers are what they were, and its pictures pass the same checks. A game that calls them itself reads their changelogs: garjan's `rng_seed` is `rng_reseed` now, so that a game can have tyche beside it, as joshua does; and some results of bhava, ranga and dhvani move in their last digits
- **render** — whether a file is a picture is asked in one way, by the game and by `kiran check`: PNG, JPEG, GIF or BMP. chitra reads icons since 1.6.0, and kiran takes none, as before
- **docs** — [how large a game can be](docs/guides/making-a-game.md#how-large-a-game-can-be) is measured anew, and [what has to come along with one](docs/guides/making-a-game.md#what-has-to-come-along-with-a-game): with sound files and with voices there are texts of others' licenses

## [2.1.0] - 2027-01-01

A game that runs: a loop, bodies and entities in one place, events for several systems, a camera and a player from a level, a loudspeaker, and two programs that play a level, one of them in a window. [Ebbpost](docs/examples/ebbpost/README.md) is a small game made of it.

### Breaking
- **program** — `kiran run LEVEL` plays a level, and no longer lists who is in it. Migration: whoever reads that list calls `kiran show LEVEL`, which says the same words

### Added
- **program** — `kiran run LEVEL --seconds 5` plays a level without a window, 10 s if nobody says how long, and tells who has met whom, when, and who is somewhere else than before. The same level gives the same lines on every machine. Bodies move in it, in three dimensions; what else a level says is passed over, and it says so. The program has 0.8 MB, where it was 0.3
- **world** — the loop of a game ([ADR 031](docs/adr/031-the-loop-of-a-game.md), [guide](docs/guides/making-a-game.md#the-loop)). `kiran_game_start` gives a world one, `kiran_game_frame` plays a frame, and `kiran_game_play` so many steps without a window. Input, physics and rules run in steps that are all alike, and rendering once for each picture, so a game goes the same way to the last bit however its pictures fall. `kiran_game_input` takes what the player does, and `kiran_game_pause`, `kiran_game_ahead` and `kiran_game_stop` are for editors and menus
- **physics** — a body and its entity in one place ([ADR 030](docs/adr/030-a-body-and-its-entity-in-one-place.md), [guide](docs/guides/making-a-game.md#where-a-body-is)). `kiran_bodies_play` joins them to the loop: a step moves the entity with its body, an entity that the game moves takes its body along, walls and lifts go with what they hang on, and between two steps everything is drawn on its way. `kiran_bodies_step`, `kiran_bodies_show` and `kiran_bodies_settle` are for loops of one's own. In two dimensions and in three
- **scene** — a camera that goes along behind somebody ([ADR 033](docs/adr/033-a-camera-that-goes-along.md), [guide](docs/guides/levels.md#whom-a-camera-goes-along-with-the-core-in-kirans-loop)): `follow = { of = "Player", distance = 6, height = 2.5, lag = 0.15, turn_lag = 0.3, farthest = 10 }` beside `camera`. It turns with them or stays on one side, has lags in seconds for the way, the height and the turn, and comes closer before a wall. kiran's loop moves it; `KiranFollow` stays for cameras in code
- **audio** — a loudspeaker ([ADR 034](docs/adr/034-a-loudspeaker-beside-the-game.md)): `kiran_loudspeaker_start` brings the sound of a game to the sound card, by vani, on Linux. A thread feeds it, so a long frame doesn't click. It takes an output that can be heard: a jack with something in it, or else a screen with loudspeakers, and none that is muted. When the card is taken, muted or not there the game goes on in silence, `kiran_loudspeaker_why` says why, and it is asked for again every second. New bundle: `kiran-loudspeaker`
- **audio** — sound files that other threads read while the game goes on ([ADR 035](docs/adr/035-files-that-are-read-beside-the-game.md)): after `kiran_audio_read_behind` a sound that isn't there yet begins as soon as it is. The longest picture while a minute of FLAC is read for the first time takes 0.19 ms, where it was 637 (Ryzen 7 5800H, three runs each). `kiran_audio_ready` reads all that a level has before it begins
- **asset** — `kiran_loader_poll_in` lets the threads of a `KiranJobs` read files, and waits for none
- **audio** — `kiran_audio_play` makes the sound in the steps of kiran's loop, for a loudspeaker, a file or nobody. So a game goes the same way whether it is heard or not
- **camera** — what is under a pixel, and where a place is on the picture ([ADR 036](docs/adr/036-what-is-under-a-pixel.md)), taken over from salai: `kiran_sight_point`, `kiran_sight_line`, `kiran_sight_sees`, `kiran_sight_ray`, `kiran_sight_hit` and `kiran_sight_nearest`. Each number is the f32 nearest to the exact one, however far away the camera is
- **examples** — [Ebbpost](docs/examples/ebbpost/README.md), a small game in three rounds: letters have to be brought across the flats before the tide is back. It is played in a window, and by written down keys without one, to the same bits on every target
- **program** — `kiran-play LEVEL` plays a level in a window, with sound, keys and the mouse, on Wayland and x86_64 ([ADR 038](docs/adr/038-a-level-that-is-played-in-a-window.md), [guide](docs/guides/graphics.md#play-a-level)). With `--steps N --picture FILE.png` it plays without one and draws what there is then. It is built by `scripts/graphics.sh --play`
- **input** — what happens in a window of cylander's, for the game in it: `kiran_window_pump`. Escape gives the mouse back and a click takes it again, another window pauses the game, and F11 fills the screen. New bundle `kiran-window` and feature `window`, with cylander 0.5.0, setu 0.13.0 and takhti 0.1.0
- **scene** — who is played ([ADR 037](docs/adr/037-whom-keys-and-mouse-move.md), [guide](docs/guides/levels.md#who-is-played-the-core-in-kirans-loop)): `player = { speed = 4, run = 7, jump = 1.2, turn = 0.1 }` on a figure. W, A, S, D or the arrows walk, shift runs, space jumps and the mouse turns. With physics in two or three dimensions walls stop it, crates give way, and what moves under its feet takes it along
- **world** — `kiran_read` and a `KiranReader`: several systems hear of the same event. `kiran_events_next_frame` lets old ones go, which the loop does. `kiran_drain` takes events away, as before
- **world** — `kiran_clock_part` says how far the next step is due
- **scene** — `kiran_scene_save_from` saves a level with its description and its prefabs ([ADR 032](docs/adr/032-a-level-that-is-saved-keeps-its-prefabs.md)). Whoever is made of a prefab says only what is different from it, and a level that nobody has touched comes back in its own words. `kiran_scene_describe` gives an editor the same as a record. `kiran_scene_save` writes everybody in full, as before
- **oracle** — references for what is seen of a body between two steps, in 2D and 3D, for the clock's part of a step, for a camera that follows, and for what is under a pixel

### Changed
- **scene** — when `kiran_scene_update` has nothing new to say of somebody's body, they stay where they are, as their body always did. They were put back to where the scene has them, and the two parted. Migration: nothing; who is to go back gets their place from the game
- **audio** — in the loop sounds no longer take the collisions that they hear away from the game's own rules
- **examples** — [`first_game`](docs/examples/first_game.cyr) and [`game_loop`](docs/examples/game_loop.cyr) use the loop

### Fixed
- **asset** — kiran compiles for AGNOS. A path has to begin in the working directory there, and may have no link on it, as AGNOS doesn't say where an open file really is. A file's time has whole seconds there, so of two changes within one second the watcher sees the second only when the size is another one. It was compiled, and hasn't run there yet
- **physics** — what a game writes back after a step that had no memory counts. A body that it had moved before that step, and then put back to where it was, stayed where the step had got it

## [2.0.3] - 2027-01-01

Faster frames, with the same bits as before. A game needs no change.

### Performance
The numbers are the lowest average of six runs each of 2.0.2 and this, in turns on a Ryzen 7 5800H with a load of 15 to 20 from other work ([all of them](docs/development/speed.md#what-203-has-changed)).

- **world** — `kiran_propagate_transforms` works out only who has moved, and what hangs on them: 1,000 entities that stand still take 169 µs, where it was 534. When all of them move it is as before, 561 µs. `kiran_transform_matrix` takes 145 ns, where it was 212
- **render** — a camera's matrix takes 0.53 µs, where it was 6.5, and what it sees 0.76 µs, where it was 4.2: f64s with a bound settle nearly all of them, and the exact way only the rest. `kiran_box_is_visible` takes 98 ns for a box, where it was 344
- **render** — 100 pictures in a frame take 6.5 µs, where it was 11.2
- **animation** — a figure that goes over into another animation takes 0.40 µs, where it was 0.63, and one that plays takes 0.18 µs, where it was 0.23. Exact sums are added up and rounded faster, also for whatever else has them

### Fixed
- **world** — who takes kiran's count of rounds out of a world, as `kiran_remove_resource` can since 2.0.2, no longer leaves entities where they were: everybody gets a new place

## [2.0.2] - 2026-12-31

Levels that change: a game goes on while its level is written, `kiran check` finds a word that nobody knows and a file that isn't there, and a resource can be taken out of a running world. What behaves differently is under Changed, with what a program has to do for it.

### Added
- **world** — `kiran_remove_resource` takes a resource away, or moves it out. kiran's own can go as well: all else goes on, and its `start` begins it anew
- **scene** — words of a game's or an editor's own in a level, which begin with an underscore: `_score = 5`. kiran leaves them alone and saves them again; `kiran_scene_own` has those of an entity
- **scene** — `kiran check` tells of words that it doesn't know, with the nearest one: "there is no such word: positoin (position?)" (C118). Loading goes on as before, and says so in the log
- **scene** — `kiran check` looks for the models, pictures, sounds and films of a level, and no longer only for its scripts, and says by the first bytes when a file is something else

### Changed
- **reload** — when the file of a level changes, only what it says differently changes in the world (C116, [ADR 029](docs/adr/029-a-level-that-changes-while-it-runs.md)). All entities were made anew: a guard was back where he had begun, and a coin that was found lay there again. Migration: nothing; to begin a level anew, load it once more
- **reload**, **scene** — what the game has hung on an entity of a level goes with it, where it stayed without a parent (C117). Migration: take off what is to stay, with `kiran_remove_parent`, before you take the entity out of the level
- **oracle** — its reference for temperatures knows that nothing is colder than 0 K, as kiran's climates always did

### Fixed
- **models** — an animation that loops for days goes on as smoothly as in its first second. After six days its picture jerked in steps of 0.06 s, and after a year it stood still for 2 s at a time
- **render** — `kiran_stage_start` makes a new `KiranShelf` when only that is missing

## [2.0.1] - 2026-12-31

Nothing piles up any more: not the steps after a long frame, not the pictures and models of levels that are over, nor the messages for one script. What behaves differently is under Changed, with what a program has to do for it.

### Added
- **render** — `kiran_stage_tidy(world)` lets all models and pictures go that no entity has any more, from memory and from the graphics card: for a change of level. A hundred levels one after the other take no more memory than the first three
- **world** — `kiran_clock_set_most` says how much of a long frame counts, and `clock.counted` how much did

### Changed
- **render** — when the 1 GB for pictures or for models is full, what nobody has shown for the longest time goes by itself. New ones weren't seen before. What had no room comes as soon as there is some
- **scripts** — for one entity at most as many messages wait as there are free places, 512 when there are no others. A script that was told something in every frame could fill all of them, and no other could be told anything
- **world** — a frame that took longer than a quarter of a second counts for no more than that: 15 steps of 1/60 s (C115). After a night of standby a game goes on at once, where it had 1.7 million steps to do, and one that is too slow for its machine doesn't fall further behind. `clock.counted` says how much counts, and `delta` and `elapsed` still have all of it. Migration: a program that lets more time pass at once on purpose calls `kiran_clock_set_most(clock, F64_INFINITY, &err)`
- **ci** — the workflows use the latest stable releases of their actions: checkout 7.0.1, upload-artifact 7.0.2, download-artifact 8.0.2 and action-gh-release 3.1.1, each held to its commit
- **deps** — soorat 2.4.2, shabda 3.6.1 and dhvani 2.12.9. A model file that asks for more work than its size allows is refused, where 368 bytes could stop a game for 10 s; of 480 models none is. dhvani's resampler begins anywhere now, so kiran no longer sets its private counters
- **gates** — a suite that runs scripts is repeated when it has failed since `wasmtime.exe` crashed beside it in Wine, and the gate says so. Without kiran that happened 4 times in 856 runs on a busy machine, and never in 1,460 on a real Windows
- **docs** — the [roadmap](docs/development/roadmap.md) has only what is open, each item in one release up to 2.9.0. New on it are the loudspeaker of 2.1.0, what the audit has left, and what ayatsuri, tawami and hada bring

### Fixed
- **fluids**, **network**, **scripts** — a step of the water, a message and an answer left 96 bytes behind each that nobody could give back: 20 MB in an hour of water. A sentence, a question and a sound that is read still do
- **voice** — without memory for the first voices of a program `kiran_voices_start` and `kiran_voices_language` give an error, where the program ended. Both belong in front of its first thread: after that a library can still end it

## [2.0.0] - 2026-12-31

kiran in [Cyrius](https://github.com/MacCracken/cyrius). All of the Rust crate 1.1.0 is there, each number within one unit in the last place of the exact result, and the same bits on x86_64, ARM and Windows ([ADR 005](docs/adr/005-cyrius-port.md), [ADR 006](docs/adr/006-one-error-limit.md)). Much of what 1.1.0 only calculated now happens by itself. How it came about, phase by phase, is in [state.md](docs/development/state.md).

### Breaking

[From 1.1.0 to 2.0.0](docs/guides/from-1.1.0.md) is the migration guide, and the [ledger](docs/development/ledger.md#public-items) says what each public name is called now.

- **kiran is a Cyrius library.** A game lists it by its git tag in `cyrius.cyml`. The crate 1.1.0 stays on crates.io and gets no more releases
- **Each feature is a bundle** in `dist/`, and there is no `full`: a program that large doesn't compile ([what fits](docs/guides/making-a-game.md#how-large-a-game-can-be)). kiran no longer re-exports its libraries
- **`Position` is gone.** An entity from a level has a `KiranTransform`, seen from the one that it hangs on (C77). Migration: read its `position`, or the `KiranGlobalTransform` for the place in the world
- **What a prefab says is a default** (C76): an entity that says `position = [0, 0, 0]` is there. Migration: leave the line out to take the prefab's
- **A level's file ends with `.toml` or `.cyml`**
- **Messages between machines are others** (C99), so 1.1.0 and 2.0.0 don't understand each other
- **A camera that follows somebody** goes by the time and not by the frame rate (C1). Migration: at 60 frames a second a `smoothing` of 5.22 comes as near as 5 did
- **An animation begins along with its blend** (C79), and one that plays once stops at its end (C78). Migration: take the blend's length off times that were set by the old beginning
- **How far to the side a sound is** goes by its direction and not by metres (C88). `kiran_audio_pan` still gives the old number. A sound that has ended isn't `playing` any more, and one of a level that loops begins by itself (C87, C89)
- **The front of an acoustic source** turns with its entity (C91)
- **A script's memory is limited**, and so are its steps, by the same number on every machine (C103)
- **`AnimState::tick` is two calls**, `kiran_anim_tick` and `kiran_anim_playback`. **`FrameArena` is gone**: the stdlib's arena does the same

### Added

- **levels** — a second format, [CYML](docs/guides/levels.md): a list with a text for each entity. Both can say `turn`, `size`, and 27 more words, from `room` and `voice` to `climate`. A world can be saved as either, and a file that changes is brought into the running world
- **physics** — bodies that turn freely in 3D (C83), stand where their entity does and are as large (C81), and can say what they weigh. `kiran-fluids` and `kiran-fluid-bodies`: taps pour, and what is lighter than water floats (C84, C85)
- **navigation** — people walk along their paths, step aside for each other, and stop at walls (C86)
- **sound** — kiran makes the finished sound of a world (C87): files, rain, wind, fire, water and machines, rooms that echo, walls that muffle, doors, and what goes past changes its pitch (C90)
- **voices** — figures say any text in six languages, and wolves howl (C92)
- **films** — their time goes on and their sound is heard (C93); pictures come later
- **drawing** — all that is visible in a world with one call (C94): glTF models, figures that move, light and shadow of suns, lamps and spotlights, pictures, colour grading and filters (C95 to C97). `kiran-show` looks at a level or a model
- **several machines** — a connection over UDP that keeps what is `shared` in step, with prediction, and messages that arrive once and in order (C100)
- **scripts** — WebAssembly modules that are told what has happened, and answer with a state, messages and commands, beside the game (C101, C102)
- **language models** — figures that are asked and answer some seconds later, by hoosh (C106)
- **moods and drives** — feelings that fade and are put into words (C107), animals that get hungry, tired and afraid, and a brain for whoever wants one
- **heat, blows and wings** — ice melts, glass breaks when it falls far enough, planes carry
- **what lives and what decays** — plants grow by the light of the year (C108), germs multiply (C109), what is radioactive gets weaker (C110), runners tire (C111)
- **the sky** — planets and moons go round (C112), the sun crosses the sky by date and latitude, and weather is felt, heard and acts on heat, wings, bodies and plants (C113)
- **chance** — sources of chance draw numbers, the same for the same seed (C114)
- **time** — one speed for all that is slower than a game, and a date and a place for the world
- **documents** — [making a game](docs/guides/making-a-game.md), [levels](docs/guides/levels.md), eight more guides, a [reference](docs/reference/README.md) of every call, nine [examples](docs/examples/), and 28 [decisions](docs/adr/)

### Changed

- **What is right** is exact mathematics and cited sources. Every place where 1.1.0 gave something else is in the [register of conflicts](docs/development/conflicts.md), 114 of them with both values
- **Sums that go on for hours don't drift** ([ADR 008](docs/adr/008-exact-running-sums.md)): the clock after an hour at 144 frames a second is at 3600 s (C14), and a second in steps of 1/60 has 60 of them (C2)
- **Errors name what is wrong**: `entity 'table/lamp': there is no such prefab: lmap`, and a file's with its line
- `kiran check` finds more, looks for the scripts that a level names (not yet for models, pictures, sounds and films), and counts what entities have from their prefabs (C80)

### Security

- The [audit](docs/audit/2026-12-31-audit.md) before this release, and the [threat model](docs/development/threat-model.md)
- Levels, models, sounds, films, scripts and packets have limits for their size, their depth and the time that they take, and 39 fuzzers for what they contain
- A path is checked by asking the system where the file really is, and never by connecting to another machine
- Scripts run in a sandbox outside of the game, with nothing of the player's files or network
- Releases are built by a job that can't write to the repository, with an installer that is held to its version

### Performance

[Every one of 1.1.0's 119 benchmarks](docs/development/speed.md) has a counterpart. Of these, 17 are faster than in 1.1.0, 12 take up to 1.5 times as long, 58 up to 5 times and 32 longer: exact results cost time. What shows in a frame is still small: 1,000 entities find their places in 0.64 ms, 100 bodies make a step in 0.13 ms, and 32 sounds in a room are mixed in 0.86 ms for 21 ms of sound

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
