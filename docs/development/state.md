# kiran — Current State

> Refreshed with every phase. CLAUDE.md is preferences, process and procedures (durable); this file is **state** (volatile).

**Last updated**: 2027-01-01

## Version

**2.2.0**, cut on 2027-01-02; its tag is the maintainer's. They tagged 2.0.0, the release of the port, and 2.0.1 to 2.1.0 before. The Rust crate 1.1.0 (tag `1.1.0`, 2026-12-23) is the last Rust release, and what was ported.

## Hand-over

Written on 2027-01-02, with 2.2.0, for whoever goes on. Read CLAUDE.md, this section, and the plan's §6; the rest when it is needed.

### Where it stands

- **All of the port is done**, M0 to M11, each phase with its commit. All gates pass.
- **The dependencies are repaired**, as far as kiran had anything to object to: 30 releases, each a patch version, tagged once its CI was green (the maintainer, 2026-12-30). kiran took them in six changes of their own on 2026-12-31, and most stand-ins marked `UPSTREAM(Ln)` are gone. What is left are decisions, in [repairs.md](repairs.md).
- **2.0.1 is cut**, with the maintainer's word: a long frame counts for a quarter of a second, what nobody shows makes room, a step or a message leaves nothing behind, a busy script leaves room for others, and three repaired libraries. The release was tried: its checksums, the program, the archive, and a new project from the tag on three targets.
- **2.0.2 is cut**, with the maintainer's word: a changed level changes only what it says differently, resources can be removed, `kiran check` finds unknown words and missing files, and animations stay smooth for days (rows 73 to 76). The release was tried like the one before.
- **2.0.3 is cut**, with the maintainer's word: places in the world, what the camera sees, pictures and animations take less time, with the same bits ([speed](speed.md)). The release was tried like the ones before.
- **2.1.0 is cut**, with the maintainer's word: events for several systems, a body and its entity in one place ([ADR 030](../adr/030-a-body-and-its-entity-in-one-place.md)), the loop ([ADR 031](../adr/031-the-loop-of-a-game.md)), `kiran run`, which plays a level, saving with prefabs for salai (row 83), a camera that follows ([ADR 033](../adr/033-a-camera-that-goes-along.md)), and a loudspeaker ([ADR 034](../adr/034-a-loudspeaker-beside-the-game.md)) that takes an output that can be heard, files that other threads read ([ADR 035](../adr/035-files-that-are-read-beside-the-game.md)), what is under a pixel ([ADR 036](../adr/036-what-is-under-a-pixel.md)), the word `player` ([ADR 037](../adr/037-whom-keys-and-mouse-move.md)), and `kiran-play` ([ADR 038](../adr/038-a-level-that-is-played-in-a-window.md)). [Ebbpost](../examples/ebbpost/README.md) is the small game of it (row 89). The maintainer has played it in a window of Hyprland's and heard it from the screen, on 2027-01-01. That first try found that a muted jack was taken beside a screen with loudspeakers. The release was tried like the ones before.
- **Nine dependencies are new since 2.1.0**, at the maintainer's word (2027-01-02), all on the same cyrius: hisab, dhvani, garjan, shravan, soorat, chitra, ranga, bhava and badal. mabda 4.5.5 and sankoch 2.10.3 and newer stand on cyrius 6.8, and so does vani's way through PipeWire: they wait for the pin. impetus 2.1.2, a patch by joshua's session, came as a change of its own: 3D levels in which something touches go another way, and crates in them come to rest. The third round of Ebbpost was written down anew for that.
- **2.2.0 is cut**, with the maintainer's word: menus and texts over the picture ([ADR 039](../adr/039-menus-and-texts-over-the-picture.md), rows 91 to 94), scenes that a program puts together (row 95), and ten newer libraries. Menus on Windows wait for dhancha (L77).
- **Next** for kiran is the [roadmap](roadmap.md), which goes on with 2.3.0. The maintainer has confirmed its order on 2026-12-31. ayatsuri 0.9.0, tawami 0.8.0, hada 0.8.0 and soorat 2.5.0 have their halves of 2.4.0 ready, all released on 2026-12-31, and so was katachi 0.9.0. The calls of ayatsuri and katachi don't change any more. What they ask of kiran is in the roadmap, with where it is written. `katachi check FILE --for kiran` (katachi 0.9.0) has kiran's limits for models: 32 MB of JSON, 256 MB for what comes out of a file, 8,192 bones. Whoever changes one of them, or what counts, tells katachi. salai and joshua are integrated by plans of the maintainer's; until then `rust-old/` stays (row 69). M11's three questions are answered (rows 68 to 70 below).
- **CLAUDE.md** still says "being ported from the Rust crate 1.1.0 as 2.0.0" in its line on the type. It is the maintainer's to change.
- **The maintainer has judged** the storm, the guard, the wolf and the pictures of a day (row 70): good enough for the port, and to be improved later. The roadmap has what (2.7.0).

### How the maintainer wants it

- **Ask before choosing a format or a wording**, all questions of a milestone together, each explained in plain words with an example, what it costs, and a recommendation. What is only a detail of an answer is decided, and told when the phase is done.
- **A finished phase is committed on `main`**, once every gate passes, and nothing in between. The maintainer pushes and tags. Then stop, say so, and go on at their word.
- **No pins** of cyrius or its stdlib, anywhere, and no proposal to move them. kiran's dependencies may be updated, as a change of its own. Tags that are dates, such as abaco's 2026.3.18, are never newer.
- **Look whether a library has it** before writing anything. What a library lacks is filed there and marked here.
- **Say what was not tried.** And keep the list of tasks that the maintainer sees up to date.

### What needs repair elsewhere

[repairs.md](repairs.md): each issue that kiran has filed, by repository, with what is wrong, what kiran does until then, and what is most worth it. What is repaired says so there.

### How a phase goes

1. Read the module in `rust-old/`, what the ledger has open (`python3 scripts/ledger.py --open 11.3`, nothing by now), and the libraries. Ask what is open.
2. The references first, in `scripts/oracle/` (`refs.py`, `second.cpp`, `cross.py`, `sweep.py`, `faults.py`), then the code, then its answers in `tests/answers*.cyr`. In this phase that caught what no test would have.
3. Suites, a fuzzer for whatever takes anything from outside, benchmarks, and a program that takes the bundles (`tests/consumer_*.cyr`), which `scripts/gates.sh` names.
4. Small mistakes on purpose: `scripts/mutants.py --part 0/5 src/x.cyr=folder/suite`. A look at each that nobody noticed.
5. An ADR, a guide, the overview, the register of conflicts, the plan, CHANGELOG, and this file.
6. `cyrius distlib --all`, which ends with 1 (L29), then `python3 scripts/ledger.py` and `python3 scripts/reference.py`, then the gates.

### How to run the gates

All at once take about seven minutes. They are done sooner in three parts side by side, and none of them minds the others:

```sh
bash scripts/gates.sh dist examples program truth pe &
bash scripts/gates.sh hygiene ledger elf bounds aarch64 &
bash scripts/gates.sh fuzz oracle coverage &
wait
bash scripts/gates.sh graphics bench                       # by itself, as it measures
```

**What failed once in a while on Wine** is explained since 2026-12-31: on a busy machine it gives 0 as the number of a volume now and then, 5 times in some 180,000, and the working directory was another one than itself then. `src/files.cyr` no longer goes by that number (L24). And `wasmtime.exe` itself crashes there when several run on a busy machine: with Wine 11.23 4 times in 856 runs without kiran, always at the same place in it, and never in 1,460 on a real Windows. The gate repeats a suite for it, and says so, only when that suite runs modules, has come to its own end, and Wine tells of a crash.

Nothing in `src/`, `tests/` or `scripts/` may change meanwhile. `scripts/gates_faults.py` plants a mistake for each gate and takes long; its `FAULTS` name lines of the code, so whoever changes one of those changes it there. Whoever starts a `wineserver -p` in `build/gates/wine` by hand has to end it (`wineserver -k`), or the next part for Windows waits for it for ever. A suite of naad's or one that crashes leaves large files unless `ulimit -c 0` was said.

### What Cyrius does that one doesn't expect

- `p + 12` on a typed pointer goes on by twelve elements. On an untyped number it is twelve bytes.
- `A | B =>` in a `match` is one number and not two cases.
- There is no `1e-9` in a literal, and a `const` has no type but `f32`.
- A function whose result may be written over its own input has to read all of it first.
- `fl_fail_after(n)` refuses every request after the n-th, and not only one.
- Two functions of the same name are a warning, and the last one wins. A test can vanish that way.

## Questions for the maintainer

On 2026-12-29 the maintainer stopped the work, because formats and wording had been chosen without asking them. **Ask before choosing a format or a wording: all open questions of a milestone together, in plain words, each with how it works today, what every answer changes, what it costs, and which one is recommended and why** (the maintainer, 2026-12-30). **And before writing anything, look whether a library here has it.**

