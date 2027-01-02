# How to write a level

A level is a text file that says who is there from the beginning, where, and what they have. kiran reads and saves it in two forms that hold the same: CYML and TOML ([ADR 010](../adr/010-scenes-in-cyml-and-toml.md)). In code and in other documents it is called a scene.

```sh
build/kiran check levels/yard.toml                         # finds mistakes: what is misspelled, missing, or can't be
build/kiran show levels/yard.toml                          # says who is in it, and where
build/kiran run levels/yard.toml --seconds 5               # plays it without a window, and says what came of it
build/kiran-play levels/yard.toml                          # plays it in one: see the guide on graphics
```

## The two forms

**TOML** nests: whoever hangs on somebody stands inside of them. It is the form of 1.1.0.

```toml
name = "Yard"
description = "Behind the mill"

[[prefabs]]
name = "crate"
tags = ["wood"]
material = { color = [0.6, 0.4, 0.2, 1] }
model = { shape = "box" }

[[entities]]
name = "Table"
position = [5, 0, 0]

[[entities.children]]
name = "Lamp"
position = [0, 1, 0]
light = { of = "lamp", intensity = 1.5 }

[[entities]]
name = "Crate"
prefab = "crate"
position = [1, 0.5, 2]
turn = [0, 1, 0, 30]
```

**CYML** is a list. Each entry has a `kind` and an `id`, a child names its `parent`, and the text below `---` belongs to its entry, for notes or for what somebody says.

```toml
name = "Yard"
description = "Behind the mill"

[[entries]]
kind = "prefab"
id = "crate"
tags = ["wood"]
material = { color = [0.6, 0.4, 0.2, 1] }
model = { shape = "box" }

---
[[entries]]
kind = "entity"
id = "table"
position = [5, 0, 0]
---
Three legs are old, one is new.

---
[[entries]]
kind = "entity"
id = "lamp"
parent = "table"
position = [0, 1, 0]
light = { of = "lamp", intensity = 1.5 }
```

A game gets the text as a `KiranNote`. Without a `name`, an entity is called by its `id`. Comments behind `#` are read over, and are gone when kiran saves the file.

## What every entity can say

| Key | What it is | When nothing is said |
|---|---|---|
| `name` | what it is called | nothing in TOML, the `id` in CYML |
| `prefab` | the name of a prefab, which says what this one doesn't | none |
| `position` | where it is, in metres along x, y (up) and z, seen from whoever it hangs on | 0, 0, 0 |
| `turn` | an axis and degrees: `[0, 1, 0, 90]` | not turned |
| `size` | how large along each axis; what hangs on it grows along | 1, 1, 1 |
| `tags` | names for the game to go by: `["enemy", "wood"]` | none |
| `material` | how its surface looks: `color` (red, green, blue, opaque, from 0 to 1), `texture`, `metallic`, `roughness` | white, 0, 0.5 |
| `light_intensity` | a white lamp of this strength, as in 1.1.0; `light` says more | no light |

A prefab can say `tags`, `material`, `light_intensity`, and the words from `model` on in the tables below, but not where somebody is, `sound`, `physics`, or what a room is.

## The words

Each belongs to a bundle, and does something in a game that has started it ([making a game](making-a-game.md)). A game without that bundle reads over the word, and it is still there when the level is saved. What has to be said is **bold**; behind the others is what is taken when nothing is said.

### Bodies: `kiran-physics` or `kiran-physics-3d`

| Word | Keys |
|---|---|
| `physics` | **`body_type`**: `"static"`, `"dynamic"` or `"kinematic"`. **`collider`**, a table with **`shape`**: `"ball"` with `radius` (0.5), `"box"` with `half_extents` ([0.5, 0.5, 0.5]), `"capsule"` with `half_height` (0.5) and `radius` (0.25), or `"segment"` from `point_a` to `point_b`. `mass` in kg (1 kg for each m³, or for each m² in 2D) |

A body stands where its entity does, and is as large ([ADR 013](../adr/013-bodies-from-a-scene.md)).

