# Kiran Roadmap

> **Kiran** (Sanskrit: किरण — ray of light) — AI-native game engine for AGNOS

What comes after the port to Cyrius, by version. Where the port stands is in [state.md](state.md), and what is still to
come in it in the [port plan](kiran-port-plan.md). Known security gaps are in the [threat model](threat-model.md).

**Which version an item is in is a proposal** of 2026-12-29. The maintainer asked for the four items of 2.1.0 to 2.3.0
early in 2.x, and has yet to confirm the rest.

| Version | What it is about |
|---|---|
| [2.0.0](#200--the-port) | the port |
| [2.0.x](#20x--what-a-game-trips-over) | what a game trips over, each small |
| [2.1.0](#210--a-game-that-runs) | a game that runs: the loop, a window, input |
| [2.2.0](#220--menus-and-text) | menus and text in a running game |
| [2.3.0](#230--saving-a-running-game) | saving a running game, and recorded runs |
| [2.4.0](#240--for-whoever-makes-games) | for whoever makes games |
| [2.5.0](#250--several-machines-and-cores) | several machines and cores |
| [2.6.0](#260--better-models) | better models for sound, plants, bodies and colour |
| [2.x.x](#2xx--when-somebody-asks) | when somebody asks |

## 2.0.0 — The port

Done on 2026-12-31. Milestones M0 to M11 of the [port plan](kiran-port-plan.md#6-milestones-and-phases). Three limits of 1.1.0 are settled on
the way there:

- [x] **3D body rotation** — impetus exposed rotation about the z axis only. Phase 6.2 (2026-12-29).
- [x] **WASM sandbox** — kavach 1.0.1, its last Rust release, required wasmtime 42, which has open security advisories
      and gets no more fixes. kavach 3.14 starts whatever `wasmtime` is installed, on Linux. Phase 9.2 (2026-12-30).
- [x] **Script input and output** — a module could not receive the message or state it is run for, nor return a new
      state, and its memory was not limited. Phase 9.2 (2026-12-30, [ADR 023](../adr/023-scripts-that-answer.md)).

salai and joshua waited for 2.0.0. The maintainer plans both now, in their own repositories.

## 2.0.x — What a game trips over

Each stands on its own, and comes when it is done.

- [ ] **Events for several systems** — draining consumes events, so only one system can read a type
      of event. Audio triggers and game logic compete for collision events.
- [ ] **One place for a body** — a `KiranBodyPlace` is separate from the `KiranTransform`, as in 1.1.0;
      games copy it themselves, to draw a body where it has got to and before a scene is saved. Bodies on
      a table that the game moves are the same question ([ADR 013](../adr/013-bodies-from-a-scene.md)). So are bodies on
      other machines, which have to follow the entity instead ([guide](../guides/multiplayer.md#bodies)).
- [ ] **A cap on fixed steps** — `KiranClock` has none after a long frame, as in 1.1.0, so a game that is
      slow once can fall further behind with every frame.
- [ ] **Resources that go** — a resource of the world can be replaced but not removed.
- [ ] **What nobody shows any more goes** — pictures and models stay on the shelf until it goes itself, up to its limits of
      1 GB each. A game with many levels should be able to let go what no entity uses
      ([audit](../audit/2026-12-31-audit.md#what-is-left)).
- [ ] **Hot reload** — an entity that the game attached to a replaced one stays, but
      without a parent.
- [ ] **Faster frames** — what is slower than in 1.1.0 and shows in a large level, the most of a frame first.
      All 119 pairs of numbers are in [speed](speed.md).
  - **Places in the world**: 0.60 ms for 1,000 entities, 3.6 times as long. Only those that have moved, and what
    hangs on them, need new ones.
  - **What the camera sees**: 0.37 ms for 1,000 boxes, 11 times as long. f64s with a bound would settle nearly all
    of them, and the exact way only those at the very edge.
  - **Pictures on the screen**: 0.13 ms for 1,000, 8 times as long, and menus (2.2.0) will have many.
  - **Animations that go over into another**: 0.06 ms for 100 figures, 90 times as long.
  - **Cameras**: 7 µs for the matrix, as all of it is worked out without any error first. f64s with a bound, as for
    transforms, would do it nearly always. The ones that follow, fly or orbit take 2.5 to 5 µs, up to 1,500 times as
    long as in 1.1.0, and still nothing that a game with one camera notices.
- [ ] **An animation that loops for days** — its time is an f32 since its beginning, as in 1.1.0. After six
      days that has steps of 0.06 s, and the picture jerks. The exact time is there; with a clip's length
      it could be told within the clip.

## 2.1.0 — A game that runs

*Done when* a small game opens a window, is played with keys and mouse, and the same game runs without a window and
gives the same bits.

- [ ] **The game loop** — `kiran run` only loads a scene and says what is there. Clock, input, scheduler and
      renderer are there, and nothing ties them together.
  - It works **without a window from the start**: joshua runs games without a screen.
  - salai's play button uses **the same loop**, so another program has to be able to drive it, pause it and stop it.
  - `kiran run` then plays the scene, and what it says today becomes a word of its own.
- [ ] **A window and its input** — nothing feeds `KiranInput` from a real window.
  - Whoever has a window of their own, as salai does, **hands its input to the game**. `KiranInput` takes events
    from anybody, and keys by their HID usages, which cylander, setu and bhumi send.
  - **Open**: who makes the window that soorat draws on. soorat takes one from the application, as libwayland's
    `wl_display` and `wl_surface`. cylander opens a window on Wayland and AGNOS with keys and pointer, but speaks
    Wayland by itself, without libwayland, and takes finished pixels.
  - **Open**: gamepads. `KiranInput` knows them, and no library here reads one.
- [ ] **Files that are read in the background** — `kiran_loader_poll` reads in the thread that asks, as
      in 1.1.0, so a large file holds up its frame. The job pool could read them meanwhile.

## 2.2.0 — Menus and text

*Done when* a game shows a menu that is worked with keys and mouse, and a line of text that changes in every frame.

- [ ] **Menus and text in a running game** — salai lays them out, and kiran shows them. To be decided first, from
      what is there:
  - soorat has panels and labels as sprites, and text of a bitmap font with characters of one width. It has no
    input for them, and no layout.
  - dhancha has widgets, layout, focus and text with rekha's scalable faces. It is made for desktop programs: it
    draws into a surface of its own, and speaks to AGNOS's compositor and not to Wayland.

It needs the window and the input of 2.1.0.

## 2.3.0 — Saving a running game

*Done when* a game that is saved in the middle, and loaded by another process, goes on to the same bits as one that was
never stopped.

- [ ] **Saving a running game** — a scene can be saved, and that is something else: a game has components of its own,
      a clock, bodies and sounds. impetus can already save and restore a whole world. What kiran adds up without any error
      has to keep more than the numbers that are read from it.
- [ ] **Recorded runs** — store the poses of every fixed step and read them at any step
      or between two, for replays, debugging and tests. Deterministic replay, [below](#2xx--when-somebody-asks), would
      build on this.

## 2.4.0 — For whoever makes games

- [ ] **Problems as JSON** — `kiran check --json` with entity path, field and message,
      so that salai and coding agents need not parse text.
- [ ] **Scene check that runs the scene** — `kiran check` only reads the file. Given a
      number of steps, it could also run physics without graphics and list bodies with
      non-finite positions, sudden jumps, or a fall out of the world. A game's systems
      live in its own code, so this is also needed as a library call that takes a world
      and a scheduler. It uses the loop of 2.1.0.
- [ ] **API catalog** — a generated, searchable list of functions with signature,
      description and example, for coding agents that write games.
- [ ] **More for scripts** — a move that takes some time, so that a door swings; a message when a level begins, when
      somebody touches the entity or comes near, and after some seconds, without a line in the game for each; and scripts
      on Windows, with a `wasmtime` that comes with the game. The last two wait for kavach (L60 of the port plan). What
      there is, is in [ADR 023](../adr/023-scripts-that-answer.md).
- [ ] **More for figures that are asked** — figures that remember the last things that were said; an answer that is spoken sentence by
      sentence while the rest is still coming; and one that sets off a script. What there is, is in
      [ADR 024](../adr/024-figures-that-are-asked.md).
- [ ] **The check looks for all files** — `kiran check` tells of a script that isn't there. A model, a picture, a sound and a
      film can be misspelled as well.
- [ ] **Prefab overrides** — an entity can't take a light, tags or a surface of its prefab
      away. Its place, turn and size it can set to anything since the port's phase 4.2.

## 2.5.0 — Several machines and cores

- [x] **Removed entities** — a `StateDelta` could not say that an entity is gone. Phase 9.1 (2026-12-30).
- [ ] **More of the network** — IPv6; games in the same network that find each other; a component that is sent by itself
      when it has changed, health for instance; and packets that nobody on their way can read. What there is, is in
      [ADR 022](../adr/022-several-machines.md).
- [ ] **Systems at the same time** — they run one after another. 1.1.0's
      `Scheduler::run_parallel` was reserved and did nothing; the port leaves it out. The result has to be the same
      for any number of threads, as the job pool's is.

## 2.6.0 — Better models

- [ ] **What 1.1.0 documents as simplified**, and the port keeps so: the nine models of the
      [port plan, §3.5](kiran-port-plan.md#35-simplified-models-ported-as-they-are-better-ones-for-later), from the speed of
      sound to the filter for clocks in a network. Each changes results, so each is a conflict of its own.

- [ ] **The natural fade** — a sound gets quieter in a straight line until its largest distance, as in 1.1.0. In air it
      is half as loud at twice the distance. That should become a choice for each sound: levels are tuned to the
      straight line (the maintainer, 2026-12-30).
- [ ] **Better interruptions** (the maintainer, 2026-12-30) — figures say what they are given one after the other, and one is cut off by
  setting its `speaking` to false. Later an urgent shout breaks in by itself, a figure can be interrupted by another one, and goes on
  afterwards with what it was going to say.
- [ ] **Voices that rise and fall** — a question ends higher and a statement lower. svara has the curves (`svara_prosody_from_pattern`) and
  shabda knows a question; neither uses them when a sentence is spoken, so every sentence is as even as the next.
- [ ] **Storms, voices and calls that sound better** (the maintainer, 2026-12-31: what there is, is fine for the port) — a storm is
      some 18 dB quieter than somebody who speaks, a wolf's growl keeps one pitch from beginning to end, and thunder is as strong
      a kilometre away as beside one, because rain would drown it.
- [ ] **Rooms that sound more like rooms** — high sounds fade before low ones; a cathedral is heard from outside; the air takes
      from what is far away; and a crate in the way counts, for whoever wants that. What there is, is in
      [ADR 017](../adr/017-rooms-that-are-heard.md).
- [ ] **Prefabs with a sound, a body or a room** — a torch that always crackles. A prefab can't have any of these, as in 1.1.0;
      a model, a picture and a light it can.
- [ ] **More water for the same time** — 500 drops are what a game at 60 frames a second can have on one core
      ([ADR 014](../adr/014-taps-and-things-that-float.md)). pravash has other methods, with a grid or by columns, that
      take fewer steps for a lake.
- [ ] **People who see walls and crates** — stepping aside knows only of other people, and a crate in the way isn't walked
      around ([ADR 015](../adr/015-people-who-walk.md)). raasta steers single walkers past obstacles, and finds ways anew
      when a map has changed.
- [ ] **Better pictures** — a sky that is more than a colour, and shadows of several suns. What there is, is in
      [ADR 020](../adr/020-levels-that-are-seen.md).
- [ ] **Trunks that grow** — what a plant collides with stays as large as when it is grown; and swimmers and fliers who get
      tired by laws of their own ([ADR 027](../adr/027-what-lives-and-what-decays.md)).
- [ ] **Weather that one sees** — rain and snow that fall, fog, a flash for lightning, a red sun in the evening, stars, and a moon
      that gives light. The numbers and the events are there ([ADR 028](../adr/028-planets-weather-and-chance.md)).
- [ ] **Soil that dries, and showers that come and go** — by the sun, the wind and how humid it is (FAO-56, which badal has). Until
      then rain only makes it wetter, and it rains as long as a level or a game says so.
- [ ] **Colder on a mountain** — a climate is as warm at every height; badal has the standard atmosphere.
- [ ] **Frames that leave nothing behind** — each arena that is made leaves 96 bytes in the stdlib's memory for good.
      What makes one in each frame should keep it instead, as `src/stage.cyr` does.
- [ ] **What breaks, in pieces** — whoever breaks is told, and what that looks like is the game's. And closer to what is real:
      stress by where something is hit, panes that bend, dents ([ADR 025](../adr/025-heat-blows-and-wings.md)).
- [ ] **Heat inside a thing, and air that gets warm** — a rod that is hot at one end, a room that a stove heats.
- [ ] **Wings that know of each other** — the air behind a wing goes down, and a tail is in it (pavan plans it, 2.2.x).
- [ ] **What floats, by its real shape** — a hull floats as the box around it, and water that hits a bow doesn't turn
      the boat.

## 2.x.x — When somebody asks

These come once a consumer (joshua, salai, or community) requests them:

- [ ] VR/XR support
- [ ] Deterministic replay / rollback netcode, on the recorded runs of 2.3.0
- [ ] GPU compute pipeline (particle systems, cloth, hair)
- [ ] **Hair on a figure** (asked for by the maintainer, 2026-12-30) — a component for it, once the libraries have it: how it moves
      is tawami's 0.7.0, where it grows and how it is combed ayatsuri's 0.7.0, and drawing it is in soorat since 2.3.0
      (`SrHairPipeline`; since 2.4.0 also with the light of single hairs). A ponytail as a chain of bones (ayatsuri's 8.2) needs no new drawing and can come first
- [ ] Procedural generation framework
- [ ] Editor protocol (for salai)
- [ ] The pictures of films, once tarang is ported. Their time and their sound are there since the port
      ([ADR 019](../adr/019-films-without-pictures.md))

## Not decided

- **Drawing on Windows.** The core runs there, and all features but scripts compile there. The part that draws on a
  graphics card is Linux only, as soorat takes a Wayland window.

## Not kiran's

- **Shipping a game**, as a program that somebody can download and start, is salai's. At most kiran gives the player
  that goes into it.
- **What other libraries bring** is in their own roadmaps: hada's textures, katachi's models, ayatsuri's movements and
  tawami's cloth and hair.

Recorded runs, the check that runs, problems as JSON and the API catalog come from a look at
[bloodshot](https://github.com/anomalyco/bloodshot) on 2026-12-27; none of its code is used.