| # | Question | Answer |
|---|---|---|
| 1 | How are scenes written? | 2026-12-29: in CYML as a list of entries, like cyrius-yeomans-descent's zone files, and in TOML as in 1.1.0. Both work ([ADR 010](../adr/010-scenes-in-cyml-and-toml.md)) |
| 2 | Which format do network messages and component data have? | 2026-12-29: JSON, by the compiler's `#derive(Serialize)` ([ADR 011](../adr/011-json-by-the-compiler.md)) |
| 3 | Do errors name what is wrong, or is there one fixed sentence for each kind? | 2026-12-29: they name it, in the wording of katachi, hada and tawami ([ADR 009](../adr/009-errors-with-their-text-inside.md)). Log lines and the `kiran` command speak the same way |
| 4 | May `KiranBuf` go, since the stdlib does its work? | 2026-12-29: yes. It is deleted; what grows is the stdlib's `vec`, `str_builder` or an arena |
| 5 | How does a game tell kiran about its own kinds of data? | 2026-12-29: by type. A type says its name once and is found by it; no numbers ([ADR 007](../adr/007-component-ids-and-order.md)) |
| 6 | Do games use the stdlib's memory for one frame, or does kiran have its own as 1.1.0 did? | 2026-12-29: the stdlib's arena. It is quicker and can grow; it doesn't set memory to 0 |
| 7 | Which kind of place does an entity from a scene get? | 2026-12-29: a `KiranTransform`, seen from the entity that it hangs on, so that a lamp goes with its table. 1.1.0's `Position`, which knew nothing of that, is gone (C77) |
| 8 | An entity is at 0, 0, 0 in the file, and its prefab somewhere else. Where is it? | 2026-12-29: at 0, 0, 0. What a prefab says is a default (C76) |
| 9 | Can a scene file say how somebody is turned and how large? | 2026-12-29: yes, as in ayatsuri's files: `turn = [0, 0, 1, 60]` and `size = [2, 2, 2]` ([ADR 010](../adr/010-scenes-in-cyml-and-toml.md)). 1.1.0's scenes can't, and a saved one would have lost both |
| 10 | An animation that is to play once plays for ever in 1.1.0. Does it stop at its end? | 2026-12-29: yes, and it stays in its last pose. The game says how long it is ([ADR 012](../adr/012-animations-that-end-and-begin.md), C78; ayatsuri's R7) |
| 11 | When one animation goes over into another, when does the new one begin? | 2026-12-29: when the blend begins, and no longer when it is over ([ADR 012](../adr/012-animations-that-end-and-begin.md), C79) |
| 12 | Does `kiran check` count the lights and tags that entities have from a prefab? | 2026-12-29: yes, so its numbers are those of the game (C80) |
| 13 | A scene has a crate twice as large. Does what it collides with grow along? | 2026-12-29: yes, also when it is the table under it that is larger ([ADR 013](../adr/013-bodies-from-a-scene.md), C81) |
| 14 | In a 2D game, may the third number of a body's place be a layer? 1.1.0 sets it back to 0 with each step | 2026-12-29: yes, it stays as the game has it (C82) |
| 15 | 1.1.0's taps only count their drops, and its floating things only calculate their lift. Does the port do more? | 2026-12-29: yes, now. Taps pour by themselves, and water lifts and slows bodies by itself ([ADR 014](../adr/014-taps-and-things-that-float.md), C84, C85) |
| 16 | Does a thing that floats push the water? | 2026-12-29: yes, so that it splashes and makes waves; a game can turn that off for each body |
| 17 | 1.1.0 only says which way somebody with a path should go. Does the port let them walk? | 2026-12-29: yes, by themselves; with a body they are pushed along and stop at walls ([ADR 015](../adr/015-people-who-walk.md), C86) |
| 18 | Do two who walk toward each other step aside? | 2026-12-29: yes, and it can be turned off for each |
| 19 | 1.1.0 only marks a sound as playing. Does the port make the sound? | 2026-12-30: yes: it reads the files, makes weather and machines, and mixes all of it into finished stereo |
| 20 | Does kiran play it through the loudspeaker? | 2026-12-30: with 2.1.0, together with the game loop. Until then the game gets the finished sound |
| 21 | Which sounds of a level start by themselves? | 2026-12-30: those that loop |
| 22 | How does one hear where a sound is? | 2026-12-30: left and right by its direction; loudness falls in a straight line, as in 1.1.0. The natural fade comes later, on the roadmap |
| 23 | How does a game say what somebody walks on, or what was hit? | 2026-12-30: by a new word in the data, `of`: `"of": "Snow"`. Without it, the first of the list |
| 24 | Do rooms, walls and doors change what is heard, by themselves? (7.2) | 2026-12-30: yes: echo, muffling, open doors, and the pitch of what passes. It can be turned off |
| 25 | Do figures speak what a game gives them to say? (7.3) | 2026-12-30: yes, and the mark that they speak goes off when they have finished. Animals as well |
| 26 | Can a level file describe rooms, walls and doors? | 2026-12-30: yes, with `room`, `wall` and `door`: a size around the entity's place, and `of` for what it is made of. A door finds its two rooms by itself. Only what is described like this muffles |
| 27 | Can a level file say weather, machines and voices? | 2026-12-30: yes, with `weather`, `machine` and `voice` (7.3). Steady ones begin with the level. What a figure says comes from the game |
| 28 | 1.1.0 only marks a film as playing. What does the port do without pictures? (7.4) | 2026-12-30: its time moves on, it ends or loops, and its sound track is heard from where the screen is. The pictures wait for tarang |
| 29 | Does the front of a directional sound turn along with its entity (C91)? | 2026-12-30: yes. 1.1.0 keeps it fixed in the world |
| 30 | How does a voice with a free name sound, such as "guard"? (7.3) | 2026-12-30: each name varies the voice a little, always the same way, and `of` says who speaks: `male`, `female` or `child`. A voice that the game registers under a name wins |
| 31 | What happens to a new text while a figure still speaks? (7.3) | 2026-12-30: one after the other, and `speaking` = false cuts it off. Better interruptions come after the port |
| 32 | Does a level file get a word for films, as it has for sounds, weather and voices? | 2026-12-30: yes, `film`, with 8.1 |
| 33 | 1.1.0's renderer only keeps a list. How much does kiran draw by itself? (8.1) | 2026-12-30: all that is visible: every entity with a model, a shape or a picture, with light, shadows and debug lines. A game can add things, hide an entity, or turn shadows off |
| 34 | What can a level file say about what is seen? (8.1) | 2026-12-30: `model` (a `.glb` or a simple shape), `picture`, `light` (sun, lamp or spotlight, with a colour), `camera`, and `film` |
| 35 | What does `light_intensity` mean, and what does one see without any light? (8.1) | 2026-12-30: a white lamp where the entity is. A level without any light gets a soft daylight from above |
| 36 | soorat can't draw a bent figure. Do figures move? (8.1) | 2026-12-30: yes. At first kiran bent them itself; since soorat 2.4.0 the graphics card does |
| 37 | Where does the picture go? (8.1) | 2026-12-30: into a window that a game hands over, or into a picture. And a small viewer, `kiran-show`, opens a plain window or writes a PNG without a screen. It stays apart from the `kiran` command, as it needs mabda's C starter |
| 38 | Does colour grading change what is on the screen? (8.2) | 2026-12-30: exposure does at once, and since soorat 2.4.0 the others as well |
| 39 | 1.1.0 says to attach a list of filters to an entity, and nothing applies it. Does it work by itself? (8.2) | 2026-12-30: yes: its picture, or that of its material, is shown as the filters make it |
| 40 | What of how a picture looks can a level say? (8.2) | 2026-12-30: `grading` on a camera, and `filters` on an entity with a picture |
| 41 | 1.1.0 has lists of messages and no connection. Does kiran bring them across? (9.1) | 2026-12-30: yes, over UDP: one listens, the others connect. Not encrypted, no passwords; who may stay is the game's decision |
| 42 | What keeps in step between machines by itself? (9.1) | 2026-12-30: places, turns, who comes and who goes, of what is marked as shared. The server's world counts; what a player steers moves at once and is put right |
| 43 | The generated reader takes a missing field for 0. What of messages from other machines? (9.1) | 2026-12-30: they are refused, as in 1.1.0 |
| 44 | What of M9 can a level say? | 2026-12-30: `shared` (9.1) and `script` (9.2) |
| 45 | What does a script get to know, and what can it do? (9.2) | 2026-12-30: it is told its entity, the message and its own state, and answers with a new state, messages, and a few commands for its own entity |
| 46 | A script takes 20 to 30 ms. When does it run? (9.2) | 2026-12-30: beside the game; its answer takes effect some frames later, in the order of the questions. A game can wait for it |
| 47 | How does an answer from a language model reach the game? (9.3) | 2026-12-30: in the background, for a figure, as an event; the figure can say it aloud |
| 48 | daimon no longer knows 1.1.0's two calls. What does kiran do? (9.3) | 2026-12-30: it speaks as today's daimon wants it: registers at the new address, and asks whether it is still known. Messages from other agents are not part of it |
| 49 | 1.1.0 has numbers for heat, material, wings and fields, and nothing acts on them. What does? (10.1) | 2026-12-30: heat flows, things wear and break, wings carry. Charges stay numbers |
| 50 | What of feelings goes on by itself? (10.2) | 2026-12-30: moods and character go along with a question to a language model, and animals follow their drives. The brain's day stays the game's |
| 51 | What of life? (10.3) | 2026-12-30: plants grow, germs spread and stones decay, running makes tired |
| 52 | What of the world? (10.4) | 2026-12-30: planets go round, weather is felt and heard, chance draws numbers. Cultures are labels |
| 53 | What of M10 can a level say? | 2026-12-30: a word for each thing that acts: `heat`, `breaks`, `wing`, `personality`, `creature`, `plant`, `orbit`, `climate`; and `character` for who is asked (9.3) |
| 54 | An oak needs decades. How fast does time go? | 2026-12-30: one speed for the world, which a game sets and can stop. Plants, planets, hunger, germs and decay follow it; heat, wings, breaking, moods and tired legs go by the game's own seconds |
| 55 | May kiran update its dependencies? | 2026-12-30: yes, but neither cyrius nor its stdlib. After 10.1, as a change of its own, soorat 2.4.0 first |
| 56 | 1.1.0 tells a language model that somebody very sad feels joy. Which text goes along? (10.2) | 2026-12-30: bhava's name of the mood, and its sentence on how somebody in it talks (C107) |
| 57 | When is an animal afraid? (10.2) | 2026-12-30: when somebody comes near who has the tag that it fears: `afraid_of`, and `notices` in metres |
| 58 | How fast does an animal get hungry? (10.2) | 2026-12-30: in hours of the world: `hungry_after`, `thirsty_after`, `tired_after` |
| 59 | May a level say how heavy a body is, and let lamps throw shadows? | 2026-12-30: yes, both: `mass` in `physics`, in kg, and `shadow = true` in a `light`. As a small change of its own after 10.2, which is done |
| 60 | What do the model and the `size` of a plant in a level stand for? (10.3) | 2026-12-30: the grown plant. kiran shows it as much smaller as it is younger |
| 61 | When is it winter, if a game says nothing? (10.3) | 2026-12-30: the world begins on the first day of spring at 45° north; `kiran_world_set_date(world, day, latitude)` sets another day and place |
| 62 | In which words does a level say a plant of its own? (10.3) | 2026-12-30: `grows_to` in m, and `grown_after`, the years to 95 % of it, winters included. The three species keep vanaspati's numbers, and its quick oak is filed there |
| 63 | Do levels get words for germs, radioactive stones and runners? (10.3) | 2026-12-30: yes: `germs = { species, count, most, doubles_after }`, `decays = { isotope, activity }` and `runner = { mass }`, with times in hours |
| 64 | How does a level describe an orbit? (10.4) | 2026-12-31: by what one sees: `orbit = { radius = 40, period = 27.3 }`, in m around the entity that it hangs on, and in days of the world. Its shape and its tilt can be left out |
| 65 | Where does weather apply? (10.4) | 2026-12-31: everywhere, or within a reach: `climate = { condition = "rain", temperature = 8, wind = [4, 0, 1], reach = 200 }`. The innermost one wins, and fades at its edge |
| 66 | Who changes the weather? (10.4) | 2026-12-31: the level and the game. What they change goes over in hours, and the temperature follows the time of day and the season by itself |
| 67 | What does weather do by itself? (10.4) | 2026-12-31: it warms, cools and pushes things, it is heard, rain waters plants, and the sun crosses the sky and is dimmed by clouds, unless a level fixes the sun |
| 68 | What do the 8 examples of 1.1.0 become? (11.1) | 2026-12-31: ported as the small programs that they are, and they show what goes by itself now, such as ice that melts |
| 69 | What happens to `rust-old/` with 2.0.0? | 2026-12-31: it stays until salai and joshua are integrated, and goes then. The tag `1.1.0` keeps it |
| 70 | Does the maintainer hear and see kiran before the release? | 2026-12-31: yes: sounds of a storm, a guard and a wolf, and pictures of a level from morning to night. The verdict, the same day: "fine for initial port and will be improved upon later" |
| 71 | How much time may one frame catch up (2.0.1)? | 2026-12-31: a quarter of a second, 15 steps. The rest is dropped, and a call lifts the limit for whoever lets much time pass at once on purpose (C115) |
| 72 | When do pictures and models go that no entity shows any more (2.0.1)? | 2026-12-31: when there is no more room, those that nobody has shown for the longest time; and all at once by a call, for a change of level. What a game has fetched itself stays |
| 73 | What happens to everybody in a level when its file changes (2.0.2)? | 2026-12-31: only what the file says differently changes; all others stay who and where they are (C116, [ADR 029](../adr/029-a-level-that-changes-while-it-runs.md)) |
| 74 | And to what the game has hung on somebody who goes (2.0.2)? | 2026-12-31: it goes along (C117) |
| 75 | Is a word in a level that nobody knows a mistake (2.0.2)? | 2026-12-31: yes, for `kiran check`, with the nearest word; one that begins with an underscore is somebody's own (C118) |
| 76 | How closely does `kiran check` look at files (2.0.2)? | 2026-12-31: whether they are there, and by their first bytes of the right kind. The program stays small |
| 77 | Where is an entity that has a body (2.1.0)? | 2027-01-01: kiran keeps both in one place. After a step the picture is where the body is, and smoothly on its way in between; when the game moves the entity its body goes along, and so do walls and lifts on a table that is moved ([ADR 030](../adr/030-a-body-and-its-entity-in-one-place.md)) |
| 78 | Who makes the window that the graphics card draws into (2.1.0)? | 2027-01-01: cylander, which has learned it for this in 0.5.0 |
| 79 | How does a level say how a camera follows (2.1.0)? | 2027-01-01: in seconds: `follow = { of = "Player", distance = 6, height = 2.5, lag = 0.15, turn_lag = 0.3, farthest = 10 }`. A lag is how long it takes to make up half of the way, and 0 is none. `smoothing` stays in code |
| 80 | How does a game get to the loudspeaker (2.1.0)? | 2027-01-01: through vani now, and beside PipeWire later. When the sound card is taken the game goes on in silence and says why |
| 81 | What does `kiran run` do (2.1.0)? | 2027-01-01: it plays a level without a window for as long as one says, and tells what came of it. A second program, `kiran-play`, plays it in a window with sound, keys and mouse. What `kiran run` said before is `kiran show` |
| 82 | And gamepads (2.1.0)? | 2027-01-01: later. bhumi is asked for them now |
| 83 | When do levels keep their prefabs when they are saved, which salai asked for? | 2027-01-01: with 2.1.0 ([ADR 032](../adr/032-a-level-that-is-saved-keeps-its-prefabs.md)). Public names for exact sums, which it asked for as well, wait for ganita |
| 84 | What else does `follow` say of a camera (2.1.0)? | 2027-01-01: `height_lag`, if a level wants one of its own for up and down; `offset` in place of `distance` and `height` for a view that doesn't turn; and walls stop it always, unless it says `walls = false` ([ADR 033](../adr/033-a-camera-that-goes-along.md)) |
| 85 | Who obeys the keys in `kiran-play` (2.1.0)? | 2027-01-01: whoever a level says it of: `player = { speed = 4, run = 7, jump = 1.2 }` on a figure. WASD or arrows walk where the camera looks, the mouse turns, space jumps, shift runs |
| 86 | What becomes of a sound that isn't read yet when it is to be heard (2.1.0)? | 2027-01-01: the picture goes on, and the sound plays from its beginning as soon as it is there. What a level names is read before it begins, and without a window kiran waits, so that the bits stay the same |
| 87 | What does a game do when somebody turns to another window (2.1.0)? | 2027-01-01: it pauses and is silent, and goes on when they come back; a game can switch that off. Keys that were held are let go. Escape gives the mouse back, and a click into the picture takes it again |
| 88 | Where is a place on the picture, and what is under a pixel (K3 of salai's)? | 2027-01-01: public calls in kiran, with 2.1.0, out of salai's `src/picture.cyr` and `src/picking.cyr` |
| 89 | Which small game does 2.1.0 have, and where is it kept? | 2027-01-01: [Ebbpost](../examples/ebbpost/README.md), a letter round at low tide, inside kiran in `docs/examples/ebbpost/`, so that each change to kiran has to keep it running |
| 90 | Do the new dependencies of 2027-01-02 become a 2.1.1? | 2027-01-02: no, they come with 2.2.0 |
| 91 | Who makes the menus (2.2.0)? | 2027-01-02: dhancha. The text over the picture is kiran's own |
| 92 | How does a level say a menu and a text (2.2.0)? | 2027-01-02: each button is an entity below its menu: `menu = { title = "The tide waits", opens = "escape" }`, `button = { says = "Go on", does = "go on" }`; and `text = { says = "{letters} letters left", at = "top left", size = 30 }` |
| 93 | What does a button do without a program (2.2.0)? | 2027-01-02: go on, again, quit, another menu, another level; a slider can set the volume. All else is told to the game |
| 94 | What does Escape do in a level with a pause menu (2.2.0)? | 2027-01-02: it opens the menu, and the game waits. Levels without one stay as they are |
| 95 | Does joshua get calls to put a scene together, as 1.1.0 had them? | 2027-01-02: yes, in 2.2.0 |

## Port progress

The plan of record is [`kiran-port-plan.md`](kiran-port-plan.md): 44 phases in 12 milestones.

| Phase | Status |
|---|---|
| **0.1 Freeze and scaffold** | done 2026-12-29 |
| **0.2 The probes P1 to P7** | done 2026-12-29 |
| **0.3 The oracle** | done 2026-12-29 |
| **0.4 The conflict sweep of the core** | done 2026-12-29 |
| **0.5 The conflict sweep of the rest** | done 2026-12-29 |
| **0.6 The ledger and the gates** | done 2026-12-29 |
| **1.1 Errors, memory, logging** | done 2026-12-29 |
| **1.2 Exact sums and wide arithmetic** | done 2026-12-29 |
| **1.3 JSON, CYML and TOML** | done 2026-12-29 |
| **2.1 Entities and components** | done 2026-12-29 |
| **2.2 Commands, bundles, resources, events** | done 2026-12-29 |
| **2.3 Systems, states, archetypes** | done 2026-12-29 |
| **2.4 The clock** | done 2026-12-29 |
| **3.1 Pools, lists of f32s, points** | done 2026-12-29 |
| **3.2 The job pool** | done 2026-12-29 |
| **4.1 Transforms and hierarchy** | done 2026-12-29 |
| **4.2 Reading scenes** | done 2026-12-29 |
| **4.3 Writing scenes, hot reload** | done 2026-12-29 |
| **5.1 Input** | done 2026-12-29 |
| **5.2 Cameras and what they see** | done 2026-12-29 |
| **5.3 Animation and gizmos** | done 2026-12-29 |
| **5.4 Profiler and assets** | done 2026-12-29 |
| **5.5 The `kiran` program** | done 2026-12-29 |
| **6.1 Physics in 2D** | done 2026-12-29 |
| **6.2 Physics in 3D** | done 2026-12-29 |
| **6.3 Fluids** | done 2026-12-29 |
| **6.4 Navigation** | done 2026-12-29 |
| **7.1 Audio** | done 2026-12-30 |
| **7.2 Acoustics** | done 2026-12-30 |
| **7.3 Voice** | done 2026-12-30 |
| **7.4 Media** | done 2026-12-30 |
| **8.1 The renderer** | done 2026-12-30 |
| **8.2 Colour grading** | done 2026-12-30 |
| **9.1 Several machines** | done 2026-12-30 |
| **9.2 Scripts** | done 2026-12-30 |
| **9.3 Figures that are asked** | done 2026-12-30 |
| **10.1 Dynamics** | done 2026-12-30 |
| **10.2 Behavior** | done 2026-12-30 |
| **10.3 Biology and chemistry** | done 2026-12-31 |
| **10.4 Astronomy and world** | done 2026-12-31 |
| **11.1 Examples and benchmarks** | done 2026-12-31 |
| **11.2 Documents** | done 2026-12-31 |
| **11.3 The hardening pass** | done 2026-12-31 |
| **11.4 Release 2.0.0** | cut 2026-12-31 |

What came after the port is in the [changelog](../../CHANGELOG.md), by version.

### Phase 11.3, 2026-12-31

- **An audit of all code** ([audit](../audit/2026-12-31-audit.md)): five readers who hadn't written it, the simulation with times of every kind, and the fuzzers from 15 other beginnings. 64 findings, all repaired but for what lies in other libraries, each with a test that failed before
- **What a stranger could do**: throw all players out of a game, tie up a core, take gigabytes by a script, stop a game for minutes by a small level, make Windows connect to another machine. The packets are as before
- **What an ordinary game notices**: music at 44,100 Hz doesn't hold it up any more, a cabin that turns keeps its echo, a world that is freed waits for its jobs, and places of many things in a hierarchy are worked out once in a step
- **New limits** are in the [threat model](threat-model.md), and those that a game can set say so
- **Tests**: 151 suites with 7,239 checks, 412 more than before, the same on x86_64, with bounds, on aarch64 and on Windows.
- **`scripts/fuzz_more.py`** lets the fuzzers begin with other numbers. They had all begun with the same one since they were written
- **Filed elsewhere**: L69 to L72. shravan 2.12.10 and soorat 2.4.1 have repaired theirs the same day, and kiran has taken both in a change of its own; shabda 3.6.1 (L69) and dhvani 2.12.9 (L70) came with kiran 2.0.1
- **Releases** are built by a job that can't write to the repository. That workflow runs for the first time with the tag

### Phase 11.2, 2026-12-31

- **For whoever makes a game**: [making a game](../guides/making-a-game.md) goes through `docs/examples/first_game.cyr`, a ninth example, from the manifest to the last event. The manifest was tried with a project that fetches kiran by a tag. [Levels](../guides/levels.md) has both forms and all 29 words, with every key and what is taken when nothing is said.
- **For whoever comes from 1.1.0**: [the guide](../guides/from-1.1.0.md) says how a call looks, which bundles a feature is now, what happens by itself, what behaves otherwise and what to do about it, and the numbers that differ. The [ledger](ledger.md#public-items) has what each of the 911 public names is called now.
- **The reference** (`docs/reference/`): 995 functions with their records and enums, a page for each of 46 bundles, written from the comments by `scripts/reference.py`.
- **README and the overview** tell of kiran 2.0.0 and no longer of the crate.
- **The gate holds the documents against the code** (`scripts/check_docs.py`): links, every name of a call or a type, every level by `kiran check`, every word of a level with its keys, and that the reference is current. Four planted faults.
- **Two kinds of games didn't compile**, which writing this showed: one with voices and animals, and one with rooms and models, as two bundles had the same names. Three have another name now, and a gate sees to it that no two modules share one. No suite had such a pair, as each takes only the bundles that it needs.
- **`kiran check` said nothing** of a room or a wall without `of`, which never came into being. It does now.
- **GitHub's Windows job was red for phase 11.1**, by a suite that phase didn't touch: `ai/daimon`. Wine doesn't always tell a sender that the other side has closed; on two busy cores that was 12 of 147 runs, and none of 90 on Linux nor of 76 on a real Windows. Only the test's own server hangs by it, and has a limit for sending now: none of 150 since.
- **How much fits into a program** is measured with kiran's own bundles: some 16.5 MB of them, with the libraries. A game with bodies, people who go somewhere, sound, what is seen *and* moods is 1 MB over. That is the compiler's limit (L4), and comments are more than a quarter of the source; it is for the maintainer.

### Phase 11.1, 2026-12-31

- **The eight examples** of 1.1.0 (`docs/examples/*.cyr`) print what they printed and show what goes by itself now: a ball is told that it has hit the floor, ice melts in a hot pan, a guard calms down over ten minutes, a sword is swung from right to left into a WAV file, a script opens a door, and a door that the server lifts goes up in the other player's world as well, over UDP. Each is built as a project of its own from the bundles, as a game is (`scripts/example.sh`).
- **The gate `examples`** holds what they print against `tests/examples.txt` on x86_64, aarch64 and Windows. Two planted faults show that it can fail.
- **All 119 benchmarks** have a counterpart of the same name now, 29 of them new. [speed.md](speed.md) has both columns: 1.1.0's from the file that its release run wrote, as the crate is run for conflicts only, and the port's as the best of six runs on a busy machine. 13 are faster, 30 take more than five times as long. The roadmap has the five that a large level notices; the first is the places of entities in the world, 0.60 ms for a thousand.
- **Thunder was not heard.** Making the storm for the maintainer to listen to showed it: rain drowned all that came from more than half a kilometre away, and half of all lightning is more than seven away. The tests had held thunder against silence only. It is louder now ([ADR 028](../adr/028-planets-weather-and-chance.md)), and a test holds it against its own storm: 4.3 times as loud as the rain at 500 m, 2.3 at 3 km, 1.7 at 7 km. In a world without volumes of its own it now has the ones that rain has.
- **The gate for style passed over 61 files**: `cyrius lint` compiles a file first and looks at none that doesn't stand alone, which the gate took for no warning. It asks `cyrlint` itself now, which looks at all of them in two seconds. It had 126 objections, all to long or blank lines, and the code is the same but for where its lines end. A planted fault holds that.
- **A path in the working directory was refused on Windows, very rarely**, under Wine only as far as anybody knows. The gate met it a second time, and the suite said why. It was never the other way round: nothing outside was let in.
- **What the pictures show**: the sky has one colour from the horizon up, it doesn't redden when the sun is low, and a thunderstorm looks like an overcast day, as rain and lightning aren't drawn. That is as built in 10.4. The maintainer finds it, and the three sounds, fine for the port; better ones come later.
- **Tests**: 148 suites with 6,827 checks, the same on x86_64, with bounds, on aarch64 and on Windows; 114 planted faults, of which the four new or changed ones were tried.

### Phase 10.4, 2026-12-31

Planets that go round, weather that is felt and heard, and chance that draws numbers: `kiran-astronomy`, `kiran-orbits` on falak, `kiran-weather` on badal with five small bundles behind it, `kiran-lore`, and `kiran-chance` on pramana ([ADR 028](../adr/028-planets-weather-and-chance.md), [guide](../guides/sky-and-weather.md)). Four questions were asked at its beginning (rows 64 to 67). It completes M10.

- **The components** (`astronomy.cyr`, `lore.cyr`): 1.1.0's four, with their JSON.
- **Orbits** (`orbits.cyr`): falak solves Kepler's equation, and three steps of Newton's rule bring that to every digit. An ellipse of any shape is right, also after 10^16 rounds at once.
- **The sun** (`sky.cyr`): by the date, the hour and the latitude of the world. A renderer asks the core's `KiranSky` for the place of its camera.
- **Weather** (`weather.cyr`): climates that blend into each other in time and in space, warmer by day and in summer; and what it does, in one module each for heat, wings, bodies, plants and sound.
- **Chance** (`chance.cyr`): a row for each source, by the seed of the world.
- **My own steps**, told to the maintainer: a change takes two hours of the world; the temperature in a level is the mean of a day and its night; wind pushes only bodies whose mass is said; the north is where -z points; a sun in a level fixes it; rain wets soil, and nothing dries it by itself; `clouds`, `humidity`, `pressure` and `falls` in `climate`, and `eccentricity`, `inclination` and `at` in `orbit`.
- **What moved**: sines of turns, powers and π into `wide.cyr`, where wings, plants and turned bodies had their own; where somebody is, from the bundle for sound into the core; and degrees Celsius from that for heat.
- **The oracle**: twelve new references by two methods, 143 now. One with exact points of an orbit never came to an end, as each step asked the one before for more digits; angles are halved on their bounds now, and all of the oracle got faster by it.
- **Tests**: 148 suites with 6,822 checks, with all 15 Rust tests of this phase, and one more fuzzer, 39 now. 393 small mistakes on purpose in a quarter of the new code: 132 don't compile, 186 were noticed at once, and of the other 75 some twenty are tested now; the rest change nothing that can be seen, or only what no memory would do.
- **Speed**: a frame for ten climates takes 0.15 ms, a hundred planets on circles 1.7 and on ellipses 3.6, asking for the weather somewhere 10 µs, and a draw from chance 0.2 to 0.5 µs: the least of several runs, on a machine with much else to do, where a climate also took twice as long.
- **Not done**: one doesn't see rain, snow, fog or lightning; nobody has listened to a storm; and the sky was looked at in numbers only, not on a screen.

### Repaired dependencies, 2026-12-31

Twenty-one releases that repair what kiran had found, all on the same cyrius, in four changes: goonj 2.4.1, svara 3.15.1, prani 2.4.1, majra 2.13.5, impetus 2.1.1, ranga 2.5.1, raasta 2.1.1 and hoosh 3.0.7; then shravan 2.12.9, ghurni 2.8.2, naad 2.3.8, garjan 2.9.1, vanaspati 2.2.1, dravya 2.2.1 and ushma 2.1.1; then kavach 3.14.11 and dhvani 2.12.8; then naad 2.3.9, garjan 2.9.2, svara 3.15.2 and prani 2.4.2. What each repairs is in [repairs.md](repairs.md).

- **What one hears of it**: figures are up to 5 % higher, where they were meant to be, and their voices quiver a little. Animals sound about as before.
- **What one sees of it**: in 3D what turns goes another way than before, by the exact rotation; the filters of pictures round to the nearest of 256 levels.
- **Oaks are as slow as oaks**: 8.4 m after 20 years, 18.1 after 50 and 25.2 after 100, by the yield tables of the Forestry Commission, which kiran's suite holds them against. `grown_after` makes one quicker. The law is another one, with two more references of the oracle, 131 now.
- **What breaks and what melts** goes by dravya's and ushma's own numbers: cast iron holds 960 MPa of a blow and no longer 300, and metals take up to 3 % more or less heat.
- **Sound files**: one with Vorbis in it is told as such, and what is read leaves nothing behind, also once a game has threads. Made sounds are the same to the last bit on ARM.
- **Scripts run on Windows**, by a `wasmtime.exe` beside the game, and `kiran_script_runtime` names one that a game brings along, on Linux too. The suites run wasmtime's own program under wine now, and passed on a real Windows. A script takes some 100 ms there. What a run takes is there for the next one; it used to keep 1.4 kB.
- **Nobody spoke in a game with threads.** The memory for a sentence comes by a way that the stdlib closes with the first thread, and kiran took that for "no memory". The suite for speech runs a second time beside a thread now. And what the libraries take for a sentence comes back there as well: it was 0.4 MB that stayed.
- **Films at another rate** take 0.74 ms of a block of 21 instead of 2.0, and opening one 53 µs instead of 102.
- **What went from kiran**: its own throat for animals, its private look into impetus and goonj, and reserved memory for svara: 247 lines came and 665 went.
- **A mistake of kiran's own**: a room that is open at both ends, such as a passage under a roof, was taken for closed, and echoed for 80 m³ of 240. goonj looks at each edge now. `kiran_room_update` returns 0 without memory.
- **And one more**: a step of the bodies that had no memory was told as if it had been one. It returns `Err` now, and no time has passed.
- **Tests**: 137 suites with 6,524 checks. The one for animals compares more than sixty calls with prani's own to the last bit, and measures that no piece is like the one before. New are a room that is open at both ends, a step of the bodies that is refused each piece of memory in turn, and a hundred relays that leave nothing behind.
- **Planted faults** each ran every suite and every program. One names now what has to object, and takes some 10 seconds.
- **On GitHub** the planted faults never came to an end: before the first one, a search for wine followed links through all of `/usr/lib`. Without that these jobs take one to five minutes. Wine is installed on Ubuntu 24.04, as WineHQ packs it otherwise for 26.04, and Windows is green for the first time.
- **Films without memory**: with shravan 2.12.8 the fuzzer for films ended with a crash under poison, as a piece of an AAC frame wrote to address 0 without memory. 2.12.9 repairs it.
- **The language models of the suites** are ended properly now, with all that they still answer. Once, on a busy machine under wine, a suite counted the memory while one of them had just begun.
- **Not done**: nobody has listened to the changed voices.

### Phase 10.3, 2026-12-31

Plants that grow, germs that multiply, stones that decay and legs that get tired: `kiran-biology`, `kiran-plants` on vanaspati 2.2.0, `kiran-chemistry`, and `kiran-decays` on tanmatra 2.2.0 ([ADR 027](../adr/027-what-lives-and-what-decays.md), [guide](../guides/living-things.md)). Four questions were asked at its beginning (rows 60 to 63).

- **The components** (`biology.cyr`, `chemistry.cyr`): 1.1.0's seven, with their JSON.
- **Plants** (`plants.cyr`): by the light of each day of the year, and by water. Their entities grow with them, and an event tells of each stage.
- **Germs and stones** (`germs.cyr`, `decays.cyr`): worked out from their beginning, so that a year at once is a year in frames, to the last bit.
- **Legs** (`runners.cyr`): kiran sees how far somebody goes and climbs. A law of 1982 for mammals and birds says how hard that is by their weight, and two reserves of rasayan's what is left.
- **A date and a place for the world** (`world_time.cyr`, in the core), for the seasons and for 10.4.
- **In levels**: `plant`, `germs`, `decays` and `runner`.
- **To repair in dependencies**: one issue in vanaspati (L68), whose oak is grown in ten years.
- **Tests**: 137 suites with 6,425 checks now, with all 21 Rust tests of this phase, nine more references, 129 now, and two more fuzzers, 38 now. The oracle had nothing to object to, from the first answer on. 122 small mistakes on purpose that compile: 95 were noticed at once, 11 more are tested now, and the rest change nothing that can be seen. One showed that a check of a save without memory, in the physics suite as well, had never taken any memory away. On a busy machine a check of the questions to a language model failed now and then under qemu: it never gave more than four pieces of memory at a time, and an answer that is only a reason takes five.
- **Speed**: a frame for a hundred plants takes 0.86 ms, for a hundred crowds of germs 0.56, for a hundred who run 1.1, and a new latitude once 4.2; the least of 1,000 on a machine with much else to do. Plants, germs and stones may take a step once in a minute as well, and come to the same.
- **Not done**: a plant's collider doesn't grow along, and who swims or flies is taken to run as fast. How tall an oak is at what age came the same day, with vanaspati 2.2.1.

### Heavy bodies and shadows of lamps, 2026-12-30

The small change of row 59, both of it with the words that the maintainer said yes to.

- **`mass` in `physics`** ([ADR 013](../adr/013-bodies-from-a-scene.md)): in kg, however large the body is. It is read, written, checked, saved as the game has it by then, and another mass is another body.
- **`shadow = true` in a `light`** ([ADR 020](../adr/020-levels-that-are-seen.md), at its end): for lamps, on all six sides, and for spotlights, by soorat's atlas. A lamp looks again only when something within its reach has changed. A sun needs no word, and `kiran check` says so.
- **Two mistakes found on the way**: `KiranStage.shadows` was described as a switch, and nothing read it. And each frame left 96 bytes behind for good, 20 MB in an hour, as the stage made an arena each time; it keeps one now.
- **To repair in dependencies**: two names in itihas (L67), found by the repair in sankhya (L9).
- **Tests**: 131 suites with 6,214 checks now, and 113 on the card and no longer 81. Whether a pixel of the floor is in a shadow is worked out by plane geometry alone, for nine boxes around a lamp: none is wrong. About 110 small mistakes on purpose; those that weren't noticed at first are tested now, but for such as change nothing or need a card that refuses. One showed that the little distance which the sun's shadows need does nothing for a lamp's, so there is none.
- **Speed**: among a hundred things that stand still a lamp with shadows takes 0.02 ms of a frame and seven take 0.1; when they move in each frame, 0.5 and 3.3.

### Dependencies updated, 2026-12-30

Eight releases that stand on the same cyrius (row 55): soorat 2.4.0, hisab 3.6.2, dhvani 2.12.7, shabda 3.6.0, shabdakosh 3.5.0, chitra 1.5.0, majra 2.13.4 and hoosh 3.0.6. The stdlib is the same. Newer releases of sankoch and mabda want cyrius 6.8, so they stay.

- **What one hears of it**: "heard", "eyes" and some 12,000 other words are said right, and a program that speaks takes 14 MB less.
- **One thing less to work around**: shabda returns an error when there is no memory (L40), so kiran no longer sets 3.3 kB aside for each letter of a text.
- **What had to change**: one test, which went by how long a sentence was.

### Phase 10.2, 2026-12-30

Moods that go along with questions to a language model, and animals that follow their drives: `kiran-behavior`, `kiran-ai-behavior`, `kiran-creatures` and `kiran-brain`, on bhava 3.2.0, jantu 2.2.0 and mastishk 2.1.0 ([ADR 026](../adr/026-feelings-and-drives.md), [guide](../guides/behavior.md)). Four questions were asked at its beginning (rows 56 to 59).

- **Who somebody is and how they feel** (`behavior.cyr`): 15 traits and six feelings, by bhava's bundle in f64, so that nothing drifts (C69, C70). Feelings come by events and go by themselves. In words a mood has its right name now (C107).
- **How they think** (`cognition.cyr`): 1.1.0's numbers, and three laws of psychology within 1 ulp, which bodh's aren't (L66).
- **Animals** (`creatures.cyr`): nine drives. Hunger, thirst and tiredness grow in hours of the world, fear comes with whoever is near and has the tag, and an event tells when an animal wants something else.
- **The world's time** (`world_time.cyr`, in the core): one speed, which a game sets, changes or stops.
- **In levels**: `personality`, `creature` and `character`.
- **To repair in dependencies**: one issue in bodh (L66). L15 is done by bhava's bundle in f64.
- **Tests**: 131 suites with 6,179 checks now, with all 17 Rust tests of this phase, seven more references, 120 now, and two more fuzzers, 36 now. The oracle caught a logarithm that wrote its result over its own input, and a feeling that went by what is gone of it and not by what is left. The fuzzers found a time without end that made a feeling no number, and a drive that a game had written out of its limits. About 420 small mistakes on purpose: some 75 weren't noticed at first, most of which change nothing; what the others showed is tested now.
- **Speed**: a frame for a hundred animals takes 0.17 ms, 0.63 when they look out for a hundred wolves, 0.015 for the feelings of a hundred people; a text for a language model 2 µs.
- **Not tried**: what a real language model makes of a mood, as this machine has none.
- **Open**: `mass` in `physics` and `shadow` for lamps (row 59), a small change of its own after this phase.

### Drawing with soorat's own pipeline, 2026-12-30

soorat 2.4.0 can do all that kiran had filed there in M8 (L49 to L56), so kiran's own ways around it are gone ([ADR 020](../adr/020-levels-that-are-seen.md), at its end).

- **What one sees of it**: bumps, metal, shade and glow from a model's own pictures; shadows of leaves with their holes; saturation, contrast, brightness, vibrance, hue and dark corners of a `grading`.
- **How it is drawn**: files are read as whole models, figures are bent on the card, up to 64 things and 64 figures at a time, and as many lots as it takes. What is solid is drawn from near to far. kiran has 280 lines less, and uses no private name of soorat's any more.
- **Speed**: twenty moving figures of 10,000 corners each took 35.8 ms of a frame and take 1.7; a thousand things took 12.4 ms until the picture was there and take 7.0. `tests/graphics/speed.cyr` measures it.
- **What stays kiran's**: a little distance to the sun, without which the flat sides of a ball throw shadows on each other.
- **Tests**: 81 checks on the card and no longer 58: a crowd of a hundred, each picture of a surface, what goes off the card again, and each setting of a grading against the same one in memory. Boxes of random figures against such worked out by hand. The oracle's picture is met as before. The bending has left the oracle with kiran's own code for it, so there are 113 references now, and 6,029 checks in the 125 suites. Of the small mistakes on purpose a third went unnoticed at first; what was behind it is tested now.

### Phase 10.1, 2026-12-30

Heat that flows, things that wear and break, and wings that carry: five bundles, on ushma 2.1.0, dravya 2.2.0 and pavan 2.1.1 ([ADR 025](../adr/025-heat-blows-and-wings.md), [guide](../guides/dynamics.md)). The first phase of M10, the sciences; the questions for all four were asked at its beginning (rows 49 to 54).

- **The components** (`dynamics.cyr`): 1.1.0's four, with their JSON. Something warm can melt and boil.
- **Heat** (`heat.cyr`, `heat_bodies.cyr`): between two that touch, and to the air, which also takes what glows. Each exchange is exact in time, also through melting, so that a second at once is as good as 60 frames.
- **Blows** (`wear.cyr`): Hertz's theory for how strongly two hit each other, and Basquin and Miner for what that leaves.
- **Wings** (`wings.cyr`): lift and drag up to the stall and beyond, and one set of equations for all wings of a body, so that nothing light shakes itself to pieces.
- **In levels**: `heat`, `breaks` and `wing`. **In physics**: functions that go along with a step.
- **Changed on the way**: blows went by the stress wave in a bar at first. A test showed that a marble then breaks a floor; dravya has the theory that knows sizes. How fast two meet was guessed from how they fly apart, until a test let something slide along a floor; now impetus says where and in which direction they touch. And wings had the force of the beginning of a step, then of small parts of it, until the fuzzer was content.
- **To repair in dependencies**: one issue each in ushma (L64) and dravya (L65), one more crash in impetus's (L28); what pavan lacks is on its own roadmap (L63).
- **Tests**: 125 suites with 6,022 checks now, with all 15 Rust tests of this phase, 11 more references, 114 now, and three more fuzzers, 34 now: they find that heat is neither lost nor made, that whoever breaks is told once, and that still air makes nothing faster. About 1,500 small mistakes on purpose: some 300 weren't noticed at first, most of which change nothing; about twenty showed gaps in the tests, now closed. Reading it once more found that something that was just melting went on with that when a game had made it cold.
- **On real machines**: the suites say the same on an ARM and a Windows machine.
- **Speed**: a thing that cools takes 4 µs, two that touch 7, a blow 6, a wing 9, and heat that is given 0.6.
- **Open**: a level can't say how heavy a body is.

### Phase 9.3, 2026-12-30

Figures that a language model answers for: `dist/kiran-ai.cyr`, behind the core and the client of hoosh 3.0.4 ([ADR 024](../adr/024-figures-that-are-asked.md), [guide](../guides/language-models.md)). With this milestone M9, network, scripts and AI, is complete.

- **Calls that wait** (`daimon.cyr`): 1.1.0's client, with a token and a limit for the time. daimon is spoken to as it is today (C104, C105), and can be told that the game goes.
- **Figures** (`ask.cyr`): a question comes back at once, and the answer is an event (C106). Each figure has a description. Four are asked at a time, one question of each; a game that ends waits for nobody.
- **Aloud** (`ask_voice.cyr`): whoever has a voice says the answer, a long one in parts.
- **To repair in dependencies**: one issue in hoosh (L61). Two notes about the stdlib (L62).
- **Tests**: 118 suites with 5,697 checks now, with all 8 Rust tests of this phase. They bring a small hoosh and daimon of their own, which also refuse, break off, say too much, take too long and speak no HTTP. One more fuzzer, 31 now, sends damaged answers and takes memory away. Mistakes on purpose, nearly all of 500: 94 weren't noticed at first, of which about ten showed gaps, now closed. Reading it once more found that a reason from elsewhere could add lines to the log, and with it the name of a player on another machine (9.1): no value in the log can have line breaks any more.
- **Against the real ones**: a hoosh 3.0.6 with a token and a made-up model behind it, and a daimon 2.6.0. 2,000 questions left 0.2 MB, and nothing in size. With an encrypted address it wants a certificate that the system trusts.
- **On real machines**: the suites say the same on an ARM and a Windows machine.
- **Speed**: a question costs its frame 3 µs, a frame while 200 wait 4 µs, and the way there and back 0.2 ms.
- **Not done**: no real language model was asked, as there is none on this machine.

### Phase 9.2, 2026-12-30

Scripts that are told something and answer: `dist/kiran-script.cyr`, behind the core and, on Linux, kavach 3.14.10 ([ADR 023](../adr/023-scripts-that-answer.md), [guide](../guides/scripts.md)).

- **Who has one, and messages** (`script.cyr`): 1.1.0's component, messages, lists and settings, with their JSON. A message can be for all who have a name.
- **Questions and answers** (`script_answer.cyr`): a script is told the message, its state and its entity, and answers with a state, messages and six commands (C101). Two small bundles let it play sounds and speak, and a game can do any command in its own way.
- **Beside the game** (`script_run.cyr`): modules in kavach's sandbox, up to four at once, each limited in steps, memory, output and time (C103). Answers have their effect in the order of the questions (C102). A game can wait for them, and is then the same every time.
- **In levels**: `script`, which is saved with what the script remembers. `kiran check` tells of one that isn't there.
- **In the core**: a quaternion that is turned further, to the nearest f32, and the strict reader of 9.1, which scripts use as well. It now says where a wrong word is.
- **To repair in dependencies**: three issues in kavach (L60).
- **Tests**: 114 suites with 5,533 checks now, with all 33 Rust tests of this phase, and one more reference, 103 now. Small modules run in the suites: they loop without an end, ask for too much memory, sleep, look for files and say too much. Where none can run, each check says what is so there. Two more fuzzers, 30 now: one damages answers, the other lets modules run while entities come and go, the engine begins anew and memory runs out; the first showed that broken text would have got into saved levels. 1,100 mistakes on purpose: some 190 weren't noticed at first, of which about twenty showed gaps, now closed, and one a fault: a memory limit of 0 was none. Two more faults were found by reading, and a script in C, written as the guide says, found that the log cut off the reason.
- **On real machines**: the suites say the same on an ARM machine with its own `wasmtime`, and on a Windows machine without one. Under qemu only one thread waits for modules in the suites: there a program with several threads that starts another one hangs now and then, which it did in none of 1,440 runs on the ARM machine and 4,320 on x86_64.
- **Speed**: a script takes 5.8 ms, and four at once 1.7 each; a frame with sixteen beside it 2 µs more. An answer is read in 7 µs.
- **Not done**: scripts on Windows, where the suites hold what is so instead: each script keeps its state.

### Phase 9.1, 2026-12-30

Several machines and one world: `dist/kiran-net.cyr`, behind the core and majra's relay 2.13.2 ([ADR 022](../adr/022-several-machines.md), [guide](../guides/multiplayer.md)). The first phase of M9.

- **1.1.0's parts** (`net.cyr`, `net_text.cyr`, `net_sync.cyr`, `net_channel.cyr`): messages and their lists, snapshots and deltas, areas, smoothing, prediction, clocks, and a channel that now hands messages on in their order (C55, C98). An entity has a turn in them, and a delta says who is gone (C99).
- **A connection** (`net_wire.cyr`, `net_line.cyr`), which 1.1.0 doesn't have (C100): UDP, joining with a proof of the address, pieces that are sent again, and messages that wait when a game doesn't read them. A Windows machine can be the server as well.
- **In step** (`net_share.cyr`): places, turns, owners, who hangs on whom, who comes and who goes, of whoever is shared. A level says `shared = true`. Whom a player steers moves at once and is put right by the difference.
- **Read strictly** (ADR 011's open point): messages by a reader of kiran's own, components by the generated one, whose result is written once more and compared. A text with far too much in it is refused before it is read: 8 MB of nothing but numbers would have taken almost a second.
- **In the core**: `kiran_scene_spawn_prefab`, and handlers are told what the scene is called.
- **To repair in dependencies**: one issue in majra (L59). Two gaps of the stdlib and the compiler are noted for the next pin (L58).
- **Tests**: 108 suites with 5,234 checks now, with all 61 Rust tests of this phase, one more reference, 102 now, and 10,863 answers about smoothing, turns, areas, predictions and clocks, none wrong. A network in memory loses, doubles and reorders packets as told; 66 checks are about packets made by hand. Two programs that lose a quarter of their packets agree on x86_64, ARM and Windows. Two more fuzzers: one sends a server and two players damaged and made-up packets and takes memory away; it found five faults, all where memory runs out or somebody comes at the very moment in which somebody else goes. 415 mistakes on purpose: 117 weren't noticed at first, of which some 45 showed gaps, now closed. One more fault was found by reading.
- **Speed**: a step of a server with 1,000 who move and four players takes 0.5 ms; with 100 it takes 0.05.
- **On real machines**: the six suites say the same on a Windows and an ARM machine. Over the network a server on Linux had one of each as its player, and Windows was a server with a player beside it.
- **Not done**: bodies of physics on the machines of players are moved by the game ([guide](../guides/multiplayer.md#bodies)).

### Phase 8.2, 2026-12-30

How pictures look: `dist/kiran-images.cyr`, behind the bundle for models, on ranga 2.5.0 ([ADR 021](../adr/021-how-a-picture-looks.md)). With this milestone M8, rendering, is complete.

- **The settings** (`grading.cyr`, in the core): 1.1.0's seven, with their JSON. A camera or the world has them, a level says them, and the renderer is told. The exposure is seen on the screen, and the others since soorat 2.4.0 (see above).
- **Filters** (`filters.cyr`): ten, in lists, with their JSON. An entity that has some shows its picture as they make it. What they have made is kept once for each list, up to 128 MB.
- **Pictures in memory** (`tones.cyr`): grading, and how bright a picture is on average, to the nearest number (C67). `kiran_soorat_pixels` hands out the last frame.
- **To repair in dependencies**: one issue in soorat, and two in ranga (L56, L57).
- **Tests**: 101 suites with 4,714 checks now, with the Rust test of this phase; exposure and average are held against the oracle. A fuzzer applies random lists to random pictures, damages their JSON, and lets entities change and hide with too little memory; it found nothing. 265 mistakes on purpose: 46 weren't noticed at first, of which ten showed gaps, now closed.
- **Speed**: a picture of 1024 × 1024 takes 1 to 50 ms for most filters and 140 for the hue, once; after that a hundred entities with filters take 0.06 ms in a frame.

### Phase 8.1, 2026-12-30

kiran draws all that is visible in a world: `dist/kiran-models.cyr`, which works out what there is to see, and `dist/kiran-rendering.cyr`, which draws it on a graphics card ([ADR 020](../adr/020-levels-that-are-seen.md), [guide](../guides/graphics.md)).

- **What is seen of an entity** (`looks.cyr`): a model or a simple shape, a picture, a camera; a light is now a lamp, a sun or a spotlight with a colour. Levels say it in five words, `model`, `picture`, `light`, `camera` and `film`, which are read, written, checked and compared like the others, and which prefabs can have too.
- **Models from files** (`models.cyr`): pieces and where they are, surfaces, glass, leaves with holes, what is seen from both sides, bones and movements; limited in how much a file can ask for.
- **Figures that move** (`figures.cyr`), each corner within 1 ulp, until soorat has a pipeline for them.
- **A frame** (`stage.cyr`) for every `KiranRenderer`, with daylight where a level has no light. A game can leave it open and add things of its own.
- **On the card** (`soorat.cyr`, `card.cyr`): lights, shadows, up to 32 surfaces in one go, smooth edges, lines, pictures; into a window or into a PNG.
- **`kiran-show`**, the viewer. Its window wasn't tried here, as this machine has no Wayland desktop running for it; into a picture it was.
- **Six things to repair in soorat** were filed there (plan §9, L49 to L55), and its 2.1.2, released the same day, has all of them. kiran's stand-ins are gone since it uses 2.4.0 (see above).
- **Tests**: 99 suites with 4,574 checks now, with 19 Rust tests of this phase; two that only name what 1.1.0 re-exports are not carried. The gate `graphics` is new: it draws on this machine's card (Radeon), looks at pixels in 55 checks, and holds one picture against `scripts/oracle/picture.py`, which works it out by itself. Running the suites on ARM found a record that was one number too short, which nothing had shown on x86_64; counting what is left in memory found a figure that asked its model after that was gone; and looking at the example level found a tree without a trunk and faint shadows on a ball. A fuzzer puts random bytes into models; it played 48 more beginnings, and found that soorat crashes when memory runs out while it works out bones. 574 mistakes on purpose: 160 weren't noticed at first, of which some twenty showed gaps, now closed. One of them led to shadows that were missing in large levels seen from far above. The suites say the same on real Windows and ARM machines.
- **Speed** at 1280 × 720, of the processor: 0.7 ms for one thing, 1.5 for a hundred with as many surfaces, 8 for a thousand of two shapes, 1 of which is kiran telling the renderer. A figure takes 0.24 µs for each of its corners.

### Phase 7.4, 2026-12-30

Films whose time goes on and whose sound is heard: `dist/kiran-media.cyr`, behind the bundle for sound files ([ADR 019](../adr/019-films-without-pictures.md)). With this milestone M7, sound, is complete.

- **Which film, and how far** (`media.cyr`): 1.1.0's component with its states and its JSON; `kiran_media_play`, `kiran_media_pause`, `kiran_media_stop`, and `kiran_media_source` for another film.
- **Its sound, packet by packet** (`film_sound.cyr`): of a film only the table is read, and then each packet when it is about to be heard. The samples are those of the film decoded whole, to the last bit, and at 48,000 frames a second those of ffmpeg.
- **Its time** (`films.cyr`): it goes on with the sound by a block at a time, stops, ends, begins again, or goes on from where a game puts it. A film that nobody hears costs next to nothing, and is at the right place when somebody comes.
- **Three things to repair in dependencies** are filed: in shravan a way to decode packet by packet, and noise that is the same each time; in dhvani a filter that is worked out anew for each frame (plan §9, L47 and L48).
- **Tests**: 93 suites with 4,285 checks now, with all 5 Rust tests of this phase; the films for them are made by `scripts/test_films.sh`. One more fuzzer, 24 now, puts random numbers into films and plays them in blocks of any length and with too little memory; it found that a film which was taken away and given again went on in its middle. It played 12 more beginnings. 202 mistakes on purpose: 76 weren't noticed at first, of which some eight showed gaps in the tests, now closed, and a few were code that nobody needed, now gone. The sound of eight films has the same bits on x86_64, aarch64 and Windows, and the suites say the same on real machines.
- **Speed**, for a block that is heard for 21 ms: 0.28 ms for a film with 48,000 frames a second, 1.7 with 44,100, and 0.05 when nobody hears it. The block in which one begins takes 0.8 ms, and 7 with 44,100.

### Phase 7.3, 2026-12-30

Figures that speak and animals that call: `dist/kiran-voice.cyr`, on svara 3.15.0, shabda 3.3.0 and prani 2.4.0, behind the bundle for audio ([ADR 018](../adr/018-figures-that-speak.md)).

- **Who has a voice** (`voices.cyr`): 1.1.0's two components and two requests, with their JSON, and what the maintainer decided: `of` says who speaks, and the name varies it.
- **A text** (`speech.cyr`), one sound at a time: as long as svara plans it, and as loud as Fletcher measured each sound in 1929. The table was read in the scan of his book, not taken from memory.
- **A call** (`calls.cyr`), 5 ms at a time, of prani's parts. In a mode for the tests it is `crvoice_vocalize_with_intent` to the last bit, for more than 110 calls.
- **In a world** (`talk.cyr`): one text after the other, cut off by `speaking` = false, with `voice` in levels, voices of the game's own and six languages.
- **Seven faults in svara and prani** came to light by measuring what is heard: speech at twice the speed it was planned at, an s louder than a vowel, a vibrato that stands still, a vowel that takes ten times as long as others; a throat that begins anew every 20 ms, clicks where a mouth moves, and voices 40 dB apart. kiran stands in for all but the slow vowel. All are filed there (plan §9, L40 to L46), as is all else that dependencies have to repair: 22 issues in 13 repositories, at the maintainer's word.
- **`A | B =>` in a `match` is one number** and not two alternatives. That was wrong in the room fuzzer of 7.2 as well, which did some things less often than it should. It does now, and 20 more beginnings of it pass.
- **Tests**: 90 suites with 4,158 checks now, with all 11 Rust tests of this phase and its five benchmarks. One more fuzzer, 23 now, gives random figures and animals any bytes to say, cuts them off, moves and removes them, and takes memory away; its sound is fetched in pieces of other lengths. It played 24 more beginnings. 318 mistakes on purpose: 80 slipped through at first, of which some twelve showed gaps in the tests, now closed; the others change nothing that can be heard. Speech and the calls of all thirteen species have the same bits on x86_64, aarch64 and Windows, and the suites say the same on real machines.
- **Speed**, for a block that is heard for 21 ms: 1.8 to 2.9 ms with eight who speak at once, and 1.5 to 2.3 with eight wolves that howl. A sentence takes 0.2 ms to begin, and a howl 2.9. Without the pieces a howl took 28 ms at once.

### Phase 7.2, 2026-12-30

Rooms, walls and doors that are heard: `dist/kiran-acoustics.cyr`, behind goonj 2.4.0 and the bundle for audio; and words for them in levels.

- **As numbers** (`acoustics.cyr`): 1.1.0's rooms, sources, openings, walls, engine and echo, with their JSON. The air in a room is what its walls enclose, whichever way they are turned (C3), and directions needn't have the length 1 (C56).
- **As sound** (`rooms.cyr`): who is in which room, what is between a sound and the ears, through which doors it gets there, what echoes, and how fast things move. How that is worked out, and where it is simple, is in [ADR 017](../adr/017-rooms-that-are-heard.md).
- **In levels** (`words.cyr`): `room`, `wall`, `door`, `weather` and `machine`, each described in one line, by which it is read, written, checked, copied and compared. `voice` follows with 7.3.
- **Against the oracle**: eight functions over 3,220 calls, none wrong. How loud goonj's network of delays gets was worked out a second time in Python: by the formula for independent delays it would have been up to 1.8 times too loud, so it is measured when a room is entered.
- **goonj ends the program when memory is out** (plan §9, L39), and never gives any back. kiran makes the parts of its network itself, and what is between two places as well; both were compared with goonj's own.
- **Tests**: 85 suites with 3,987 checks now, with all 22 Rust tests of this phase, and 24,427 answers, none wrong. What is heard is held against the formulas of ADR 017: through walls in all eight bands, through doors, hatches and windows, over three doors and not over four, in warm and in cold air. The same house tilted and far away, or built half as large on something twice as large, sounds the same. One more fuzzer, 22 now, plays 24 random worlds with rooms, doors and walls that come and go, two of each, whose sound is fetched in pieces of other lengths, and played 576 more once. About 800 mistakes on purpose: 225 slipped through at first. Some twenty of them showed gaps in the tests, now closed: the listener was always at 0, 0, 0 and never moved up or down, and rooms were never made larger by their entity. The others change nothing that can be heard, or the oracle and the fuzzer are there for them. All suites of this phase say the same, line for line, on a real Windows and on a real ARM machine
- **The fuzzer led to three faults**, repaired: an empty sound that goes round ended the program (from 7.1), and how high something is heard depended on how much sound is fetched at a time, for what had just begun and when somebody else began to listen
- **Speed**, for a block that is heard for 21 ms, with 32 sounds: 1.1 ms without rooms, 1.7 in one, 3.2 in a house of nine rooms with doors, and 3.0 when all sounds move. A block in which the listener comes into another room takes 6.7. Measured three times, on a machine that other work kept busy

### Phase 7.1, 2026-12-30

The finished sound of a world, on dhvani 2.12.5: `dist/kiran-audio.cyr`, and three bundles that go behind it, for sound files, for weather and machines, and for collisions that are heard.

- **What makes a sound** (`sounds.cyr`): 1.1.0's components, with their JSON, their fades (C66, C74) and what sets a sound off. New is `of`, what a sound is of.
- **What is heard** (`mix.cyr`): `kiran_audio_render` makes left and right of all of it, in blocks of 1,024 frames, and the same to the last bit however many one asks for at a time. A sound whose speed is 1 comes out as it went in, to the last bit. Left and right go by the direction (C88), for a camera or anybody else who listens.
- **From files** (`sound_files.cyr`), by shravan: also on Windows, where the port has a stand-in for a function that is missing there (plan §9, L16). And `kiran_audio_save` writes a WAV file.
- **Made** (`sound_made.cyr`), by garjan and ghurni: 32 kinds of weather, water, footsteps and blows, and 15 of machines.
- **How it is simple** is in [ADR 016](../adr/016-sound-that-is-finished.md): two loudspeakers know no front and back, a sound is read whole, and loudness is a straight line.
- **Against the oracle**: fades, loudness by distance, both sides by the direction, volumes and the clock, over all numbers that there are. The two sides are new in both references: once by roots of fractions, once by MPFR's arc tangent, sine and cosine.
- **Found on the way**: shravan reads and writes silence until its constants are set up (L36), which the first test of a file saw. A file with a frame in a second would have become gigabytes. garjan can't make some of its sounds with fewer than 16,000 frames in a second. And the compiler refuses a program with dhvani when dead code is to be taken out, though nothing is wrong (L34).
- **Tests**: 81 suites with 3,721 checks now, with all 30 Rust tests of this phase, one more reference, 98 now, and 22,807 answers, none wrong. One more fuzzer plays 24 random worlds with every kind of sound, two of each, whose sound is fetched in pieces of other lengths, and played 576 more once. About 400 mistakes on purpose: some twenty showed gaps in the tests, now closed, such as a blow that lost half its samples; the others change nothing that can be heard, or the oracle and the fuzzer catch them. The seven suites say the same, line for line, on a real Windows and on a real ARM machine, and files of ten kinds that ffmpeg has made are read alike on all three targets.
- **From phase 6.2**: another row of random numbers for the oracle showed a quaternion of length 1 that was 1.09 ulp off, in a number 10^315 times smaller than the largest. It was rounded twice, and is rounded once now
- **Speed**, on a machine with cores to spare (with all of them taken by others it was 2 to 2.6 times as long): a block of 1,024 frames at 48,000 a second, which is heard for 21 ms, takes 0.52 ms with 32 sounds that are everywhere, 0.91 with 32 that have a place, 1.7 with 32 at another speed, 0.14 with rain and 0.40 with an engine. 1.1.0 has no benchmark for it.

### Phase 6.4, 2026-12-29

People who go somewhere, on raasta 2.1.0: `dist/kiran-navigation.cyr`, and `dist/kiran-navigation-bodies.cyr` for those who have a body, behind either kind of physics. With it M6 is complete.

- **Who goes where** (`nav.cyr`): a `KiranNavAgent` with 1.1.0's functions. A point is reached by the exact distance (C58), and the way there is raasta's.
- **Walking** (`walk.cyr`): `kiran_nav_go_over_grid` and `kiran_nav_go_over_mesh` send somebody from where they are, and `kiran_nav_walk` lets everybody walk. They stop at each point on the way however long a frame is, step aside for each other, make way when they stand, and go back afterwards. Of 47 who are sent to one place all come to rest around it.
- **With a body** (`walk_bodies.cyr`): walls stop them, they push crates, and a blow carries them off for a while.
- **How it is simple** is in [ADR 015](../adr/015-people-who-walk.md): stepping aside knows of no walls, and nobody walks around a crate that has been pushed into the way.
- **Against the oracle**: whether a point is reached and how fast to go, over all numbers that there are: 24,011 answers, none wrong. Both references know now that a point nearer than 2^-23 counts as reached, as raasta documents it.
- **A gap in raasta** (plan §9, L32): nothing public puts a point into a `RaastaBuf`.
- **Tests**: 74 suites with 3,492 checks now, with all 12 Rust tests of this phase; four more there were of raasta's own types, which are not carried. Two more fuzzers with 100 worlds each, and 3,200 more once: ships, walls, people who are moved about, and too little memory. They found that a speed without an end went nowhere. 410 mistakes on purpose: 117 were left, about twenty of them gaps in the tests, now closed, and closing one of these showed a real mistake: who waited beside a place that was taken never went there. The others change nothing that can be seen, or the oracle and the fuzzers catch them. The suites say the same, line for line, on a real Windows and on a real ARM machine.
- **Speed**: a hundred people who meet nobody take 94 µs in a frame, and 490 µs close together. A step of one takes 68 ns. A way over 20 by 20 cells takes 8 µs, over 50 by 50 22 µs, and the field for all of 20 by 20 cells 69 µs; those three are raasta's own.

### Phase 6.3, 2026-12-29

Water, on pravash 2.2.0: `dist/kiran-fluids.cyr`, and `dist/kiran-fluid-bodies.cyr` for what floats in it, behind either kind of physics.

- **Water** (`fluids.cyr`): a `KiranFluid` is a resource of the world, with 1.1.0's functions and settings (`kiran_fluid_water_2d`) and with a new `kiran_fluid_pool`, in which water comes to rest. In 1.1.0's settings a pool boils.
- **Taps** (`taps.cyr`): an entity with a `KiranFluidEmitter` pours where it is and as it is turned, side by side as wide as its water needs, and waits at `max_particles`. How many drops are due is exact, however long a game runs (C10).
- **What floats** (`fluid_bodies.cyr`): after `kiran_fluid_carry` a body with a `KiranFluidBody` is lifted part by part, so that a crate that has tipped rights itself; it is slowed, taken along by a current, and splashes unless it is `calm`. How all this is worked out, and where it is simple, is in [ADR 014](../adr/014-taps-and-things-that-float.md).
- **Against the oracle**: how many drops are due, and the lift of something of a given size, over all numbers that there are. None is more than 1 ulp off, up to 2^63 drops.
- **Two gaps in pravash** (plan §9, L30 and L31): thin water pulls itself together, for which kiran has a step of its own made of pravash's parts, and drops crowd at walls, so that a pool settles by a row or two.
- **Tests**: 69 suites with 3,339 checks now, with 19 Rust tests of this phase; two that only name what 1.1.0 re-exports are not carried, and 24,003 answers about drops and lifts, none wrong. Two more fuzzers play 12 worlds each with taps, bodies and too little memory, and played 480 more once; they found drops that a body had pushed through the floor. 460 mistakes on purpose: 138 were left, some thirty of them gaps in the tests, now closed; the others change nothing that can be seen, or the oracle and the fuzzers catch them. The seven suites that matter here say the same, line for line, on a real Windows and on a real ARM machine.
- **Speed**, with a load of 4: 1,000 drops in a flat pool take 27 ms for a 60th of a second, in 18 steps of 1.4 ms, and 19 ms on four threads. pravash's own step takes 1.5 ms. Ten balls that float in it don't show. So a game at 60 frames a second can have about 500 drops of water. 1.1.0 has no benchmark for it.
- **Seen on the way**: under load the wine server crashed once, and once a check of paths failed there that has nothing to do with this phase. Neither came back in two whole runs and six of that suite, nor on a real Windows.

### Phase 6.2, 2026-12-29

The same for three dimensions, `dist/kiran-physics-3d.cyr`, on impetus's 3D bundle. A program has one of the two.

- **Bodies turn freely** (`motion_3d.cyr`): a `KiranBodyPlace` has a quaternion and a `KiranVelocity` three spins. 1.1.0 knew the angle around z alone, and stood a body upright again when the game moved it (C83). A quaternion of another length than 1 counts as the turn it stands for, and one of nothing but 0 as none. `kiran_body_place_turn` takes an axis and degrees, as a scene does.
- **Bodies from a scene** (`body_spot_3d.cyr`): all the turns on the way up, one after the other, also in a mirror ([ADR 013](../adr/013-bodies-from-a-scene.md)). A saved one says its axis and degrees.
- **What is shared**: bodies, colliders, the step, events, rays, outlines and scenes are the same files in both bundles. For that 6.1's files were cut anew, and an outline has a `place` now, in both.
- **Against the oracle**: outlines, a quaternion of length 1, and place, turn and size of a scene's bodies, by two methods: Hamilton's product in exact numbers, and matrices with Shepperd's way back in MPFR. None is more than 1 ulp off.
- **Tests**: 63 suites with 2,997 checks now. 1.1.0 ran its tests of physics for both kinds, so the port's suites are shared, too (`tests/physics/*.cyr`), with the two Rust tests that only 3D has. The fuzzer plays its games in 3D as well. The ledger and the gates know files that suites share, two programs that answer the oracle, and three that use a bundle. Mistakes on purpose in the files for bodies showed a few gaps, now closed, and some code that nothing needed, now gone. Of the last 240, 33 got through: one was a table that lies exactly half around, which is an edge for the oracle now; the rest change nothing that can be seen.
- **Speed**, on a machine with a load of 12: a step with 100 bodies takes 420 µs, of which 360 are impetus's own (2D there: 139 and 95). An outline beside its body takes 6 µs, a body is registered in 6.2, and 100 bodies on 100 turned tables are spawned in 5.7 ms.

### Phase 6.1, 2026-12-29

The first bundle beside the core, `dist/kiran-physics.cyr`, on impetus 2.1.0. A game without bodies carries none of it.

- **Bodies** (`bodies.cyr`, `physics.cyr`): what an entity says of its body and of what it collides with, and a step that hands over what the game has written since the last one, number by number, and tells who has met and who has parted. Bodies are gone through in the order of their entities, so whoever registers them in another order gets the same game, to the last bit. A body is woken when what it lies on goes or moves, and not pushed by that.
- **Bodies from a scene** (`physics_scene.cyr`): in the world, turned and as large as the entity is there, however many it hangs on ([ADR 013](../adr/013-bodies-from-a-scene.md), C81). When the scene changes, a body that is only elsewhere is moved and keeps its speed, also when it was the table under it. Saved is what the body is by then.
- **Outlines** for an editor (`physics_shapes.cyr`): hulls are among them (C53), and they are where the body is and not where a component says (C54).
- **The core** tells handlers more than before: how far an entity is turned and how large it is, that something above it has changed, and that it is about to go. And whoever knows what a body or a sound is by now can say so when a scene is saved (`kiran_scene_handle_saving`).
- **Against the oracle**: outlines, and place, turn and size of a scene's bodies, by two methods, over what games have and over all sizes of numbers: none is more than 1 ulp off. The first version told with some parents that are stretched 10^54 times more one way than the other whether a body is mirrored, and was wrong; it computes that another way now.
- **Looked for first**: impetus has all shapes, materials, rays, particles and events; kiran adds none of its own. What it lacks is in the plan's §9 (L27, L28). It crashed without memory over a hull; kiran asks for the room first.
- **Tests**: 59 suites with 2,818 checks now, with all 49 Rust tests of this phase, eight of them of scenes and reloading. The fuzzer plays 1,200 random games against a plain list of who has a body and who touches whom, and changes 800 random scenes into others, whose bodies then have to be where a new world has them. 420 mistakes on purpose in the four files: 75 got through at first. Some twenty of them showed gaps, now closed, such as damping that no test looked at; the rest change nothing that can be seen, or only a line of the log.
- **Speed**, on a machine with a load of 6: a step with 100 bodies takes 119 µs (1.1.0's last record: 127), of which 86 are impetus's own. A body is registered in 1.4 µs, an outline takes 1.8 µs (59 ns stood here first, for an entity without one), and 100 bodies on 100 turned tables are spawned in 3.6 ms, 36 µs each.

### Phase 5.5, 2026-12-29

With it **M5 is done, and the core is complete**: `kiran check` and `kiran run` work on CYML and TOML scenes, and salai's three modules, `scene`, `world` and `render`, are there.

- **The program** (`programs/kiran.cyr`, `src/main.cyr`): `kiran run` loads a scene, puts it into a world and says what is there, as in 1.1.0; it plays no game. `kiran check` looks for mistakes. What the program does is in no bundle, so a game carries none of it. `cyrius distlib` makes the core's bundle of the modules in `[build]`, so its file isn't there.
- **Looked for first**: the stdlib reads the words of a command line (`args`, `flags`), and does so here. hada, katachi and ayatsuri say what is wrong behind their name, and give 2 for a wrong command line; kiran does the same.
- **Other than 1.1.0**: C80. `run` tells a scene's mistakes as well; 1.1.0 wrote some of them into its log, which its program showed. `--help` and `--version` are there as before, in kiran's own words.
- **The version** stands in `programs/kiran.cyr` as in `VERSION`, and the gate compares the two. Until M11 it is 1.1.0.
- **A new gate, `program`**: it calls the program with the 21 command lines of `tests/program.txt`, on three targets, and compares every character and the exit code.
- **Tests**: 54 suites with 2,587 checks now, with all 25 Rust tests of this phase: five of the program and 20 that use the core's parts together. 178 mistakes on purpose in the program: 23 were left. Six were gaps, now closed; the gate `program` sees four of the others, and the rest change nothing that can be seen.

### Phase 5.4, 2026-12-29

- **The profiler** (`profiler.cyr`): how long the last frames took, how many were slow, the systems in the present one, and an average for each, with a text for the screen. Times are whole nanoseconds; the average of a system is kept as a triple-double, so it doesn't stand still when it is a few nanoseconds off.
- **Assets** (`assets.cyr`): a number for each file of a game, its kind by the ending of its name, its size, and whether it has changed. Files that aren't there yet are told of once they are.
- **The loader** (`loader.cyr`): reads files in the order in which they were asked for, so many in each frame, checks each path right before, and hands over the bytes or says why not.
- **The pipeline** (`preprocess.cyr`): the steps for a game's files as a list, with 1.1.0's JSON, which the compiler reads and writes. A step only says what it would do, as in 1.1.0. **hada can put its two in now**: `kiran_pipeline_run` is the place.
- **Looked for first**: hada makes textures from a list of rules, and looks after its own sources; it doesn't know a game's other files. mabda takes the times of the graphics card, and games such as encom-hits hold their own frames to 60 a second, without a record of them. The clock, reading files, maps and JSON are the stdlib's.
- **Other than 1.1.0**: C30, C31, C35 and C46 to C48. A path is kept in its plain form, so that `a/./b.png` is `a/b.png`; 1.1.0 did so, but not for `./a/b.png`. A CYML file is a scene (ADR 010). A quality past 100 is refused, and so is a kind that there isn't, in a call as in JSON. An asset that can't be had is an error that says why, where 1.1.0 gave the number 0.
- **To know**: a frame is slow past a 60th of a second. On a screen with 60 pictures a second about every other frame is a little longer than that, so a game that waits for the screen wants a higher limit: `kiran_profiler_init_with`. It was no other in 1.1.0, whose limit was 0.003 ms higher.
- **Tests**: 52 suites with 2,499 checks now, two of the new ones for log lines, with all 41 Rust tests of this phase, two more references, 93 now, and 17,207 answers, none wrong. One more fuzzer: 60,000 paths against their plain form worked out name by name, files that come, change and go in 600 folders, frames against plain sums, and 12,000 damaged pipelines as JSON. 686 mistakes on purpose: 92 were left. Seventeen were gaps in the tests, now closed, and two lines did nothing and are gone. The others change nothing that can be seen.
- **Speed**, on a machine with a load of 6, against 1.1.0's last records: 100 files are registered in 0.64 ms (1.2 to 6.6), one is found by its path in 0.15 µs (0.11), the steps for a kind in 0.13 (0.12). A look at 100 files that aren't there takes 55 µs. The profiler takes 0.8 µs for each system in a frame, which 1.1.0 never measured

### Phase 5.3, 2026-12-29

- **Animation** (`animation.cyr`): which animation somebody plays, and how one goes over into the next when something is turned on. It says which clips to show, at which second, and how much of each; clips themselves are soorat's, and mixing poses is ayatsuri's.
- **Gizmos** (`gizmos.cyr`): lines, boxes, balls, rays and points for one frame, which every system can add to. What draws them comes with 8.1, on soorat's lines.
- **Looked for first**: ayatsuri plays and fades the movements of a rig, but doesn't say which one comes when. That is `AnimState`'s work, and stays kiran's (its ADR 0009). soorat has clips and lines for the graphics card. raasta draws its own meshes and paths. JSON is the compiler's for an animation and a transition; the frame around them has numbers that may be missing, for which it has none.
- **Other than 1.1.0**: C6, C7, C13, C78 and C79. The last two were asked. A frame lets time pass by one call and says what to show by another. A speed or a time that is no number moves nothing, where 1.1.0's time was a NaN from then on. Backwards an animation that plays once begins at its end. JSON may leave out all but the animations.
- **To know**: times are added up as the f32s that they are. 0.1 s and 0.2 s are a little less than the f32 0.3, so a blend of 0.3 s is over one frame later. At 50 and 100 frames a second that happens, as the f32s of their frames are a little less than 1/50 and 1/100; at 30, 60, 120, 144 and 240 it doesn't.
- **Found by the tests**: at the end of an animation that plays once, what was too much of the last frame was kept when it was too little to be seen, which is the mistake of 5.2 once more; the sweep over the whole range of f32s found it. One whose length has no end began at infinity when it went backwards. Both are repaired.
- **Tests**: 46 suites with 2,295 checks now, with all 22 Rust tests of this phase; one more reference, 91 now, and the one for blends was written anew; 14,985 answers, none wrong. One more fuzzer: 4,000 figures with up to eight animations and 16 transitions against the same thing written again in plain f64s, 20,000 damaged JSON texts, and gizmos without memory. 532 mistakes on purpose: 52 were left, some of which only show with poisoned memory, as the gate fuzzes. Eleven were gaps in the tests, now closed, and five lines did nothing and are gone. The others change nothing that can be seen.
- **Speed**, on a machine with a load of 8, against 1.1.0's last records: a figure takes 0.18 µs in a frame (0.009), 0.53 while it goes over into another animation (0.007), and 0.23 with ten transitions to look at (0.005). A thousand figures are about 1 % of a frame at 60 frames a second. A hundred shapes take 4 µs. As probe P4 had it, about 0.2 µs for each

### Phase 5.2, 2026-12-29

- **Cameras** (`camera.cyr`): the matrices of a camera, with perspective and flat. What lies above the line of each fraction is worked out without any error (`exact.cyr`), so that an element that is nearly 0 is right, and one that is 0 is 0.
- **What they see** (`frustum.cyr`): boxes, and whether a camera or a matrix has them in its picture. f64s answer nearly always, with a bound for how far off they can be; where that can't tell, it is done once more without any error.
- **What moves them** (`controllers.cyr`): around a place, free, or behind somebody. The exact value behind each number is kept from frame to frame.
- **What is drawn** (`render.cyr`): pictures, meshes, colours and cameras as values, what a type has to do to be a renderer, and the one that only remembers. The renderer for graphics cards comes with 8.1.
- **Looked for first**: hisab has no frustum and leaves it to kiran. Its projections have OpenGL's depth of -1 to 1, where 1.1.0 and soorat have 0 to 1, and its view matrix loses digits of the camera's place when they cancel out. katachi's camera frames one model, and bsp's frustum is flat and in fixed point. Vectors and matrices are hisab's; sines and exponentials to 159 bits are ganita's (L17). Exact products are in no library for others to call, and are noted for ganita with the exact sums (L19).
- **Other than 1.1.0**: C1, C4, C15, C16, C18, C26, C37 to C39, C43 to C45, C49, C50 and C52. A box is asked about by the camera itself, and not only by its matrix, whose rounded elements can't tell about the very edge. A game may write a yaw or a place itself, and what is added goes on from there. A frame with a number that is none moves nothing, where 1.1.0 made the camera's place a NaN for good. A camera that is nowhere has a matrix of NaNs and hides nothing.
- **To know**: for many boxes make one `KiranFrustum` in a frame. `kiran_box_is_visible`, which is 1.1.0's call, makes a new one for each box and takes six times as long.
- **Found by the tests**: a camera whose near plane is a NaN wrote past its memory. A camera that flew beyond the last f32 was stuck there. At a limit a controller kept what was too much, up to half of what an f32 can tell.
- **Tests**: 44 suites with 2,119 checks now, with all 39 Rust tests of this phase; six more references, 90 now, among them flights with turns, and boxes a hair's breadth from an edge; 14,167 answers, none wrong. One more fuzzer, in which 128,000 boxes and 1,500 flights are held against plain f64s. 330 mistakes on purpose: 53 were left. 16 of them were gaps in the tests, now closed, and five showed lines that did nothing, which are gone. The others change nothing that can be seen.
- **Speed**, on a machine with a load of 14, against 1.1.0's last records: a camera's matrix 6.0 µs (0.1), and what 100 boxes are held against 3.8; the 100 boxes 5.2 (3.4). A step around a place takes 3.2 µs, one of flying 4.7 and one of following 2.3 (all three below 0.01). A frame with one thing in it 75 ns (19), with ten 560 (120). All but the boxes happen once in a frame, and at 60 frames a second a frame has 16,667 µs. Accepted by the maintainer (plan, §8), and on the [roadmap](roadmap.md) for after 2.0.0

### Phase 5.1, 2026-12-29

- **Input** (`input.cyr`): a window tells kiran what happens, and the game asks. An event is a value and takes no memory; only new fingers and text need some.
- **Actions** (`actions.cyr`): "jump", and the keys, buttons and sticks for it.
- **Keys have the numbers that keyboards give them**: their usages in the HID tables. bhumi and setu send these, dhancha and crab read them, and cylander makes them of Linux's keycodes, so that a game needs no table. 1.1.0 had numbers of its own, which nobody saw. The buttons of a mouse are by the same tables.
- **JSON** is the compiler's, with 1.1.0's names. The actions are a map by names that the game makes up, for which it has none; that part is put together of bayan's values. A key that there isn't is refused, with the action's name.
- **Looked for first**: muharrir lets people change the keys of menus, and saves them as JSON, too. It knows typed characters and not what is held, no mouse and no gamepad. The games each have a table of their own for a few keys. None of it fits a game engine, and nothing else is there.
- **Other than 1.1.0**: C36, C40 and C41. An event whose number is none, or whose key there isn't, is passed over, and the caller is told. Keys without a name in 1.1.0, such as those of a keypad, are counted by their numbers, but have no JSON. Text comes as text and not as single characters. Fingers are in the order in which they came (ADR 007).
- **Tests**: 39 suites with 1,920 checks now, with all 33 Rust tests of this phase; 2,002 answers about the mouse and its wheel, none wrong; one more fuzzer, in which 90,000 events are held against a plain copy of the state. 75 mistakes on purpose: ten were left, eight of them gaps in the tests, now closed, and two that only cost time.
- **Speed**, on a machine with a load of 10, against 1.1.0's last records: a key pressed and let go 91 ns (138), asked twice 22 (61), a new frame 55 (18), ten keys through two frames 0.9 µs (1.8), a button 149 ns (308). An action with three bindings takes 95 ns.

### Phase 4.3, 2026-12-29

M4 is complete: every scene of 1.1.0's tests loads, is saved and loads again as the same, in both formats, and a file that changes shows up while the program runs.

- **Saving** (`scene_save.cyr`): entities of a world as CYML or TOML. What nobody has changed since has the digits of the file, and an entity from a scene keeps its id.
- **A changed scene** (`scene_update.cyr`): entities stay who they are, by their id or their name, whatever the game has hung them on. All that can fail is done first; then nothing can fail any more but a handler, and then all else is done.
- **Turn and size** (`turn.cyr`, question 9): an axis and degrees as the nearest quaternion, and back. 90 degrees are exactly that. A turn is written with the fewest digits that give the same quaternion.
- **Files that change** (`watch.cyr`, `reload.cyr`): by their time and size, as in 1.1.0. Scenes are loaded again as a whole, and shaders are told of by an event.
- **What an entity remembers** (`origin.cyr`): its entry in the scene, for all of the above.
- **Looked for first**: hada watches files, in a way that is part of its builds, and looks at a link itself where kiran wants what it leads to. ayatsuri writes turns in this way, and kiran took it over. Sines, angles, maps, sorting and folders are ganita's and the stdlib's.
- **Other than 1.1.0**: an entity with an id is found by that, also under another name. The first scene that can't be loaded again is told to the caller, and not only to the log. A shader that couldn't be told of for lack of memory is told the next time. A sound and a body are saved from what the scene said, until 6.1 and 7.1 can say what they are by then. Who hangs on nobody comes in the order of the names in a folder, and of the files as they were added (ADR 007).
- **To know**: a scene that is loaded again puts everybody back to where the file says, as in 1.1.0. `kiran_scene_update` does so for the place, but keeps a turn and a size of the game's own as long as the file has none.
- **Found by the tests**: a turn that was saved came back one step off in 4 of 2,400, as a quaternion's length is rounded, too; there is a step for that now. A place of the game's own was written as 0.10000000149011612. No file could be added to a watcher once one had changed.
- **Tests**: 36 suites with 1,783 checks now, with all 41 Rust tests of this phase; two more references for turns, 84 now, and 12,000 turns that were saved and loaded, none wrong; one more fuzzer, in which 6,000 updated worlds are each the same as a world with only the new scene. Six suites passed on a real Windows machine as well. 117 mistakes on purpose: ten were left, one showed a step that did nothing, and nine were gaps in the tests, now closed.
- **Speed**, on a machine with a load of 7: 100 entities into a new world 56 µs, more than in 4.2, as each remembers its entry (1.1.0's last record: 64); saved 342 µs, and updated 219. 81 files are looked at in 75 µs. A turn takes 0.13 µs, and back 1.1.

### Phase 4.2, 2026-12-29

- **A scene in a world** (`spawn.cyr`, `parts.cyr`): `kiran_scene_load_file`, then `kiran_scene_spawn`. Each entity has a name and a place, and what else it or its prefab says. All of a scene is spawned or nothing, also without memory, and also when a sound or a body can't be made.
- **Sounds and bodies** are handed to a function that the libraries for them register in the world (`kiran_scene_handle`). They come with 6.1 and 7.1.
- **The mistakes in a scene** (`scene_check.cyr`): all that 1.1.0's `validate_scene` finds, and each now says which key and which value.
- **Files and paths** (`files.cyr`): ordinary files up to a size, and whether a path stays in the working directory. The system is asked where a path really leads, so links and spellings can't lead it astray.
- **Looked for first**: reading a whole file up to a size, links and folders are the stdlib's `io` and `fs`, which joined the manifest. Its own check of where a path leads is private, and for files that are written. kriya, hapi and mirshi follow links, each for its own purpose, and none asks about a folder. What is missing is L24.
- **Other than 1.1.0**: C76 and C77, both decided by the maintainer. A scene's file has to end with `.cyml` or `.toml`: in the wrong format a scene could load as an empty one. The text of an entry in CYML goes with its entity, as a `KiranNote`. Nothing makes JSON of a scene, as nothing did in 1.1.0.
- **A path to another machine** is refused on Windows without looking there. 1.1.0 looks, and Windows then connects and sends login data; a scene from somebody else could ask for that.
- **To know**: in 6.1 a body that hangs on somebody needs its place in the world, and the scene has it seen from that one. And a prefab with very many tags, used by very many entities, takes much memory, as it did in 1.1.0.
- **Found on the way**: names that are no text, put in by hand, could have written past the end of a buffer when several hang on each other. Numbers that stand alone, a light or a volume, weren't looked at in the first version. The tests showed the one, and led to the other.
- **Tests**: 31 suites with 1,550 checks now, with all 34 Rust tests of this phase; one more fuzzer, in which 40,000 random paths are judged by going there; and scenes with random damage are now also read from files and spawned. The four suites passed on a real Windows machine as well. 97 mistakes on purpose: 33 were left, of which 14 were leaks of memory that only the fuzzer sees, and it does now. Three lines did nothing and are gone, the gaps are closed, and four are left that can't be seen on Linux or need an allocation that nothing can refuse.
- **A gap in the tools**, now closed: `gates_faults.py` let several suites share a wine server that `cyrius test` ends together with the first of them. The others then died with the code 0. It looked as if wine lost their output.
- **Speed**, on a machine with a load of 7, against 1.1.0's last records: 10 entities into a new world 5.1 µs (6.4), 100 of them 41 (64), five with two children each 10.8 (9.3). Whether a path is allowed takes 9 µs.

### Phase 4.1, 2026-12-29

- **Transforms** (`transform.cyr`): a matrix is worked out in f64s, with a bound for how far off it can be. Where the bound can't tell which f32 is the nearest, it is done once more in 159 bits (`wide.cyr`). So every element is the nearest f32, at the end of any chain, for little more than f64s cost.
- **Hierarchy** (`hierarchy.cyr`): who hangs on whom. A tree is taken out without any memory, whatever its depth.
- **Looked for first**: positions, turns and matrices are hisab's `HVec3f`, `HQuatf` and `HMat4f`. Its functions don't fit: `glam_*` rounds step by step as 1.1.0 did, which is what C17 and C42 put right, and `m4_from_srt` brings each turn to length 1 first, which is another formula. soorat's `sr_compose_trs` is right for one matrix, but the core does without soorat. A search for functions had missed those that hisab declares `public fn`. The searches of the earlier phases were made again with that, and found nothing new.
- **Other than 1.1.0**: C17, C33, C42 and C52. A parent that is gone is told from one that never was (C32).
- **Found by the tests**: the first bound was right, but along a way with many turns it grew by nearly a half each time, so that from about 50 levels on everybody would have been worked out twice. There are two bounds now. And two results of `f32_from`, compared straight away, are compared by their bits: 0 and -0 differed, and simple turns took the slow way.
- **Tests**: 108 more checks with all 20 Rust tests of this phase, and one more fuzzer. 6,007 answers about transforms, none wrong, among them there and back again, quarter turns, and one where 1.2e-14 of 1 is left. 67 mistakes on purpose: five can't be seen, and all others are noticed by now.
- **Speed**: 1,000 entities in trees of three levels take 0.55 ms on a machine with a load of 7, against 1.1.0's own record of 0.17, and one matrix 0.22 µs.

### Phase 3.2, 2026-12-29

M3 is complete: what jobs work out has the same bits for 0, 2, 4, 6 and 8 threads.

- **The pool** (`jobs.cyr`): threads that wait for something to do. A scope does many jobs and returns when all are over, and the caller works on them as well; a job may have a scope of its own. What is only submitted is done some time, at the latest before the pool ends.
- **Looked for first**: threads, channels to wait on, locks and atomic counting are the stdlib's. A pool on them is nowhere: majra's workflows start a thread for each step, sandhi's workers are part of its server. How many cores there are the stdlib doesn't say (L23).
- **An error in 2.1, repaired**: a world remembers the last types that it was asked for, a name and its store in two words. Two threads that read at the same time could mix them, and one would have got another type's data. It is one word now. `tests/jobs.tcyr` failed with the old one every time.
- **Other than 1.1.0**: a job fails by a code and not by a panic, and of several the one with the smallest number is told, whoever was quicker. A job may read the world; in Rust it could not get at it. A pool can't be ended by a job of its own: that is refused.
- **What jobs may do** is at the top of `src/jobs.cyr`: read, and change values of their own. Giving and taking waits for the end of the scope, for which each job can have a `KiranCommands` of its own.
- **Tests**: 122 more checks with all 13 Rust tests, and one more fuzzer. The suite ran 150 times on x86_64 and 60 times on a single core; under the emulators; and 60 times each on a real ARM machine and on a real Windows. None failed or hung. 57 mistakes on purpose: nine were left. Three were gaps in the tests, now closed, and one showed a line that did nothing, which is gone. Five can't be seen.
- **Speed**, on a machine with a load of 10, against 1.1.0's own records: 100 jobs that only count 6.5 µs (7.1), 1,000 of them 40 to 50 (37). 400,000 numbers take one thread 0.97 ms, and four with the caller 0.30.

### Phase 3.1, 2026-12-29

- **Lists of f32s** (`floats.cyr`) for whatever is done to many numbers at once, and points with a list for each axis. **Pools** (`pool.cyr`) of objects that come back as they were given back, with what they own.
- **Looked for first**: memory for one frame is the stdlib's arena in all that 1.1.0's `FrameArena` did, so kiran has none (question 6); `tests/frame_memory.tcyr` holds it to 1.1.0's tests. The language has `f32v_add` and `f32v_mul` for whole blocks, which the lists use. Its `f32v_dot` doesn't give the same bits on every target, so sums and dot products are kiran's exact ones. Nothing in the stdlib keeps a growing list of f32s. ranga has a pool, for pixels.
- **Other than 1.1.0**: C24 and C51. A pool notices an object that isn't out, or is another pool's, and refuses it; in Rust the compiler sees to that. A list says when there is no memory.
- **To know**: a world has one resource of each type, so with several pools or arenas each lies in a type of the game's own. `tests/pool.tcyr` and `tests/frame_memory.tcyr` show how.
- **Tests**: 105 more checks with all 29 Rust tests of this phase, one more fuzzer, and one more reference, `simd.each`, 82 now: 6,006 answers about lists, none wrong. 60 mistakes on purpose: two were left, one a gap in the tests, now closed, and one that can't be seen.
- **Speed**, on a machine with a load of 5, against 1.1.0's own records: 1,000 numbers moved by one 0.29 µs (1.01), added to by a list 0.18 (0.17); 1,000 points in space moved 0.87 (0.45), each by its own way 0.53 (0.65); 100 objects taken and given back 2.5 (0.7); 100 pieces of memory for a frame 0.45 (0.68, set to 0). A sum of 1,000 numbers without any error takes 31 µs, a dot product 41; 1.1.0 kept no record of its own.

### Phase 2.4, 2026-12-29

M2 is complete: a game with a clock, systems, events, states and changes that wait goes the same way in whatever order it was put together, and gives the same bits on three targets (`tests/game_loop.tcyr`).

- **The clock** (`clock.cyr`) stands on the exact sums of 1.2. How long a game has been running and how many steps are due is right after any number of frames.
- **Looked for first**: cyrius-bb and cyrius-mine-cart pace their frames by sleeping, and impetus' emitters add up f64s of their own. None keeps the time of a game.
- **Other than 1.1.0**: C2 and C14. A step that is no length above 0 is refused with an error that names it, and the clock keeps the steps that it has; 1.1.0 logged it and took 1/60 s. The step is no longer changed by writing a field but by a call, and what no step has used yet stays; between two rates it is rounded once.
- **To know**: with a rate of 60 in 1 s, frames of `1.0 / 60.0` are a little too short, so 60 of them are 59 steps. A new clock therefore has the f64 as its step, as 1.1.0 did. The rate is for times that were measured.
- **Tests**: 169 more checks with the 7 Rust tests of this phase; two more references, for how many steps wait after times of any size, 81 now. 7,514 answers about clocks and systems, none wrong. 37 mistakes on purpose: three were left, of which two were gaps in the tests, now closed, and one can't be seen.
- **Speed**, on a machine with a load of 5, against 1.1.0's own records: a frame 175 ns (8), and with its steps 405 ns (9). That is once a frame.

### Phase 2.3, 2026-12-29

- **Systems** (`scheduler.cyr`): a function or a type of the game's own, in four stages, with rules about who waits for whom. **States** (`states.cyr`): a menu, playing, a pause. **Tables** (`archetypes.cyr`): entities with the same types stand together, on the blocks of 2.1.
- **Looked for first**: majra, dhvani, mabda, takumi, argonaut, nous and mela each sort by who waits for whom. Each is part of its library, knows only its own kind of thing, and gives up on a circle, which C34 rules out. So this is one more, and a question for the stdlib (L22). There is no state machine to take over, and nothing that keeps values in columns.
- **Other than 1.1.0**: a system and a state can fail. It is told with its name in front, and the others still run ([ADR 009](../adr/009-errors-with-their-text-inside.md)). Who has to wait runs as soon as it can, as the accepted row C34 has it, and no longer behind everybody else. A table's values lie one behind the other; in 1.1.0 only pointers to them did. An entity that is set again with the same types keeps its row. `run_parallel`, which did nothing, is left out.
- **To know**: a system or a state of the game's own type is not copied, so it has to stay where it is. Functions and names have no such rule.
- **The order is the oracle's to judge**: `world.order`, by Tarjan's circles in Python, and in C++ by trying all orders of up to six systems. 79 references now.
- **Tests**: 309 more checks with the 37 Rust tests of this phase, and two more fuzzers. 124 mistakes on purpose: the first run left 23. Fourteen were gaps in the tests, now closed, and one is for the suite of components to see. Eight change nothing that could be seen: they cost time or memory, or need an allocation that fails while a later one doesn't, which the stdlib can't be told to do.
- **Speed**, on a machine with a load of 14, against 1.1.0's own records: an empty system 15 to 18 ns (3 to 4), so 50 of them 0.8 µs in a step; 1,000 entities into a table 390 µs (540); one value 39 ns (60). Going through 1,000 rows 20 µs, where the world's own query takes 30; 1.1.0's 6 are for the list of pointers alone, without a look at what they point to.

### Phase 2.2, 2026-12-29

- **Resources** (`world.cyr`): what there is once in a world, and whether it has changed. **Events** (`events.cyr`): what was taken stays where it is until the next time, so nobody has to give it back. **Bundles and commands** (`commands.cyr`): several components at once, and changes that wait.
- **Looked for first**: majra's queues are for programs that talk to each other, and part of the network feature. Nothing in the stdlib keeps events by their type. All four stand on `store.cyr` from 2.1.
- **Other than 1.1.0**: a bundle is given whole or not at all, also without memory. A command that fails is left out as a whole, the others are done, and the first error is told. What is asked for while commands are applied is done in the same go. Events that were taken live until the next `kiran_drain` of their type.
- **`KiranChanges`, events and commands** are made in place and can each be a resource of the world, which then gives them back.
- **Tests**: 82 more checks with all 27 Rust tests of this phase, and the fuzzer of 2.1 now has commands, events and marks as well. 43 mistakes on purpose; what is left of them can't be seen.
- **Speed**, on a machine with a load of 9, against 1.1.0's own records: publishing and taking 100 events 14.9 µs (12.9), 50 each of two types 15.0 (10.0), reading a resource 25 ns (21).

### Phase 2.1, 2026-12-29

- **`world.cyr`**: entities, components by their type, queries of up to eight types. **`store.cyr`** holds the values, in blocks that never move, and **`changes.cyr`** what was marked as changed.
- **Looked for first**: impetus has a table of slots with generations, but it is part of the physics library, and the core does without physics. It also lets a generation begin again at 0, where 1.1.0 retires the slot. `vec`, `hashmap` and `freelist` are the stdlib's.
- **D11 was wrong**: the plan had a registered number for each type. See ADR 007.
- **Tests**: 121 checks with 39 of the Rust tests, and a fuzzer that holds 500 worlds against a plain copy, some of the calls without memory. 44 mistakes on purpose: three are left, which only make it slower.
- **Speed**, on a machine with a load of 13, against 1.1.0's own records: `get_component` 33 ns (35), `insert_component` 85 (74), the values of 1,000 entities one by one 31 µs (36), a new entity 34 ns (9), and one that comes and goes 105 (17).

### Phase 1.3, 2026-12-29

M1 is complete.

- **`table.cyr` and `scene.cyr`**: a scene from CYML or TOML into one record, and back as either. 1.1.0's TOML scenes load as they are. bayan parses both; kiran takes the values, checks them, and says the line of a mistake.
- **Memory**: a scene lies in one arena of the stdlib's, and goes with it.
- **Numbers**: 1,500 decimals for each of the three references of scene files, none wrong, and the same bits by both formats (C5, C25).
- **Tests**: 142 checks, among them 13 of the Rust tests; a fuzzer that breaks files at random and holds what loads against itself after it was written; every single allocation refused once.
- **Mistakes on purpose**: 65. The first run on a green suite missed 19, which showed gaps in the tests, now closed. Six are left: two are leaks, which `tests/consumer.cyr` sees and a suite can't, and four change nothing that could be seen.
- **Found by the fuzzer**: a number in the middle between two f32s was written with digits that give the other one, and a line inside of a text was taken for a header. Both are repaired.
- **JSON** is generated by the compiler. A material is the first type that has it. 1.1.0's network messages went through it with every shape that they have, and come back as they were, on three targets. Its reader is more lenient than serde and keeps its memory; [ADR 011](../adr/011-json-by-the-compiler.md) says what that means for phase 9.1.
- **Known difference**: TOML scenes go 62 levels deep and not 77 (plan §4.2).
- **Errors** name what is wrong, in the wording of katachi, hada and tawami. All gates pass.
- **A gap in the gates**, now closed: a function that stopped answering the oracle went unseen as long as another one answered. 37 planted faults, all refused.

### Phase 1.2, 2026-12-29

- **`sum.cyr`**: sums that make no error, of f32s (48 bytes), of products of two f32s (80) and of f64s, each times a count if need be (280). What is read is the nearest number. A million frames of 1/60 s are exact, and so are a million uneven ones, looked at a thousand times.
- **`wide.cyr`**: triple-doubles, about 159 bits: +, −, ×, ÷ and √ to 2^-147, and one rounding to an f64 or an f32 at the end. The steps are ganita's (L17).
- **The truth gate is open**: `tests/answers.cyr` answers the oracle. **95,046 calls, none wrong**, and in the gate the same answers on x86_64, aarch64 and Windows, to the last character.
- **References**: 78 now. Twelve are for the port's own arithmetic, with a kind of result of their own for triple-doubles.
- **Mistakes on purpose**: 48 in the new modules. The first run missed 10. Four showed gaps in the tests, now closed: subtraction had never been held against the oracle, sums below 0 with empty low words, the normal form, ties below 0. Three showed conditions that did nothing, which are gone. Three change nothing that could be seen.
- **Speed** (load of 9): a frame of an entity 0.11 µs with f32s and 0.17 with f64s, as in the probe; a wide product and sum 0.21, a quotient and its root 0.56.

### Phase 1.1, 2026-12-29

The first code of the port, 346 lines in four modules.

- **`error.cyr`**: `KiranError` with 1.1.0's seven variants and two codes of the port's own. (Its texts were 1.1.0's at first; since the maintainer's answer to question 3 they are kiran's own.) The text lies in the record ([ADR 009](../adr/009-errors-with-their-text-inside.md)).
- **`text.cyr`**: texts of a limited length that need no memory and never split a character, for errors and log lines.
- **`memory.cyr`**: `KiranBuf`, which did what the stdlib does already. Deleted the same day (question 4).
- **`log.cyr`**: events as lines with their values, on sakshi. Without `-D KIRAN_LOGGING` nothing of it is compiled.
- **The bundle** `dist/kiran.cyr` needs `freelist` and `float_text` from the stdlib. A program in a project of its own uses it on all three targets, with logging and without.
- **Tests**: 36 small mistakes were put into the modules, one at a time. The first run of the suites missed 6. Four of them got a check; the other two change nothing that could be seen.
- **The gates** check the bundle, coverage and benchmarks as well, and go into folders. 39 planted faults are all refused.
- **Wine in CI**: on Ubuntu its server lies outside of the PATH, which ayatsuri's CI ran into. The script finds it now.
- **Speed** (one core, quiet): a failure 7 ns without its text and 208 ns with it; adding a record of 64 bytes 58 ns.

### Phase 0.6, 2026-12-29

M0 is complete: every function of 1.1.0 that calculates has a source for its right values, and every gate has refused a fault planted for it.

- **The [ledger](ledger.md)**: 768 tests, 911 public items, 119 benches, 8 examples and 4 fuzz targets, each with the phase that ports it. A comment `# rust <file>: <name>` in the Cyrius source says what is ported. Once the plan ticks a phase, `scripts/ledger.py --check` refuses
  whatever is still missing from it. 16 tests are not carried: 15 only test another library's re-export (D7), one guards against a peculiarity of tokio.
- **A count put right**: 1.1.0 has 768 tests, not 766. Two only run when a feature is off, so the release run with all features did not show them.
- **The gates**: `scripts/gates.sh` runs everything in under a minute, and CI runs the same script. Two of its parts wait for something to look at: `truth` for the port's first functions (1.2) and `fuzz` for the first fuzzer (2.3). Coverage, benchmarks and the bit digest join
  with the first module.
- **Planted faults**: 30, all refused by the part that is there for them. The first round showed three gaps, now closed: a program that answers nothing passed for right, a skipped part was called ok, and a write past the last block of a fuzzer went unseen.
- **CI** failed on it at first (1d1a638): the job that plants faults also took the two that need qemu and Wine, which it does not have. Every other job passed. Repaired in 1.1.

### Phase 0.5, 2026-12-29

Physics, sound, acoustics, network, navigation, fluids, colour, personality and the sciences are held against the oracle. The [register](conflicts.md) now covers all of 1.1.0.

- **23 new rows**, C53 to C75: 6 change an answer, 15 only digits, 2 are lost to overflow.
- **C53 to C58** change an answer. The maintainer accepted all six on 2026-12-29.
- **References**: 66 now, by both methods. `cross.py` confirms 87 known conflicts. Of the values of 1.1.0 in them, all that the crate can be asked for were read off it again.
- **The libraries that the port calls**: goonj 2.4.0 is right in 4,520 calls out of 4,520 and raasta 2.1.0 in 3,004 out of 3,004. bhava 3.2.0 keeps a mood in f32, which drifts (L15).
- **A mistake of the oracle's own**, found by the sweep: a frame that is white to 80 % counted as overexposed. Both methods had it, because both were written from the same wrong reading. The frame is among the edges now.
- **Released since**: majra 2.13.2 and dhvani 2.12.5. With their small bundles `audio` and `multiplayer` compile on all three targets, and nothing is missing from them (L7, L11). New on the list: sound files on Windows, in shravan (L16).

### Phase 0.4, 2026-12-29

The core of 1.1.0, `world` to `profiler`, is held against the oracle. Every conflict is in the [register](conflicts.md), which has taken over the plan's table.

- **21 new rows**, C32 to C52: 5 change an answer, 12 only digits, 4 are lost to overflow or underflow. 46,000 calls were made for them, with inputs as games have them, on edges, and with f32s of any size.
- **C32 to C36** change an answer: the documentation says one thing and the code does another. The maintainer accepted all five on 2026-12-29.
- **References**: 57 now, 6 more than in 0.3, by both methods. `cross.py` confirms 66 known conflicts.
- **The tool**: `scripts/oracle/sweep.py` takes any program that answers calls. A program that answers exactly passed all of 1,782 calls, and one that is a step off was caught in all of them. From M1 on it judges the port.
- **1.1.0's side** was read off the crate, built outside `rust-old/`. Its 42 values in the core were run a second time and are as printed.

### Phase 0.3, 2026-12-29

The [oracle](../guides/oracle.md) is in `scripts/oracle/`: 51 references, each worked out in exact fractions in Python and once more with GMP and MPFR in C++.

- **Agreement**: with 120 random inputs for each function, the edges and the rows of the plan, 20,631 numbers and 2,002 decisions agree, and none differs. CI runs 30 for each, which takes 13 s on an idle machine.
- **The plan's conflicts**: all rows that the plan had come out as printed there: 45 results by both methods, and C13 after 4 h by the formula alone, as 864,000 ticks take too long one by one. C12 is a citation, so there is nothing to work out. The plan now gives the inputs of C15, C17, C19 and C22, which it had left out.
- **Within the limit after all**: 1.1.0's values for C21 and C25 are neighbours of the exact ones, so the limit alone would let them pass. They stay in the table: a port that rounds once gives the nearest value.
- **Planted faults**: 12, all caught. The first round missed one, a point exactly on an edge, because no input lay there. There are now 69 inputs on edges.

### Phase 0.2, 2026-12-29

All seven probes are answered, in [`probes.md`](probes.md), and none changes a decision. `scripts/probes/run.py` runs a probe on three targets and compares; `scripts/port-fit.py` got `--sizes`, `--pairs` and `--missing`. P3 stays as a suite.

- **Found missing**: abaco, sankoch and vani for `audio`, avatara for `world`.
- **Gaps in parity that lie elsewhere**: two pairs of features and the largest game don't compile (plan §2.2). The repairs that this needs in other projects are in the plan's §9 (L5, L7, L9 and L11). All but L9 are released.
- **For the maintainer**: what concerns the language and its tools (L4) is collected, and not filed.

### Phase 0.1, 2026-12-29

- **The start gate**: raasta's bridges are out (2.1.0, tagged). tarang isn't ported, and nothing in 1.1.0 calls it. The maintainer said on 2026-12-28 to begin after tawami's 0.1.0.
- **The freeze**: `cyrius port .` moved the crate to `rust-old/`. Its scripts, guides, README, contributing guide, overview and list of dependencies were put there by hand. All 89 files of the tag `1.1.0` are present, and 85 are
  byte for byte the tag's. The other four live on at the top: `.gitignore`, `CHANGELOG.md`, `LICENSE` (its notice was corrected after the tag) and the roadmap.
- **The scaffold**: `cyrius.cyml` on 6.7.24 with hisab 3.6.0, locked; a program that says where the port stands; one suite that holds hisab and ganita to values worked out apart from them.
- **The documents**: ADRs 005 to 008, `CLAUDE.md` and `CONTRIBUTING.md` for Cyrius, this file.
- **CI**: the suite on x86_64, with checked bounds, on aarch64 and on Windows; build, format, line length and comments.
- **Checks**: the suite passes on all four, without a warning. Three planted faults were caught: a wrong sign, an edited file in `lib/`, and an f64 compared with a whole number.

## Toolchain

- **Cyrius pin**: `6.7.24` (in `cyrius.cyml [package].cyrius`)

## Source

- **Rust 1.1.0**: 23,994 lines at `rust-old/`, 8,550 of them library code without tests, comments and blanks. Frozen.
- **Cyrius**: the modules are in [the overview](../architecture/overview.md). `VERSION` says 1.1.0 until the release (M11), and so does the head of `dist/kiran.cyr`.

## Tests

177 suites with 8,308 checks, the answers to the oracle, 44 fuzzers, programs that draw on a graphics card, and benchmarks for all that has some in 1.1.0. What is ported of the 768 Rust tests, and what is not carried and why, is in the [ledger](ledger.md).

## Dependencies

- **hisab** 3.7.2, the whole bundle
- **impetus** 2.1.2 for physics, one of its two bundles
- **pravash** 2.2.0 for fluids
- **raasta** 2.1.1 for navigation
- **dhvani** 2.12.11 (its small bundle) and **abaco** 2.11.0 for sound; **shravan** 2.12.11 and **sankoch** 2.10.2 (its bundle for zlib) for sound files; **goonj** 2.4.1, **naad** 2.3.9, **garjan** 2.9.3 and **ghurni** 2.8.2 for weather, machines and rooms; **svara** 3.15.2, **varna** 2.7.0, **shabda** 3.6.1, **shabdakosh** 3.5.0 and **prani** 2.4.2 for voices
- **soorat** 2.6.0 (its bundles with glTF, one with the part for graphics cards and one without), **mabda** 4.5.4 and **chitra** 1.6.0 for what is seen, and **ranga** 2.5.3 for filters
- **dhancha** 0.17.2, **rekha** 1.3.1, **sadish** 0.12.5, **rupa** 0.2.3 and **kashi** 1.5.0 for menus and letters
- **majra** 2.13.5 (its bundle with the relay) for several machines
- **kavach** 3.14.11 (its bundle for modules) for scripts, with the program `wasmtime`
- **hoosh** 3.0.7 (its client) for language models
- **ushma** 2.1.1, **dravya** 2.2.1 and **pavan** 2.1.1 for heat, blows and wings
- **vanaspati** 2.2.1 for plants, and **tanmatra** 2.2.0 for stones that decay
- **falak** 2.1.1 for orbits, **badal** 2.3.0 for the sun and the weather, and **pramana** 2.0.3 for chance
- **bhava** 3.2.3 (its bundle in f64), **jantu** 2.2.0 and **mastishk** 2.1.0 for feelings, drives and brains
- stdlib: see `cyrius.cyml`; for tests, assert and bench, and sakshi for those with logging

The others join in the phase that first needs them. Their versions on 2026-12-28 are in the plan's §1.3.

## Consumers

salai (Rust, uses the core: `scene`, `world`, `render`) and joshua, both on crates.io's 1.x. Nobody uses the Cyrius port yet.