### Sound: `kiran-audio` and those behind it

| Word | Bundle | Keys |
|---|---|---|
| `sound` | `kiran-audio`, and `-files` for files | **`source`**, a file. `volume` (1), `spatial` (true): whether it is heard from where the entity is, `looping` (false). One that loops begins with the level |
| `weather` | `kiran-audio-made` | **`kind`**: `rain`, `wind`, `thunder`, `fire`, `water`, `ambient`, `footstep` or `impact`. `of`: water can be a `stream`, `drip`, `splash` or `waves`, what is ambient `forest`, `city`, `ocean`, `cave`, `desert` or `night`, a footstep and a blow what they fall on. `intensity` from 0 to 1 (1), `variation` (0), `volume` (1), `max_distance` in m (50), `spatial`. What is no single place, such as rain, is everywhere without a `position` |
| `machine` | `kiran-audio-made` | **`kind`**: `engine`, `motor`, `gear`, `turbine`, `chain` or `belt`, and **`rpm`**. `of`: an engine is `gasoline`, `diesel`, `twostroke` or `hybrid`, a motor `dcbrushed`, `acinduction`, `brushless` or `servo`, a gear `steel`, `castiron`, `brass` or `nylon`. `load` (0), `volume` (1), `max_distance` (50) |
| `voice` | `kiran-voice` | For somebody who speaks `profile`, a name that varies the voice a little, and `of`: `male`, `female` or `child`; `rate` (1) and `pitch` in half tones (0). For an animal `species`, such as `"wolf"`, with `arousal` (0) and `fatigue` (0). For both `volume` (1), `max_distance` (50) and `spatial`; whoever has no `position` is heard everywhere |
| `film` | `kiran-media` | **`source`**. `looping` (false), `volume` (1), `max_distance` (50), `spatial`. Its sound is heard; its pictures come later |
| `room` | `kiran-acoustics` | **`size`** along x, y and z. **`of`**: `concrete`, `carpet`, `glass`, `wood`, `curtain`, `drywall` or `tile`, and `floor` and `ceiling` of something else. `temperature` in °C (20), `humidity` in percent (50) |
| `wall` | `kiran-acoustics` | **`size`** along x, y and z. **`of`**: `concrete`, `glass`, `drywall` or `double drywall` |
| `door` | `kiran-acoustics` | **`size`** across and up. `open` from 0 to 1 (1) |

The place of a room, a wall or a door is its middle ([ADR 017](../adr/017-rooms-that-are-heard.md)). `weather` is a sound at a place; for a sky with rain see `climate`.

### What is seen: `kiran-models`, `kiran-images`, `kiran-rendering`

| Word | Keys |
|---|---|
| `model` | `source`, a `.glb` or `.gltf` file, or `shape`: `box`, `ball`, `cylinder` or `plane`, each 1 m large. `visible` (true), `shadow` (true): whether it throws one |
| `picture` | **`source`**, a PNG or JPEG for the screen, with its `position` in pixels from the upper left corner. `size` (as large as it is), `visible` (true) |
| `light` | `of`: `lamp`, `sun` or `spot`. `intensity` (1), `color` (white), `max_distance` in m (without an end), `angle` of a spotlight in degrees (45), `shadow` (false; a sun always throws them) |
| `camera` | `fov` in degrees (60), `near` (0.1), `far` (1000) |
| `grading` | for a camera, all 0 but where it says 1: `exposure` in stops, `hue_shift` in degrees, `saturation` (1), `vibrance`, `brightness`, `contrast` (1), `vignette` |
| `filters` | a list for the picture of an entity, in this order: `["grayscale", { blur = 2 }]`. There are `brightness`, `contrast`, `saturation`, `hue_shift`, `grayscale`, `invert`, `blur`, `sharpen`, `vignette` and `vibrance` |

More of it is in [graphics](graphics.md).

### Whom a camera goes along with: the core, in kiran's loop

