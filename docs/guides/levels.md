# How to write a level

A level is a text file that says who is there from the beginning, where, and what they have. kiran reads and saves it in two forms that hold the same: CYML and TOML ([ADR 010](../adr/010-scenes-in-cyml-and-toml.md)). In code and in other documents it is called a scene.

```sh
build/kiran check levels/yard.toml                         # finds mistakes: what is misspelled, missing, or can't be
build/kiran run levels/yard.toml                           # puts it into a world, and says what is there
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
- **A file has 10 MB at most**, and in TOML entities can hang on each other 62 levels deep. In CYML there is no such limit.

## From code

```cyrius
var level = kiran_scene_load_file("levels/yard.toml", &err)?;
var roots = kiran_scene_spawn(world, level, KIRAN_ENTITY_NONE, a, &err)?;     # who hangs on nobody
kiran_scene_free(level);
...
kiran_scene_save(world, roots, str_from("Yard"), KIRAN_SCENE_TOML, a, &err)?;  # as a text, with all that has changed
```

`kiran_scene_update` brings a file that has changed into a world that has the older one: who is still in it stays who they are. `KiranSceneReloader` does that whenever the file changes, while the game runs.
