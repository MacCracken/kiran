# Kiran Roadmap

> **Kiran** (Sanskrit: किरण — ray of light) — AI-native game engine for AGNOS

What is still to come, by version, each item in one of them. What is done is in the [changelog](../../CHANGELOG.md), and how the port went in
[state.md](state.md). Known security gaps are in the [threat model](threat-model.md), and what other libraries have to repair in
[repairs.md](repairs.md).

The maintainer has confirmed this order on 2026-12-31. The loop, menus, saving and the loudspeaker come early in 2.x at their wish.

| Version | What it is about | Waits for |
|---|---|---|
| [2.0.3](#203--faster-frames) | faster frames | nothing |
| [2.1.0](#210--a-game-that-runs) | a game that runs: the loop, a window, input, a camera that follows, a loudspeaker | a few decisions |
| [2.2.0](#220--menus-and-text) | menus and text in a running game | 2.1.0 |
| [2.3.0](#230--saving-a-running-game) | saving a running game, and recorded runs | nothing |
| [2.4.0](#240--figures-cloth-and-textures) | figures, cloth and textures, by the sibling libraries | a few decisions |
| [2.5.0](#250--for-whoever-makes-games) | for whoever makes games: salai, joshua, scripts, prefabs, terrain | 2.1.0 in part, impetus and soorat for terrain |
| [2.6.0](#260--several-machines-and-cores) | several machines and cores | 2.3.0 in part |
| [2.7.0](#270--better-sound) | better sound and voices | svara and shravan in part |
| [2.8.0](#280--more-to-see) | more to see: glow and reflections, sky, clouds, weather, decals, films, Windows | soorat in part, tarang |
| [2.9.0](#290--a-world-closer-to-the-real-one) | a world closer to the real one: bodies, water, air, plants | nothing |
| [2.x.x](#2xx--when-somebody-asks) | when somebody asks | somebody |

Patch releases repair and make faster, and a game needs no change for them. What changes how a game behaves comes with a minor one and
says so under "Breaking" in the changelog. The nine models that 1.1.0 documents as simplified
([port plan, §3.5](kiran-port-plan.md#35-simplified-models-ported-as-they-are-better-ones-for-later)) are spread over 2.6.0 to 2.9.0.

## 2.0.3 — Faster frames

*Done when* a large level spends half as long on these as today, with the same bits. All 119 pairs of numbers are in [speed](speed.md);
these are the ones that show in a frame, the most of it first.

- [ ] **Places in the world**: 0.64 ms for 1,000 entities, 3.9 times as long as in 1.1.0. Only those that have moved, and what hangs on them, need
      new ones.
- [ ] **What the camera sees**: 0.37 ms for 1,000 boxes by `kiran_box_is_visible`, 11 times as long, as it works the six planes out anew for
      each box. The renderer does that once in a frame and takes a sixth of it, so there is less to gain than it looks.
- [ ] **Pictures on the screen**: 0.14 ms for 1,000, 9 times as long, and menus will have many.
- [ ] **Animations that go over into another**: 0.07 ms for 100 figures, nearly 100 times as long.
- [ ] **Cameras**: 7 µs for the matrix, as all of it is worked out without any error first. The ones that follow, fly or orbit take 2.5 to
      5 µs: nothing that a game with one camera notices.

## 2.1.0 — A game that runs

*Done when* a small game opens a window, is played with keys and mouse and is heard, and the same game runs without a window and gives the
same bits.

Two things come first, as the loop is built on them:

- [ ] **Events for several systems** — draining takes events away, so only one system can read a type of event. Sounds and a game's own
      rules compete for collisions.
- [ ] **One place for a body** — a `KiranBodyPlace` is separate from the `KiranTransform`, as in 1.1.0; games copy it themselves, to draw a
      body where it has got to and before a scene is saved. Bodies on a table that the game moves are the same question
      ([ADR 013](../adr/013-bodies-from-a-scene.md)), and so are bodies on other machines
      ([guide](../guides/multiplayer.md#bodies)). It changes how games behave, so the maintainer decides it.

Then:

- [ ] **The game loop** — `kiran run` only loads a scene and says what is there. Clock, input, scheduler and renderer are there, and
      nothing ties them together.
  - It works **without a window from the start**: joshua runs games without a screen.
  - salai's play button uses **the same loop**, so another program has to be able to drive it, pause it and stop it.
  - `kiran run` then plays the scene, and what it says today becomes a word of its own.
- [ ] **A window and its input** — nothing feeds `KiranInput` from a real window.
  - Whoever has a window of their own, as salai does, **hands its input to the game**. `KiranInput` takes events from anybody, and keys by
    their HID usages, which cylander, setu and bhumi send.
  - **To be decided**: who makes the window that soorat draws on. soorat takes one from the application, as libwayland's `wl_display` and
    `wl_surface`. cylander opens a window on Wayland and AGNOS with keys and pointer, but speaks Wayland by itself, without libwayland, and
    takes finished pixels.
  - **To be decided**: gamepads. `KiranInput` knows them, and no library here reads one.
- [ ] **A camera that follows, from a level** (the maintainer, 2027-01-01) — `KiranFollow` trails behind by its `smoothing`, in code only, and
      always looks straight at whom it follows. What it is to get:
  - a lag for turning as well, and one of its own for up and down, so that a jump doesn't shake the picture;
  - a place behind somebody that turns with them, and not only an offset in the world;
  - a distance that it never falls back beyond, and a stop before walls, which it passes through today;
  - **to be decided**: its words in a level.
- [ ] **A loudspeaker** (the maintainer, 2026-12-30) — kiran makes the finished sound, and a game still has to bring it to a device
      itself. vani plays it, on Linux only, and the loop has to ask for it ([ADR 016](../adr/016-sound-that-is-finished.md)).
- [ ] **Files that are read in the background** — `kiran_loader_poll` reads in the thread that asks, as in 1.1.0, so a large file holds
      up its frame. So does a sound that is heard for the first time: a minute of FLAC takes half a second to decode.

## 2.2.0 — Menus and text

*Done when* a game shows a menu that is worked with keys and mouse, and a line of text that changes in every frame.

- [ ] **Menus and text in a running game** — salai lays them out, and kiran shows them. To be decided first, from what is there:
  - soorat has panels and labels as sprites, and text of a bitmap font with characters of one width. It has no input for them, and no
    layout.
  - dhancha has widgets, layout, focus and text with rekha's scalable faces. It is made for desktop programs: it draws into a surface of its
    own, and speaks to AGNOS's compositor and not to Wayland.

## 2.3.0 — Saving a running game

*Done when* a game that is saved in the middle, and loaded by another process, goes on to the same bits as one that was never stopped.

- [ ] **Saving a running game** — a scene can be saved, and that is something else: a game has components of its own, a clock, bodies and
      sounds. impetus can already save and restore a whole world. What kiran adds up without any error has to keep more than the numbers
      that are read from it.
- [ ] **Recorded runs** — store the poses of every fixed step and read them at any step or between two, for replays, debugging and tests.

## 2.4.0 — Figures, cloth and textures

What the sibling libraries have made for kiran since the port. Their halves are released since 2026-12-31, and kiran's is what is missing.
What is ready earlier comes earlier.

*Done when* a scene shows a figure that goes over from walking to running in a coat that swings, on a floor whose picture was compressed by
a build step.

- [ ] **Movements that mix** — by ayatsuri 0.6.0: a fade shows poses that lie between two movements, and only a part of a body can move. Its
      feet then stay where they are put down. The bundle `kiran-movement` is written and tried there, and a game copies its files until
      kiran has it ([plan](https://github.com/MacCracken/ayatsuri/blob/main/docs/development/plan.md), R15). A rig points into its model,
      which can leave the shelf since 2.0.1, so it has to go with it. Several threads can move figures of one rig, but for movements that
      a program has made: each of these has to be played once before, as ayatsuri gets it ready at its first use and writes into it.
- [ ] **Cloth and ropes** — by tawami 0.8.0: flags in the wind of a climate, clothes on a figure, and bodies that push and are pushed. The
      files, the words `cloth` and `rope` for levels, and what else kiran needs are in its
      [request](https://github.com/MacCracken/tawami/blob/main/docs/development/kiran-cloth.md). tawami's freeze (0.9.0) waits for it, so
      that what is awkward here can still change a call there.
- [ ] **Changed pictures in a running game** — hada makes them again, and the shelf reads each file only once. hada has written and tried
      a call that reads one again, as a patch for 2.0.0. It needs nothing else and is of use for PNG files too, so it can come earlier
      (its [requests](https://github.com/MacCracken/hada/blob/main/docs/development/requests/kiran-2.0.0.md), K1).
- [ ] **KTX2 files as pictures**, with the sizes and the compression that hada gives them. A patch is there as well (K2).
      soorat 2.5.0 reads them and works out the third part of their normals: a picture of 1024 x 1024 loads in 0.2 ms instead of 78, and
      takes a third of the memory on the graphics card (by its own numbers).
- [ ] **Bumps and roughness in a level** — `material` names one picture, for the colour. hada proposes `normal` and `orm` beside `texture`
      (K4); the words are the maintainer's to choose.
- [ ] **Build steps that do something** — `CompressTexture` and `GenerateMipmaps` only write a line. A game can do both with hada 0.6.0
      today, by its guide. Whether kiran gets a bundle that does is to be decided, and where a game says then what a picture is (K3). A
      quality below 50 is a draft, from 50 normal and from 95 best (the maintainer, 2026-12-31).
- [ ] **Parts of a model by their names** — katachi writes each part with its name and the point that it turns about, and kiran draws it
      there. But a game can't ask for the "wheel" of a cart to turn it: a wheel has to be a model of its own, on an entity that hangs on
      the cart. soorat hands the names of parts and bones out since 2.4.3 (from katachi, 2026-12-31).
- [ ] **Hair on a figure** (the maintainer, 2026-12-30) — it moves by tawami 0.6.0 and is drawn by soorat since 2.3.0. Where it grows and how
      it is combed comes with a model since ayatsuri 0.7.0, and what kiran needs is in its
      [plan](https://github.com/MacCracken/ayatsuri/blob/main/docs/development/plan.md), R17. A ponytail as a chain of bones needs no new
      drawing and can come first.

## 2.5.0 — For whoever makes games

*Done when* salai and a coding agent can build a level, check it by running it, and change it while it runs, without reading any text that is
meant for people.

- [ ] **Problems as JSON** — `kiran check --json` with the way to the entity, the field and the message.
- [ ] **A check that runs the level** — given a number of steps, it runs physics without graphics and names bodies with numbers that are
      none, sudden jumps, or a fall out of the world. A game's systems live in its own code, so it is a call as well that takes a world and
      a scheduler. It uses the loop of 2.1.0.
- [ ] **The reference for programs** — the [reference](../reference/README.md) is for people. Coding agents need it as JSON, with an example
      for each call.
- [ ] **A protocol for editors** — so that salai sees and changes a world that runs in another process.
- [ ] **Prefabs that can do more** — a prefab with a sound, a body or a room, such as a torch that always crackles; and an entity that takes
      a light, tags or a surface of its prefab away.
- [ ] **More for scripts** — a move that takes some time, so that a door swings; and a message when a level begins, when somebody touches the
      entity or comes near, and after some seconds ([ADR 023](../adr/023-scripts-that-answer.md)).
- [ ] **Scripts that start faster** — each call takes 6 ms, and 100 on Windows, most of it for wasmtime to start. kavach has the issue
      (L14), which the maintainer decides.
- [ ] **More for figures that are asked** — figures that remember the last things that were said; an answer that is spoken sentence by
      sentence while the rest is still coming; and one that sets off a script ([ADR 024](../adr/024-figures-that-are-asked.md)).

- [ ] **Terrain** (the maintainer, 2026-12-31) — ground from a height map, with grass, rock and sand that go over into each other where
      somebody has painted them. soorat makes the mesh today, with one material; several are
      [asked for](https://github.com/MacCracken/soorat/blob/main/docs/development/issues/2026-12-31-ground-of-several-materials.md).
      impetus takes such ground and lets everything fall through it, so its contacts come first. salai has brushes for heights and paint,
      and waits for a place in the level format; the words are the maintainer's to choose.

## 2.6.0 — Several machines and cores

- [ ] **More of the network** — IPv6; games in the same network that find each other; a component that is sent by itself when it has changed,
      health for instance; and packets that nobody on their way can read ([ADR 022](../adr/022-several-machines.md)).
- [ ] **The time of another machine, more exactly** — half of the round trip today. A filter that prefers the fastest ones does better (NTP,
      RFC 5905).
- [ ] **Deterministic replay and rollback** — on the recorded runs of 2.3.0.
- [ ] **Systems at the same time** — they run one after another. The result has to be the same for any number of threads, as the job pool's
      is.

## 2.7.0 — Better sound

Each of the first three changes what a level sounds like, so each is a conflict of its own with both values, for the maintainer.

- [ ] **The natural fade** — a sound gets quieter in a straight line until its largest distance, as in 1.1.0. In air it is half as loud at
      twice the distance. That should become a choice for each sound: levels are tuned to the straight line (the maintainer, 2026-12-30).
- [ ] **Sound as fast as it is** — the ideal gas law in place of `331.3 + 0.606·T`, 343.23 m/s at 20 °C and not 343.42; and a pitch that goes
      by the room's temperature.
- [ ] **Rooms that sound more like rooms** — Eyring's or Fitzroy's time for rooms that swallow much; high sounds fade before low ones; a
      cathedral is heard from outside; the air takes from what is far away; and a crate in the way counts, for whoever wants that
      ([ADR 017](../adr/017-rooms-that-are-heard.md)).
- [ ] **Storms, voices and calls that sound better** (the maintainer, 2026-12-31: what there is, is fine for the port) — a storm is some 18 dB
      quieter than somebody who speaks, a wolf's growl keeps one pitch from beginning to end, and thunder is as strong a kilometre away as
      beside one, because rain would drown it.
- [ ] **Better interruptions** (the maintainer, 2026-12-30) — an urgent shout breaks in by itself, and a figure can be interrupted by another
      one, and goes on afterwards with what it was going to say.
- [ ] **Voices that rise and fall** — a question ends higher and a statement lower. svara has the curves (`svara_prosody_from_pattern`) and
      shabda knows a question; neither uses them when a sentence is spoken. svara also speaks 376 words a minute, and its hisses are 20 dB
      too loud (L42), which the maintainer decides.
- [ ] **Ogg with Vorbis** — most `.ogg` files of games have it, and only Opus is read. shravan has the issue (L37), and the decoder is a
      large piece of work.
- [ ] **Blows that don't hold a block up** — a large metal that is hit takes 20 to 80 ms to make, all in the block in which it is hit.

## 2.8.0 — More to see

- [ ] **A sky** that is more than a colour, and a word for its colour in a level, which only a program can set today; and shadows of
      several suns. soorat's first sky is planned for its 2.6.0, and of several suns it draws the shadows of one ([ADR
      020](../adr/020-levels-that-are-seen.md)).
- [ ] **Looks that soorat has and kiran doesn't use** (the maintainer, 2026-12-31) — glow around what is bright, soft shade in corners, metal
      and water that mirror their surroundings, shadows of the sun in up to four steps from near to far, and simpler models far away:
      katachi makes those, one file for each step, and soorat says which one it is at a distance. They wait for nothing, so they can come
      earlier. Which of them are on by themselves, and their words in a level, is to be decided.
- [ ] **Clouds with depth** (the maintainer, 2026-12-31) — seen from the ground, drifting with the wind, lit by the sun, and with shadows
      that cool the land and dim a solar panel. They get no library of their own: where clouds are and how dense is
      [badal's](https://github.com/MacCracken/badal/blob/main/docs/development/issues/2026-12-31-clouds-have-no-tops-and-no-density.md),
      noise for their edges
      [hisab's](https://github.com/MacCracken/hisab/blob/main/docs/development/issues/2026-12-31-no-cell-noise-in-3d-and-no-noise-that-repeats.md),
      their light prakash's, textures in space
      [mabda's](https://github.com/MacCracken/mabda/blob/main/docs/development/issues/2026-12-31-no-3d-textures.md), and drawing them
      [soorat's](https://github.com/MacCracken/soorat/blob/main/docs/development/issues/2026-12-31-clouds-with-depth.md), best after the
      smoothing over frames of its 2.6.0. Flying through them comes when a game needs it.
- [ ] **Decals** (the maintainer, 2026-12-31) — bullet holes, footprints, puddles, posters: pictures on whatever is there.
      [soorat](https://github.com/MacCracken/soorat/blob/main/docs/development/issues/2026-12-31-decals.md) has to draw them, and a
      `KiranCollision` has to say where: today it names the two, and only a ray tells the place.
- [ ] **Weather that one sees** — rain and snow that fall, fog, a flash for lightning, a red sun in the evening, stars, and a moon that gives
      light. The numbers and the events are there ([ADR 028](../adr/028-planets-weather-and-chance.md)).
- [ ] **The pictures of films**, once tarang is ported. Their time and their sound are there
      ([ADR 019](../adr/019-films-without-pictures.md)).
- [ ] **What breaks, in pieces** — whoever breaks is told, and what that looks like is the game's.
- [ ] **Colours in linear light** — grading works on encoded values and rounds to 8 bits after every step, as in 1.1.0. One rounding at the
      end changes how every graded level looks, so it is a conflict for the maintainer.
- [ ] **Drawing on Windows** — all else runs there. soorat takes a Wayland window, so it is to be decided with soorat.

## 2.9.0 — A world closer to the real one

- [ ] **More water for the same time** — 500 drops are what a game at 60 frames a second can have on one core
      ([ADR 014](../adr/014-taps-and-things-that-float.md)). pravash has other methods, with a grid or by columns, that take fewer steps for a
      lake.
- [ ] **What floats, by its real shape** — a hull floats as the box around it, by 64 parts of that and not by the exact volume under
      water, and water that hits a bow doesn't turn the boat.
- [ ] **People who see walls and crates** — stepping aside knows only of other people ([ADR 015](../adr/015-people-who-walk.md)). raasta
      steers single walkers past obstacles, and finds ways anew when a map has changed.
- [ ] **Blows closer to what is real** — stress by where something is hit, panes that bend, dents
      ([ADR 025](../adr/025-heat-blows-and-wings.md)).
- [ ] **Heat inside a thing, and air that gets warm** — a rod that is hot at one end, a room that a stove heats.
- [ ] **Wings that know of each other** — the air behind a wing goes down, and a tail is in it (pavan plans it, 2.2.x).
- [ ] **Soil that dries, and showers that come and go** — by the sun, the wind and how humid it is (FAO-56, which badal has). Until then rain
      only makes it wetter, and it rains as long as a level or a game says so.
- [ ] **Colder on a mountain** — a climate is as warm at every height; badal has the standard atmosphere.
- [ ] **Trunks that grow** — what a plant collides with stays as large as when it is grown; and its leaves, stem and roots weigh fixed parts of
      its height, where there are cited laws ([ADR 027](../adr/027-what-lives-and-what-decays.md)).
- [ ] **Swimmers and fliers who get tired** by laws of their own, and hunger and breath by cited physiology and not by 0.2 and 0.1.

## 2.x.x — When somebody asks

These get a version once joshua, salai or somebody else needs them.

- [ ] VR and XR
- [ ] Particles that the graphics card works out
- [ ] A framework for levels that are made by rules

## Not kiran's

- **Shipping a game**, as a program that somebody can download and start, is salai's. At most kiran gives the player that goes into it.
- **salai and joshua** move to kiran 2 by plans of their own, which are the maintainer's. Until then `rust-old/` stays.

Recorded runs, the check that runs, problems as JSON and the reference for programs come from a look at
[bloodshot](https://github.com/anomalyco/bloodshot) on 2026-12-27; none of its code is used.