| Word | Keys |
|---|---|
| `follow` | **`of`**: whom, by their id or name. `distance` behind them (6) and `height` above them (2.5), in metres, or an `offset` in place of both, such as `[0, 12, 4]`, along the axes of the world, which stays on its side however they turn. In seconds, until half of the way is made up: `lag` (0), `height_lag` for up and down (that of `lag`), `turn_lag` (0). `farthest`, how far away it is at the most (without a limit). `walls` (true): whether it comes closer before a wall |

```toml
[[entities]]
name = "Eye"
camera = {}
follow = { of = "Player", distance = 6, height = 2.5, lag = 0.15, height_lag = 0.5, turn_lag = 0.3, farthest = 10 }
```

Behind somebody is where their z points: a figure's front is where its -z does. Walls are bodies that stand fixed, in three dimensions ([ADR 033](../adr/033-a-camera-that-goes-along.md)).

### Who is played: the core, in kiran's loop

| Word | Keys |
|---|---|
| `player` | `speed` (4) and `run` (7) in metres a second, `jump` in metres (1.2), `turn` in degrees for each pixel of the mouse (0.1). W, A, S, D or the arrows walk, shift runs, space jumps, and the mouse turns while the window holds it |

```toml
[[entities]]
name = "Hero"
position = [0, 1, 0]
physics = { body_type = "dynamic", collider = { shape = "capsule" } }
player = { speed = 4, run = 7, jump = 1.2 }
```

With physics walls stop it, and it jumps from whatever it stands on. Without it goes over flat ground, and through walls. With a camera that follows by an `offset`, the figure turns to where it walks, and the mouse turns nobody ([ADR 037](../adr/037-whom-keys-and-mouse-move.md)).

### Texts and menus: `kiran-menus`

```toml
[[entities]]
name = "Letters left"
text = { says = "{letters} letters left", at = "top left", size = 30 }

[[entities]]
name = "Pause"
menu = { title = "The tide waits", width = 460, opens = "escape" }

[[entities.children]]
name = "Go on"
button = { says = "Go on", does = "go on" }

[[entities.children]]
name = "Sound"
slider = { says = "Sound: {volume} %", sets = "volume" }
```

| Word | What it says |
|---|---|
| `text` | A text over the picture. `says`; `at`, one of `top left`, `top`, `top right`, `left`, `middle`, `right`, `bottom left`, `bottom`, `bottom right` (`top left`); `size` of its letters (24); `color`, red, green and blue (white); `offset`, how far from there to the right and down. As a child of a menu it is a line on it, and only `says` counts |
| `menu` | A menu, with its children on it in their order. `title`; `at` (`middle`); `width` (420); `opens`, the key that opens it, `escape` or `tab`; `open`, `true` for one that is open when the level begins |
| `button` | `says`, and what it `does`: `go on`, `again`, `quit`, `menu` and the name of another one, `level` and its file. Without a `does` it is only told (`KiranPressed`) |
| `slider` | `says`, the value that it `sets`, `from` (0) and `to` (100). `volume` is how loud everything is, in percent |
| `tick` | `says`, and the value that it `sets` to 1 or 0 |

`{name}` in a text is a value of that name: what a slider or a tick sets, or the game by `kiran_value_set` and `kiran_value_say`. One that there isn't stays as it is. Sizes are for a picture 720 lines high and grow with it.

The game waits while a menu is open. Mouse, arrows, tab, Enter and space work it; Escape goes back to the menu behind it, and closes the one that it has opened.

In TOML `text = "..."` in quotes is the entity's note, as before. Beside a text over the picture the note is called `note`.

### Who somebody is and what they do

| Word | Bundle | Keys | Guide |
|---|---|---|---|
| `personality` | `kiran-behavior` | 15 traits, each `lowest`, `low`, `balanced`, `high` or `highest`: `formality`, `humor`, `verbosity`, `directness`, `warmth`, `empathy`, `patience`, `confidence`, `creativity`, `risk_tolerance`, `curiosity`, `skepticism`, `autonomy`, `pedagogy`, `precision`. Six feelings from -1 to 1: `joy`, `arousal`, `dominance`, `trust`, `interest`, `frustration`. `half_life` in seconds (300) | [behavior](behavior.md) |
| `creature` | `kiran-creatures` | Nine drives from 0 to 1: `hunger`, `thirst`, `fear`, `aggression`, `reproduction`, `nurturing`, `curiosity`, `social`, `tiredness`. `hungry_after` (8), `thirsty_after` (6) and `tired_after` (16) in hours. `afraid_of`, a tag, `notices` in m (20), `rank` (0.5), `asleep` (false) | [behavior](behavior.md) |
| `character` | `kiran-ai` | **`about`**: who the figure is that a language model speaks for. `model`, `most` tokens, `aloud` (true) | [language models](language-models.md) |
| `script` | `kiran-script` | **`source`**, a WebAssembly module. `state`, `enabled` (true) | [scripts](scripts.md) |
| `shared` | `kiran-net` | `shared = true`: every machine of the game has it | [multiplayer](multiplayer.md) |

### What things are and what becomes of them

| Word | Bundle | Keys | Guide |
|---|---|---|---|
| `heat` | `kiran-heat` | **`of`**: `copper`, `aluminum`, `iron`, `steel`, `glass`, `water`, `air`, `wood`, `concrete` or `diamond`. **`mass`** in kg. `temperature` in °C (20), `area` in m² (that of a cube), `exchange` in W/(m²·K) (10), `emissivity` (0.9), `share` | [dynamics](dynamics.md) |
| `breaks` | `kiran-wear` | **`of`**: a metal, `glass`, `rubber`, `concrete`, `wood`, `carbon fiber` or `plastic`. `strength` in MPa (the material's), `damage` (0) | [dynamics](dynamics.md) |
| `wing` | `kiran-wings` | **`area`** in m². `angle` in degrees (0), `ratio` (6), `drag` (0.02), `stall` in degrees (15) | [dynamics](dynamics.md) |
| `plant` | `kiran-plants` | **`species`**. `height` in m (a seed), `grows_to` in m and `grown_after` in years (known for `oak`, `bamboo` and `grass`), `water` (0.5) | [living things](living-things.md) |
| `germs` | `kiran-biology` | **`species`**, **`count`**, **`most`**. `doubles_after` in hours (1.4) | [living things](living-things.md) |
| `runner` | `kiran-biology` | **`mass`** in kg. `fatigue` (0), `drained` (0) | [living things](living-things.md) |
| `decays` | `kiran-decays` | **`isotope`**, such as `"Co-60"`, and **`activity`** in decays a second. `half_life` in hours (known for 114) | [living things](living-things.md) |
| `orbit` | `kiran-orbits` | **`radius`** in m, **`period`** in days, round whatever it hangs on. `eccentricity` (0), `inclination` in degrees (0), `at` in degrees (0) | [sky and weather](sky-and-weather.md) |
| `climate` | `kiran-weather` | `condition`: `clear`, `partly cloudy`, `overcast`, `rain`, `snow`, `thunderstorm` or `fog`. `temperature` in °C (15), `wind` in m/s along x, y and z, `clouds`, `humidity` (0.5), `pressure` in hPa (1013.25), `falls` in mm an hour, `reach` in m (the whole world) | [sky and weather](sky-and-weather.md) |

## When something is wrong

- **A file that can't be read** is refused with its line: `line 5: turn has to be a list of 4 numbers`.
- **A mistake in what it says** stops nobody: a prefab that there isn't, or an unknown material, is told in the log, and by `kiran check`, with the way to the entity: `entity 'table/lamp': there is no such prefab: lmap`.
- **A word that kiran doesn't know** is passed over, and told in the same way, with the nearest one that there is: `entity 'lamp': there is no such word: positoin (position?)`.
- **The files that a level names** only `kiran check` looks for: models, pictures, sounds, films and scripts, seen from the folder that it is called in. It says when one isn't there, and by its first bytes when it is something else: `entity 'guard': this is no model: notes.glb`. Whether the rest of a file is right shows when a game loads it.
- **A file has 10 MB at most**, and in TOML entities can hang on each other 62 levels deep. In CYML there is no such limit.

## Words of your own

A word that begins with an underscore belongs to a game or an editor, and can have any value: `_score = 5`, `_editor = { color = "red", open = true }`. An entity, a prefab and the level itself can have some, in front of their tables. kiran doesn't look at them, and writes them again when it saves the level. `kiran_scene_own(world, entity)` has those of an entity, as lines of TOML.

## From code

```cyrius
var level = kiran_scene_load_file("levels/yard.toml", &err)?;
var roots = kiran_scene_spawn(world, level, KIRAN_ENTITY_NONE, a, &err)?;     # who hangs on nobody
...
var text = kiran_scene_save_from(world, level, roots, KIRAN_SCENE_TOML, a, &err)?;   # with all that has changed
kiran_scene_free(level);
```

`kiran_scene_save_from` writes a text with the description and the prefabs of `level`. Whoever is made of a prefab says only what is different from it, so a level that nobody has touched comes back in its own words ([ADR 032](../adr/032-a-level-that-is-saved-keeps-its-prefabs.md)). Somebody who has lost something that their prefab has, such as a light, is written in full and without it: a level has no words for that.

Who has no `level` any more, as it was freed after spawning, uses `kiran_scene_save(world, roots, str_from("Yard"), KIRAN_SCENE_TOML, a, &err)`. Then everybody is written in full, and there are no prefabs. An editor that wants to change the description or a prefab gets the scene before it is a text, by `kiran_scene_describe`, and writes it by `kiran_scene_write`.

### A level that a program puts together

Instead of loading a file a program can say what is in it:

```cyrius
var s = kiran_scene_new(str_from("Yard"), 0, &err)?;
var table = kiran_scene_add(s, str_from("table"), str_from("Table"), 0, &err)?;
kiran_scene_place(table, 0.0, 1.0, 0.0);
kiran_scene_tag(table, str_from("wood"), &err)?;
kiran_scene_say(table, str_from("model = { shape = \"box\" }\nlight_intensity = 2"), &err)?;
var cup = kiran_scene_add(s, 0, str_from("Cup"), table, &err)?;            # below the table
```

What comes of it is the same as if a file had said it: it is checked, spawned, written and freed like one that was loaded, and one that was loaded can be added to. `kiran_scene_add` takes an id, or 0 for none, a name, and whom the entity hangs on. `kiran_scene_add_prefab` makes a prefab, and `kiran_scene_use` lets an entity be made of one. `kiran_scene_turn`, `kiran_scene_size` and `kiran_scene_note` say what their words in a file do, and `kiran_scene_say` takes all others as a TOML file has them. Whatever goes wrong, such as an id that is there twice or a word that kiran doesn't know, is an error and changes nothing.

## While the game runs

```cyrius
var levels: KiranSceneReloader;
if (kiran_scene_reloader_init(&levels) == 0) { return 1; }
var roots = kiran_scene_reloader_load(&levels, world, "levels/yard.toml", a, &err)?;
...
var t, many = kiran_scene_reloader_poll(&levels, world, &err);                  # now and then: has a file changed?
if (t == Err) { println(kiran_error_text(&err)); }                              # levels/yard.toml: line 3: ...
```

Save the file, and **what it says differently than before changes in the world, and nothing else** ([ADR 029](../adr/029-a-level-that-changes-while-it-runs.md)): the lamp gets its new colour, and the guard stays at the door that he has gone to. Who is new in it comes. Who isn't in it any more goes, with all that hangs on them, also what the game has hung there. Who was taken out of the world by the game, like a coin that somebody has found, stays out of it until their own entry changes.

A level begins anew with another `kiran_scene_reloader_load`. A game that has two versions of a level itself brings one into the place of the other with `kiran_scene_update`: everybody stays who they are, and is where the new one says.
