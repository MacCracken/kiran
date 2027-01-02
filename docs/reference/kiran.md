# kiran.cyr

dist/kiran.cyr, the core : its modules in dependency order, and no src/ file includes another. `cyrius distlib --all` writes it and the others. The other bundles follow as [lib.<name>] with their milestones.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## text

Text of a limited length, written into bytes that somebody else owns: an error's, or a log line's on the
stack. It allocates nothing, so it works when there is no memory left. What does not fit is cut at the end of a
character and marked with `…`.

```cyrius
# `at` is where the bytes go, `len` how long the text is, and `room` how many bytes there are, with the NUL that
# always ends it. `cut` is 1 once something did not fit: nothing is added after that. The first two are those of a
# Str.
struct KiranText { at; len; room; cut; }
```

## error

What can go wrong in kiran: a code for the program, and a text for whoever reads it, which names what is
wrong: the entity, the file, the key.

A function that can fail returns `Ok(value)` or `Err(code)`, so `?` passes a failure on. It takes an `err:
*KiranError` last, or 0 from whoever does not care, and writes to it only when it fails:

```cyrius
var err: KiranError;
var t, scene = kiran_scene_load(text, len, &err);
if (t == Err) { println(kiran_error_text(&err)); }
```

The record needs no beginning and no end: its text lies in it and takes no memory of its own (ADR 009).

```cyrius
# Codes 1 to 7 are 1.1.0's variants in their order, the others the port's own. They are never renumbered.
enum KiranErrorCode {
    KIRAN_ERR_NONE = 0;
    # There never was such an entity.
    KIRAN_ERR_ENTITY_NOT_FOUND = 1;
    # The entity has no component of this type.
    KIRAN_ERR_COMPONENT_NOT_FOUND = 2;
    # The world has no resource of this type.
    KIRAN_ERR_RESOURCE_NOT_FOUND = 3;
    # The entity is despawned already: its handle is stale.
    KIRAN_ERR_ENTITY_DESPAWNED = 4;
    # A scene, or a file of one.
    KIRAN_ERR_SCENE = 5;
    # The renderer.
    KIRAN_ERR_RENDER = 6;
    # Something in another library.
    KIRAN_ERR_OTHER = 7;
    # An allocation was refused. Rust ends the process there.
    KIRAN_ERR_OUT_OF_MEMORY = 8;
    # An argument that Rust's types rule out: the id of no component, a count below 0.
    KIRAN_ERR_INVALID_ARGUMENT = 9;
    # A file that can't be read, or a path that may not be used. A scene's file is KIRAN_ERR_SCENE, as in 1.1.0.
    KIRAN_ERR_FILE = 10;
}

# What `entity` is in an error that is not about one. No entity has this id.
const KIRAN_ENTITY_NONE = -1;

# An error: its code, the id of the entity it is about, and its whole text.
struct KiranError { code; entity; text: u8[_KIRAN_ERROR_TEXT]; }

# The text of an error: `there is no such entity: 3v1`. It lies in `err`, and only a failure puts one there.
fn kiran_error_text(err: *KiranError): cstring

# The name of a code: 1.1.0's for 1 to 7.
fn kiran_error_name(code): cstring
```

## sum

Sums that make no error (ADR 008): what a clock, a blend or a fade adds up from frame to frame. A sum is a
whole number in units of the smallest bit that any input can have, wide enough for all of them. Adding, taking away
and comparing are exact; it is rounded once, to the nearest number, where it is read.

UPSTREAM(L19) — this belongs into ganita, and goes from here once it is there.

There are three, by what goes in:

```cyrius
KiranSum32          f32s                      6 words, units of 2^-149
KiranSumProducts    products of two f32s     10 words, units of 2^-298
KiranSum64          f64s, times a count      35 words, units of 2^-1074
```

Each has room for more numbers than a game can add, 2^100 of the largest. All bits 0 is the sum 0, so memory that is
set to 0 holds sums that are ready.

```cyrius
struct KiranSum32 { w: i64[6]; }

struct KiranSumProducts { w: i64[10]; }

struct KiranSum64 { w: i64[35]; }
```

## wide

Triple-double arithmetic: what a formula is worked out in before it is rounded, once, to an f64 or an f32
(ADR 006). A KiranWide is the exact sum of three f64s, h + m + l, about 159 bits: |m| is at most half an ulp of h, and
|l| of m.

A sum is good to 2^-147 of its larger operand, a product, a quotient and a root to 2^-147 of themselves, as long as
numbers and products stay between 1e-270 and 1e270, or are 0. Outside of that a result is IEEE's for the leading
parts. Only +, -, *, / and the square root of f64s are used, so every target has the same bits.

The steps are ganita's, the ones below its correctly rounded functions (lib/ganita.cyr, `_gcr_`), as badal has them.

```cyrius
struct KiranWide { h: f64; m: f64; l: f64; }

# A number of a component that kiran changes in every step, and the game may write: the component has the f64 nearest
# to it, `level` the number itself, and `seen` what it was rounded to last. So a million steps have no more error than
# one.
struct KiranKept { level: KiranWide; seen: f64; }
```

## exact

Products and sums of f32s that make no error, whatever cancels out. A direction, a distance and the side
of a plane that a corner lies on are sums of products, divided by a root. What is above the line is worked out
exactly, so that a result that is nearly 0 has all of its digits, and one that is 0 is 0.

UPSTREAM(L19) — like src/sum.cyr this is mathematics that belongs into ganita, and goes from here once it is there.

A KiranExact is a whole number times a power of 2: its words up to below `to`, the lowest first, times 2^unit, and
with `minus` its opposite. Those below `from` are 0, and what is in the words from `to` on says nothing. Both are 0
for 0. An f32 has the unit 2^-149, and a product the
product of both, so all that is added has as many f32s in each of its products: areas to areas. There is room for
products of 6 f32s, and for the sums and differences of a few such products.

```cyrius
struct KiranExact { minus; from; to; unit; w: i64[_KIRAN_EXACT_WORDS]; }

# A place or a direction.
struct KiranExactPoint { x: KiranExact; y: KiranExact; z: KiranExact; }
```

## files

A whole file, up to a size that is allowed, and whether a path stays inside of the working directory:
the folder that the program runs in. Reading, links and folders are the stdlib's (io, fs).

```cyrius
# Whether a path stays inside of the working directory, as a path from a scene or from another program has to:
# `Ok(1)`, or `Err` with KIRAN_ERR_FILE and why not. It may have no `..` in it, and once all links are followed it has
# to lie in there. A file that isn't there yet is judged by the folder above it. Where that can't be told, the answer
# is no.
#
# On Windows a path that begins with two slashes, or with `\??\`, and so may name another machine, is refused without
# asking that one anything, even when the working directory lies there. On AGNOS a path has to begin in the working
# directory and may have no link on it at all, as there is no asking where that leads.
#
# This is so at the moment of the call: ask again before reading.
fn kiran_asset_path_check(path: Str, err: *KiranError): Result
```

## table

One table of a CYML or a TOML file on its way into kiran's records, and back. bayan does the reading:
it splits a CYML file into its entries, and refuses what is wrong in a header or in a TOML file. Here a value is
taken by its key and checked for its type, and a mistake is told with its line.

What is asked for a value answers 1 when it is there, 0 when it is not, and -1 when it is there and wrong. After a
-1 the error is written, and `code` holds it.

```cyrius
# `text` is the whole file, `len` bytes of it, and `head` with `head_len` the part that is TOML: a header of a CYML
# file, or all of a TOML file. `table` is bayan's tree of the table that is being read, and `section` its name
# inside of the thing it belongs to: "physics.collider", or "" for the thing itself.
#
# In a TOML file the things lie in lists, `[[entities]]` with `[[entities.children]]` in them. `list` is then the
# name of the outer list and `trail` a vec with the place in each list down to the thing that is read. For CYML
# `list` is "" and the trail empty. They only serve to find a line. All memory comes from `al`.
#
# What was found is kept, or a file with many things would be gone through from its beginning for each of them. `seen`
# is a vec with two words for each list of the trail: which thing of it was looked for last, or -1, and the line behind
# its `[[..]]`, or 0 when there is none. `parts` has two for each table of the thing that is read with a line of its
# own, `[entities.physics]`: where its name begins, and the line behind it. They are looked for once somebody asks, and
# `parted` is 1 then: it is 0 again for the next thing. `unknown` counts the words that nobody knows (keys.cyr).
struct KiranTable {
    al; text; len; head; head_len; table; section: cstring; list: cstring; trail; seen; parts; parted; code;
    err: *KiranError; unknown;
}

# A text that is being put together in the str_builder `sb`, through the Allocator `a`. `bad` is 1 once an
# allocation was refused; then nothing is added any more.
struct KiranWriter { a; sb; bad; }
```

## words

What a scene can say of an entity for bundles that a game may not have: a room, a wall, a door, weather,
machines, voices, films, what is seen: a model, a picture, a light, a camera, how its picture looks, and filters;
whether other machines see it; its script; how hot it is, whether it can break, and its wing; how somebody is and
feels, what an animal needs, and who a figure is that a language model speaks for; plants, germs, what is
radioactive, and who gets tired by running; what it goes round, and its climate. Each is a table with a few texts and
numbers, but for the filters, which are a list, and `shared`, which is true or false.

```cyrius
room = { size = [20, 6, 12], of = "tile", floor = "carpet" }
model = { source = "models/guard.glb" }
filters = ["grayscale", { blur = 3 }]
```

All of them are described here in one line each, by which they are read, written, checked, copied and compared. What
they do is for whoever asks for them by kiran_scene_handle. Only a light is the core's own, a KiranLight.

```cyrius
# What of an entity in a scene is for somebody else.
enum KiranScenePart {
    # Its `sound`.
    KIRAN_SCENE_SOUND = 0;
    # Its `physics`.
    KIRAN_SCENE_PHYSICS = 1;
    # Its `room`, `wall` and `door`.
    KIRAN_SCENE_ROOM = 2;
    KIRAN_SCENE_WALL = 3;
    KIRAN_SCENE_DOOR = 4;
    # Its `weather` and its `machine`.
    KIRAN_SCENE_WEATHER = 5;
    KIRAN_SCENE_MACHINE = 6;
    # Its `voice`, of somebody who speaks or of an animal.
    KIRAN_SCENE_VOICE = 7;
    # Its `model`, `picture`, `light` and `camera`.
    KIRAN_SCENE_MODEL = 8;
    KIRAN_SCENE_PICTURE = 9;
    KIRAN_SCENE_LIGHT = 10;
    KIRAN_SCENE_CAMERA = 11;
    # Its `film`.
    KIRAN_SCENE_FILM = 12;
    # Its `grading`, of what its camera sees, and its `filters`, for its picture or that of its material.
    KIRAN_SCENE_GRADING = 13;
    KIRAN_SCENE_FILTERS = 14;
    # Whether it is `shared` with the other machines of a game.
    KIRAN_SCENE_SHARED = 15;
    # Its `script`.
    KIRAN_SCENE_SCRIPT = 16;
    # Its `heat`, what it `breaks` like, and its `wing`.
    KIRAN_SCENE_HEAT = 17;
    KIRAN_SCENE_BREAKS = 18;
    KIRAN_SCENE_WING = 19;
    # Its `personality`, as a `creature` what it needs, and its `character`, for a language model.
    KIRAN_SCENE_PERSONALITY = 20;
    KIRAN_SCENE_CREATURE = 21;
    KIRAN_SCENE_CHARACTER = 22;
    # Its `plant`, its `germs`, how it `decays`, and as a `runner` what makes it tired.
    KIRAN_SCENE_PLANT = 23;
    KIRAN_SCENE_GERMS = 24;
    KIRAN_SCENE_DECAYS = 25;
    KIRAN_SCENE_RUNNER = 26;
    # Its `orbit` round what it hangs on, and the `climate` around it.
    KIRAN_SCENE_ORBIT = 27;
    KIRAN_SCENE_CLIMATE = 28;
    # Whom it goes along behind: its `follow`, for a camera.
    KIRAN_SCENE_FOLLOW = 29;
    # Who is moved by the keys: its `player`.
    KIRAN_SCENE_PLAYER = 30;
    # A `text` over the picture, a `menu`, and what hangs on one: a `button`, a `slider` and a `tick`.
    KIRAN_SCENE_TEXT = 31;
    KIRAN_SCENE_MENU = 32;
    KIRAN_SCENE_BUTTON = 33;
    KIRAN_SCENE_SLIDER = 34;
    KIRAN_SCENE_TICK = 35;
}

# What the file says with one of these words. Bit k of `has` is 1 when it gives key k. `texts` are Strs and `numbers`
# those of all keys, one after the other; what the file doesn't give is 0.
#
# For `filters` the first text has a KiranFilterSaid for each, byte by byte. The second is the name of the first one
# that kiran doesn't know, or 0, and the third has all of those: a line for each, with how many of the known come before
# it, a blank, and what the file says. For `shared` the first number is 1 or 0.
struct KiranWordDef { has; texts: i64[_KIRAN_WORD_MOST]; numbers: f32[_KIRAN_WORD_MOST]; }

# One of these keys: its name, how many numbers it has, or 0 for a text, whether it has to be there, and which of the
# marks its numbers have, or 0.
struct KiranWordKey { name: u8[24]; many; needed; rule; }

# What makes such a sound. Append-only.
enum KiranEnvironmentKind {
    KIRAN_SOUND_THUNDER = 0;
    KIRAN_SOUND_RAIN = 1;
    KIRAN_SOUND_WIND = 2;
    KIRAN_SOUND_FIRE = 3;
    KIRAN_SOUND_WATER = 4;
    KIRAN_SOUND_AMBIENT = 5;
    KIRAN_SOUND_FOOTSTEP = 6;
    KIRAN_SOUND_IMPACT = 7;
}

# What runs. Append-only.
enum KiranMechanicalKind {
    KIRAN_SOUND_ENGINE = 0;
    KIRAN_SOUND_MOTOR = 1;
    KIRAN_SOUND_GEAR = 2;
    KIRAN_SOUND_TURBINE = 3;
    KIRAN_SOUND_CHAIN = 4;
    KIRAN_SOUND_BELT = 5;
}

# So many °C in K.
fn kiran_kelvin(celsius: f32): f64

# So many K in °C.
fn kiran_celsius(kelvin: f64): f32

# A filter: its number, how much, and how many pixels it reaches.
struct KiranFilterSaid { kind: u32; amount: f32; radius: u32; }

# Append-only.
enum KiranDoes {
    # It is only told.
    KIRAN_DOES_TELL = 0;
    # It closes all menus, and the game goes on.
    KIRAN_DOES_GO_ON = 1;
    # It lets the level begin anew.
    KIRAN_DOES_AGAIN = 2;
    # It ends the game.
    KIRAN_DOES_QUIT = 3;
    # It opens the menu of this name on top of this one.
    KIRAN_DOES_MENU = 4;
    # It goes to the level in this file.
    KIRAN_DOES_LEVEL = 5;
}
```

## keys

The words in a level that kiran doesn't know. Loading passes over them, as in 1.1.0, but they are written
down with the nearest word that there is, for kiran_scene_check and for the log: `positoin (position?)`.

A word that begins with an underscore is somebody's own, a game's or an editor's: `_score = 5`. kiran leaves it alone,
and writes it again when it saves the level. An entity, a prefab and the level itself can have such words.

```cyrius
# What was written down of an entity, a prefab or a level: `unknown` is a vec of Strs, or 0, and `own` the lines of
# somebody's own, or 0.
struct KiranKeys { unknown; own: Str; }

# The nearest word so far, when one is looked for: where it begins, how long it is, and how far away.
struct KiranNearest { at; len; apart; }

# What the words of a table are: two lists, and for `words` 1 those of an entity as well, and for 2 those of a prefab.
# `own` says whether it can have somebody's own.
struct KiranKeysKnown { list: cstring; more: cstring; words; own; }
```

## scene

What a scene file says, as records: loaded from CYML or TOML, and written as either (ADR 010). What a
scene holds is the same in both, and so are the records; only the layout differs. Putting a scene into a world is
not here.

```cyrius
var err: KiranError;
var t, scene = kiran_scene_load_file("levels/one.cyml", &err);
if (t == Err) { println(kiran_error_text(&err)); }
...
kiran_scene_free(scene);
```

A scene owns all its memory. A `Str` in it may be 0 where it says so.

```cyrius
# The two kinds of files.
enum KiranSceneFormat {
    # A list: an entry for each prefab and entity, children by the id of their parent, and texts below `---`.
    KIRAN_SCENE_CYML = 0;
    # 1.1.0's: `[[prefabs]]`, `[[entities]]`, and `[[entities.children]]` inside of their parent.
    KIRAN_SCENE_TOML = 1;
}

# The most bytes that a scene file may have, 1.1.0's limit.
const KIRAN_SCENE_BYTES_MOST = 10485760;

# How many levels of entities a TOML scene is written with. bayan reads 128 tables and lists inside of each other:
# two for each level, and up to three for the details of an entity. In CYML there is no limit.
const KIRAN_SCENE_TOML_LEVELS = 62;

# How a surface looks. `texture` is the path of a picture, or 0. As JSON it is read and written by what the compiler
# generates: KiranMaterial_from_json_str, KiranMaterial_to_json and KiranMaterial_to_json_a (ADR 011).
struct KiranMaterial { color: f32[4]; texture: Str; metallic: f32; roughness: f32; }

# A sound that an entity makes. `spatial` and `looping` are 0 or 1.
struct KiranSoundDef { source: Str; volume: f32; spatial; looping; }

# Which sizes of a collider the file gives, and whether it says how heavy the body is.
enum KiranColliderHas {
    KIRAN_COLLIDER_RADIUS = 1;
    KIRAN_COLLIDER_HALF_HEIGHT = 2;
    KIRAN_COLLIDER_HALF_EXTENTS = 4;
    KIRAN_COLLIDER_POINT_A = 8;
    KIRAN_COLLIDER_POINT_B = 16;
    KIRAN_COLLIDER_MASS = 32;
}

# The body of an entity and the shape it collides with: "ball", "box", "capsule" or "segment". `has` is a sum of
# KIRAN_COLLIDER_*; a size that it doesn't have is 0. `mass` is in kg, however large the body is; without one it is as
# heavy as its size makes it. 1.1.0 has that for its colliders, and no word for it in a scene.
struct KiranPhysicsDef {
    body_type: Str;
    shape: Str;
    has;
    radius: f64; half_height: f64; half_extents: f64[3]; point_a: f64[3]; point_b: f64[3];
    mass: f64;
}

# An entity or a prefab of a scene. A prefab has no parent, prefab, sound or physics, and of the words only those for
# what is seen, and for whom, for a script, for heat, wear and wings, and for who somebody is: from KIRAN_SCENE_MODEL
# on.
#
# `id` is what others call it by; an entity from a TOML file may have none (0). `prefab` and `text` may be 0. `tags`
# is a vec of Strs. `material`, `sound` and `physics` are 0 when the file has none, and so are the `words`: a
# KiranWordDef for each KIRAN_SCENE_* from KIRAN_SCENE_ROOM on. `lent` has a bit for each word that an entity which
# was spawned has from its prefab. `placed` is 1 when the file gives a position. That is there twice, each rounded
# once from the decimal: as f64s for a body, and as f32s for what is drawn (C5). `turned` is 1 when it gives a `turn`:
# an axis and degrees, for kiran_turn_set. `sized` is 1 when it gives a `size`, how large along each axis. `lit` is 1
# when it has a light. `up` is its parent, or 0. `first` is its first child and `next` its next sibling, in the order
# of the file. `keys` has the words that kiran doesn't know (keys.cyr), and `of` is its scene.
struct KiranEntityDef {
    id: Str; name: Str; prefab: Str; text: Str; tags;
    material: *KiranMaterial; sound: *KiranSoundDef; physics: *KiranPhysicsDef; words: i64[_KIRAN_SCENE_WORDS]; lent;
    position: f64[3]; position32: f32[3]; placed;
    turn: f64[4]; turned;
    size: f32[3]; sized;
    light_intensity: f32; lit;
    up: *KiranEntityDef; first: *KiranEntityDef; next: *KiranEntityDef;
    last; parent: Str; at; at_len; mark;                   # while it is loaded or written
    keys: KiranKeys; of: *KiranSceneDef;
}

# A scene. `description` may be empty. `prefabs` and `entities` are vecs of KiranEntityDef in the order of the file,
# children among the others, and `first` is the first entity that has no parent. `unknown` is how many words there are
# that kiran doesn't know.
struct KiranSceneDef {
    al; name: Str; description: Str; prefabs; entities; first: *KiranEntityDef;
    last; prefab_ids; entity_ids; keys: KiranKeys; unknown;
}

# White, neither metal nor mirror: 1.1.0's default.
fn kiran_material_default(m: *KiranMaterial): i64

# Gives the scene's memory back. Nothing of it may be used after that.
fn kiran_scene_free(s: *KiranSceneDef): i64

# The entity with this id, or 0.
fn kiran_scene_entity(s: *KiranSceneDef, id: Str): *KiranEntityDef

# The prefab with this id, which in a TOML file is its name, or 0.
fn kiran_scene_prefab(s: *KiranSceneDef, id: Str): *KiranEntityDef

# Loads a scene from the `len` bytes at `text`, a file of `format`. Returns `Ok` with a *KiranSceneDef, which
# kiran_scene_free gives back, or `Err` with a code. `text` is not needed afterwards.
# A mistake in what it says, such as a prefab that is not there, is none here: kiran_scene_check lists those, and the
# log has the words that nobody knows.
fn kiran_scene_load(text, len, format, err: *KiranError): Result

# Loads the scene from the file at `path`, whose name ends with .cyml or .toml. See kiran_scene_load. What is wrong is
# told with the path: `levels/one.cyml: line 3: there is no such kind: entty`. Only an ordinary file is read, of at
# most KIRAN_SCENE_BYTES_MOST bytes. It may lie anywhere: kiran_asset_path_check is for paths that somebody else
# gives.
fn kiran_scene_load_file(path: cstring, err: *KiranError): Result

# Writes the scene as a file of `format`. Returns `Ok` with a Str from the Allocator `a`, or `Err` with a code. What
# is written loads again as the same scene: every number is written with the digits that give it back, and blanks
# around a text are the only thing that CYML drops. What couldn't be loaded again is an `Err`: more than
# KIRAN_SCENE_BYTES_MOST bytes, or a text that is no UTF-8.
#
# CYML needs a name for everything, and each only once. An entity without an id gets one when it is written, and so
# does a prefab that is called "", and they keep it. Of prefabs with one name only the first is written, which is the
# one that counts.
fn kiran_scene_write(s: *KiranSceneDef, format, a, err: *KiranError): Result
```

## scene_make

A scene that a program puts together, in place of a file:

```cyrius
var s = kiran_scene_new(str_from("Yard"), 0, &err)?;
var table = kiran_scene_add(s, str_from("table"), str_from("Table"), 0, &err)?;
kiran_scene_place(table, 0.0, 1.0, 0.0);
kiran_scene_say(table, str_from("model = { shape = \"box\" }\nphysics = { ... }"), &err)?;
var cup = kiran_scene_add(s, 0, str_from("Cup"), table, &err)?;          # it stands on the table
```

What comes of it is the same as if a file had said it: it can be looked at, checked, spawned, written and freed like
one that was loaded, and one that was loaded can be added to. All texts are copied. Whatever goes wrong changes
nothing, and the scene is as good as before.

```cyrius
# Makes a scene with this name and description, or 0 for none, and nothing in it. `Ok` with a *KiranSceneDef, which
# kiran_scene_free gives back, or `Err` without memory. rust src/scene.rs: SceneDefinition
fn kiran_scene_new(name: Str, description: Str, err: *KiranError): Result

# Adds an entity with this name behind those that there are: below `up`, as its last child, or for 0 below nobody. By
# its `id` others call it, and there may be none (0). `Ok` with its *KiranEntityDef. `Err` for an id that is there
# already or empty, for an `up` of another scene or that is a prefab, and without memory.
fn kiran_scene_add(s: *KiranSceneDef, id: Str, name: Str, up: *KiranEntityDef, err: *KiranError): Result

# Adds a prefab, which entities take over by its `id` (kiran_scene_use). `Ok` and `Err` as above. In a TOML file the
# name of a prefab is its id as well.
fn kiran_scene_add_prefab(s: *KiranSceneDef, id: Str, name: Str, err: *KiranError): Result

# Lets an entity be made of the prefab with this id. Whether there is one is looked at when it is spawned or checked, as
# with a file, so the prefab can come later. `Err` for a prefab, which is made of none.
fn kiran_scene_use(d: *KiranEntityDef, prefab: Str, err: *KiranError): Result

# Gives an entity or a prefab one more tag.
fn kiran_scene_tag(d: *KiranEntityDef, tag: Str, err: *KiranError): Result

# Gives it a note, the text that stands below its entry in a CYML file.
fn kiran_scene_note(d: *KiranEntityDef, text: Str, err: *KiranError): Result

# Puts it there, seen from whom it hangs on, in metres. A body begins at the f64s, and what is drawn of it at the f32s
# next to them (C5). Returns 1, or 0 for no entity.
fn kiran_scene_place(d: *KiranEntityDef, x: f64, y: f64, z: f64): i64

# Turns it by so many degrees around the axis (x, y, z), as `turn` in a file does. Returns as above.
fn kiran_scene_turn(d: *KiranEntityDef, x: f64, y: f64, z: f64, degrees: f64): i64

# Makes it so large along each axis, as `size` in a file does. Returns as above.
fn kiran_scene_size(d: *KiranEntityDef, x: f32, y: f32, z: f32): i64

# Says something more of an entity or a prefab, in the words of a TOML file: all that can stand there but its id, its
# name, its note and its children, a line for each.
#
#     kiran_scene_say(d, str_from("material = { color = [1, 0, 0, 1] }\nlight = { intensity = 2 }"), &err)?;
#
# What was there of a word before is replaced, and tags are added. `Ok` with the entity. `Err` with what is wrong, and
# in which line, also for a word that kiran doesn't know; then nothing of it counts.
fn kiran_scene_say(d: *KiranEntityDef, words: Str, err: *KiranError): Result
```

## store

Values of one type in numbered slots, and the types that there are. The world keeps its components here,
with a slot for each entity, and its resources; KiranEvents what was published, and KiranChanges what was marked.

A type can be a component, a resource and an event once it says its name:

```cyrius
impl KiranComponent for Health { fn component_name(self): cstring { return "Health"; } }
```

It is found by that from then on (ADR 007), so the name has to be a text in quotes, and the type's own: no two types
of a program are called the same.

```cyrius
# What a type says to be a component.
trait KiranComponent {
    # Its name, as a text in quotes.
    fn component_name(self): cstring;
    # The address of a fn that gives back what a value owns, `fn bag_drop(b: *Bag): i64`, if it owns anything. It is
    # called when a value is replaced, removed or goes with its entity, and puts nothing into what the value was in.
    # It may look at the world and despawn others, also while that is being freed; but nothing can be put in then.
    fn component_drop(self): i64 { return 0; }
}

# `pages` is a vec of blocks, one for each _KIRAN_PAGE slots, 0 where nobody has a value. A block has a bit for each
# slot and behind them the values. It never moves, so the address of a value is good for as long as the value is
# there. `size` is the type's, `stride` the bytes from one value to the next, `count` how many there are. `room` is
# for how many values a block is: _KIRAN_PAGE, or 1 where there is only slot 0. `changed` is a resource's.
struct KiranStore { name: cstring; size; stride; drop; pages; count; room; changed; }

# `list` is a vec of the stores in the order of their first value, and `by_name` finds them by the address of the name:
# the same text in quotes is the same address wherever it stands in a program. Every access to a component looks one
# up, so `near` remembers some that were found: in each of 16 places a store. It is one word and nothing beside it, so
# that several threads may look types up at once. Once they are `closed` nothing is put in any more.
struct KiranStores { list; by_name; room; closed; near: i64[16]; }
```

## world

The world of a game: its entities, and what they have.

```cyrius
struct Health { hp; most; }
impl KiranComponent for Health { fn component_name(self): cstring { return "Health"; } }
```

```cyrius
var crate = kiran_spawn(world, &err)?;
var health = Health { 70, 100 };
kiran_set(world, crate, &health, &err)?;
var h: *Health = kiran_get<Health>(world, crate);    # 0 when it has none
```

```cyrius
var q: KiranQuery;
kiran_query<Health>(world, &q);                      # everybody who has a health,
kiran_query_with<Speed>(&q);                         # and a speed as well
while (kiran_query_next(&q) == 1) {
    var its: *Speed = kiran_query_get<Speed>(&q);    # and q.entity is who
}
```

An entity is a number, its id: the slot it has in the lower 32 bits, and in the upper ones how often that slot was
given out before, its generation. An id that is kept after its entity is gone is stale, and never means another one.
As text it is `3v1`, slot 3 in generation 1.

```cyrius
# The id of slot `index` in `generation`, both below 2^32.
fn kiran_entity(index, generation): i64

# The slot of an entity.
fn kiran_entity_index(entity): i64

# How often its slot was given out before.
fn kiran_entity_generation(entity): i64

# The most bytes of an entity's text, with its NUL.
const KIRAN_ENTITY_TEXT = 24;

# Writes an entity as `3v1` into the KIRAN_ENTITY_TEXT bytes at `into`. Returns how long it is.
fn kiran_entity_text(entity, into): i64

# Gives out ids. `slots` is a vec with a word for each slot: twice its generation, and 1 more while its entity is
# alive. `free` is a vec of the slots to be given out again, the last one first. It always has room for all of them,
# so that taking an entity away needs no memory. `alive` counts the living.
struct KiranEntities { slots; free; alive; }

# Makes `e` empty. Returns 1, or 0 when there is no memory.
fn kiran_entities_init(e: *KiranEntities): i64

# Gives the memory back.
fn kiran_entities_drop(e: *KiranEntities): i64

# A new entity: in the slot that was left last, or else in a new one. `Ok` with its id, or `Err` without memory.
fn kiran_entities_spawn(e: *KiranEntities, err: *KiranError): Result

# Whether the entity is there: not gone, and none that never was.
fn kiran_entities_alive(e: *KiranEntities, entity): i64

# Takes an entity away. From then on its id is stale. `Err` when it isn't there.
fn kiran_entities_despawn(e: *KiranEntities, entity, err: *KiranError): Result

# How many are alive.
fn kiran_entities_count(e: *KiranEntities): i64

# A world. `tick` counts its steps, for whoever wants to know what has changed since one.
struct KiranWorld { entities: KiranEntities; components: KiranStores; resources: KiranStores; tick; }

# An empty world: `Ok` with a *KiranWorld, which kiran_world_free gives back, or `Err` without memory.
fn kiran_world_new(err: *KiranError): Result

# Gives a world back with all that is in it. 0 is no world, and nothing is done.
#
# The first to end is its KiranJobs, so that every job that was submitted still finds all of the world. A pool that lies
# in a struct of the game's own has to be dropped before this. As a job can't wait for its own pool, nothing is done
# either when one of them calls this for the world that has the pool.
fn kiran_world_free(w: *KiranWorld): i64

# A new entity, with nothing on it. `Ok` with its id, or `Err` without memory.
fn kiran_spawn(w: *KiranWorld, err: *KiranError): Result

# Takes an entity out of the world, with all that it has. `Err` when it isn't there.
fn kiran_despawn(w: *KiranWorld, entity, err: *KiranError): Result

# Whether an entity is in the world: not gone, and none that never was.
fn kiran_is_alive(w: *KiranWorld, entity): i64

# How many entities there are.
fn kiran_entity_count(w: *KiranWorld): i64

# Goes on by one step.
fn kiran_world_step(w: *KiranWorld): i64

# The number of the step the world is at. It begins with 0.
fn kiran_world_tick(w: *KiranWorld): i64

# Gives the entity this value, in place of one of the same type that it had. The world keeps a copy, and from then
# on what the value owns belongs to the world. `Ok` with the address of the copy; `Err` when the entity isn't there,
# without memory, or when another type has the same name. Then the value is still the caller's.
fn kiran_set<T: KiranComponent>(w: *KiranWorld, entity, value: *T, err: *KiranError): Result

# The entity's value of this type, to read or to change, or 0: when it has none, or is gone.
fn kiran_get<T: KiranComponent>(w: *KiranWorld, entity): *T

# Whether the entity has a value of this type.
fn kiran_has<T: KiranComponent>(w: *KiranWorld, entity): i64

# Takes the entity's value of this type away. With `out` it is moved there, and what it owns with it; for 0 it is
# given back. Returns whether there was one.
fn kiran_remove<T: KiranComponent>(w: *KiranWorld, entity, out: *T): i64

# Gives the world this value, in place of one of the same type that it had. For who owns what, see kiran_set. It
# counts as changed.
fn kiran_set_resource<T: KiranComponent>(w: *KiranWorld, value: *T, err: *KiranError): Result

# Takes the world's value of this type away. With `out` it is moved there, and what it owns with it; for 0 it is given
# back. Returns whether there was one.
#
# One of kiran's own ends what it stands for: without its KiranPhysics nothing falls any more, and what asks for it says
# so. What entities have for it stays on them, and its `start` begins anew. Not to be called for a resource that is at
# work right now, such as the KiranPhysics in a function of kiran_physics_along.
fn kiran_remove_resource<T: KiranComponent>(w: *KiranWorld, out: *T): i64

# The world's value of this type, to read, or 0 when it has none.
fn kiran_resource<T: KiranComponent>(w: *KiranWorld): *T

# The same, to change it: from now on it counts as changed.
fn kiran_resource_mut<T: KiranComponent>(w: *KiranWorld): *T

# Whether it was set, or asked for to be changed, since kiran_resource_seen. That counts within one step, too.
fn kiran_is_resource_changed<T: KiranComponent>(w: *KiranWorld): i64

# From now on it counts as unchanged, until the next change.
fn kiran_resource_seen<T: KiranComponent>(w: *KiranWorld): i64

# The most types of a query.
const KIRAN_QUERY_TYPES = 8;

# Where a query is: at `entity`. `kinds` are the stores of its types, `many` of them, the one with the fewest values
# first; `next` is the slot from where it goes on, and -1 at the end.
struct KiranQuery { entity; world; many; next; kinds: i64[KIRAN_QUERY_TYPES]; }

# Begins a query for everybody who has an A.
fn kiran_query<A: KiranComponent>(w: *KiranWorld, q: *KiranQuery): i64

# Before it goes on for the first time: only who has a B as well, for as many types as there is need of. Returns 1,
# or 0 past KIRAN_QUERY_TYPES of them; then the query finds nobody.
fn kiran_query_with<B: KiranComponent>(q: *KiranQuery): i64

# Goes on to the next one. Returns 1 with them in `q.entity`, or 0 at the end.
fn kiran_query_next(q: *KiranQuery): i64

# The value of this type of whom the query is at, or 0 when the query isn't about it.
fn kiran_query_get<T: KiranComponent>(q: *KiranQuery): *T
```

## clock

The time of a game: how long the last frame took, how long it has been running, and how many steps of one
length are due.

```cyrius
kiran_clock_init(clock);                              # steps of 1/60 s
...
kiran_clock_tick(clock, seconds);                     # once in each frame, with what it took
while (kiran_clock_consume(clock) == 1) { ... }       # the world moves on by clock.timestep
draw(kiran_clock_part(clock));                        # and is seen a part of the way to the next step
```

Nothing gets lost in it, after a frame or after a year: times are added up without any error (ADR 008), and rounded
where they are read. Only of a frame that took longer than `most`, a quarter of a second, the rest doesn't count: the
world stood still for that long. Otherwise a machine that wakes up after a night would have to do a million steps
first, and one that is too slow for its game would fall further behind with every frame.

```cyrius
# A clock. To read: `delta` is the time of the last frame, `elapsed` that of all frames, `frame` how many there were,
# and `timestep` how long a step is, all in seconds. `counted` is how much of the last frame counts for the world, which
# is `delta` or less: whatever moves with the frames and not in steps gets that. `most` is how much that can be, see
# kiran_clock_set_most.
#
# The rest is the clock's own: `late` is 1 after a frame that took too long, and `total` is what `elapsed` is read from.
# `left` is the time that no step has used yet, `steps` times over, and each step uses up `cost` of that. So a step can
# be 1/60 s, which no f64 is: then 60 times the time is added up, and a step costs 1.
struct KiranClock {
    delta: f64; elapsed: f64; frame; timestep: f64; counted: f64; most: f64; late;
    steps; cost: f64; total: KiranSum64; left: KiranSum64;
}

# How many seconds of a frame count at the most, until kiran_clock_set_most says something else: 15 steps of 1/60 s.
const KIRAN_CLOCK_MOST = 0.25;

# A clock at 0, with steps of 1.0 / 60.0 s.
fn kiran_clock_init(c: *KiranClock): i64

# From now on a step takes this many seconds. `Err` unless it is a number above 0; then the clock keeps the steps that
# it has. The number is taken as it is, and 0.1 is a little more than 1/10: 9 such steps fit into a second. For ten
# see kiran_clock_set_rate.
fn kiran_clock_set_timestep(c: *KiranClock, seconds: f64, err: *KiranError): Result

# From now on there are so many steps in so many seconds: 60 and 1, or 60000 and 1001 for television in America. Both
# are whole numbers from 1 to 2^31 - 1, and `Err` tells of any other; then the clock keeps the steps that it has. This
# is for times that were measured. A frame of 1.0 / 60.0 is a little shorter than 1/60 s, so 60 of those are 59 steps
# here.
fn kiran_clock_set_rate(c: *KiranClock, steps, seconds, err: *KiranError): Result

# From now on so many seconds of a frame count at the most, but never less than two steps, or a clock with long ones
# would stand still. F64_INFINITY is for whoever lets much time pass at once on purpose, such as a program without a
# screen that plays an hour: then all of it counts. `Err` unless it is above 0; then the clock keeps what it has.
fn kiran_clock_set_most(c: *KiranClock, seconds: f64, err: *KiranError): Result

# A frame is over, and has taken `dt` seconds. Below 0, or when it is no number, it counts as 0: one bad frame must not
# stop the clock for good. Of one that took longer than `most` only so much counts, which `counted` says; `delta` and
# `elapsed` have all of it.
fn kiran_clock_tick(c: *KiranClock, dt: f64): i64

# Returns 1 when a step is due, which is then done, and else 0.
fn kiran_clock_consume(c: *KiranClock): i64

# How many steps are due, 4294967295 at most.
fn kiran_clock_pending(c: *KiranClock): i64

# How far the next step is due, from 0 to 1, when all that are due are done: the part of it that has passed already,
# within 1 ulp. kiran_bodies_show takes it. With steps still due it is more than 1.
fn kiran_clock_part(c: *KiranClock): f64
```

## world_time

How fast time goes for the world: for plants, planets, hunger and all else that is slower than a
game. At first a second of the game is one of the world. What is quick goes by the game's own seconds, whatever this
says: bodies, heat, wings, feelings and tired legs.

```cyrius
kiran_world_set_speed(world, 60.0, &err)?;           # a day in 24 minutes
kiran_world_time_pass(world, 1.0 / 60.0, &err)?;     # once in a frame
```

Whoever lives by it takes a step of the game, as animals do, and asks here how long that is for the world; or asks how
much of the world's time has gone by since it asked last, as plants, germs and radioactive stones do.

A world has a date and a place as well, for its seasons: at first the first day of spring at 45 degrees north.

```cyrius
kiran_world_set_date(world, 355.0, 60.0, &err)?;     # the shortest day, in Oslo
```

```cyrius
# A resource. `speed` is how many seconds of the world go by in one of the game: 0 stops them. `elapsed` is how many
# have gone by, rounded once from `total`, which has all of them. `day` is the day of the year that it was, from 1 on
# with a part for the time of day, when `since` had gone by, and `latitude` where the world is, in degrees, below 0 in
# the south.
struct KiranWorldTime { speed: f64; elapsed: f64; total: KiranSum64; day: f64; latitude: f64; since: KiranWide; }

# How many seconds of the world go by in one of the game: 1 as long as nobody says anything else, and 0 for a speed
# below 0 or that is no number.
fn kiran_world_speed(w: *KiranWorld): f64

# Lets it go so fast from now on. `Err` for a speed below 0 or that is no number, or without memory.
fn kiran_world_set_speed(w: *KiranWorld, speed: f64, err: *KiranError): Result

# Lets `dt` seconds of the game go by. Only kiran_world_time tells of it: whoever lives by the time of the world is
# told of a step by a call of their own. `Err` without memory.
fn kiran_world_time_pass(w: *KiranWorld, dt: f64, err: *KiranError): Result

# How many seconds of the world have gone by since its beginning.
fn kiran_world_time(w: *KiranWorld): f64

# Up to when somebody knows the time of a world. All bits 0 is somebody who has never asked.
struct KiranWorldSeen { at: KiranWide; asked; }

# Says which day of the year it is now, from 1 to 365, with a part for the time of day, 0.5 at noon; and where the
# world is, in degrees, from -90 at the south pole to 90 at the north pole. A year has 365 days. `Err` for a day or a
# place that there isn't, or without memory.
fn kiran_world_set_date(w: *KiranWorld, day: f64, latitude: f64, err: *KiranError): Result

# Where the world is, in degrees.
fn kiran_world_latitude(w: *KiranWorld): f64

# Which day of the year it is, from 1 to 365, with a part for the time of day.
fn kiran_world_day(w: *KiranWorld): f64
```

## changes

Which components were added or changed, and in which step of the world. The world doesn't fill it in:
whoever changes a component marks it, and forgets an entity that is gone.

```cyrius
kiran_mark_changed<Health>(changes, crate, kiran_world_tick(world), &err)?;
...
if (kiran_is_changed<Health>(changes, crate, last_look) == 1) { ... }
```

```cyrius
# What was marked: for each type a KiranChange for each slot that has one.
struct KiranChanges { marks: KiranStores; }

# One of them. Who it was, and in which step. All bits of an entity are turned over, so that 0 is nobody. An entity
# takes the place of an earlier one in its slot, so this doesn't grow without end.
struct KiranChange { changed; changed_at; added; added_at; }

# Begins with nothing marked. Returns 1, or 0 when there is no memory.
fn kiran_changes_init(c: *KiranChanges): i64

# Gives the memory back.
fn kiran_changes_drop(c: *KiranChanges): i64

# Marks the entity's T as changed in this step. `Err` without memory, or for KIRAN_ENTITY_NONE.
fn kiran_mark_changed<T: KiranComponent>(c: *KiranChanges, entity, tick, err: *KiranError): Result

# Marks it as added in this step. `Err` as for the one above.
fn kiran_mark_added<T: KiranComponent>(c: *KiranChanges, entity, tick, err: *KiranError): Result

# Whether the entity's T was changed after step `since`.
fn kiran_is_changed<T: KiranComponent>(c: *KiranChanges, entity, since): i64

# Whether it was added after step `since`.
fn kiran_is_added<T: KiranComponent>(c: *KiranChanges, entity, since): i64

# Forgets all marks of an entity. Those of another one in the same slot stay.
fn kiran_changes_forget(c: *KiranChanges, entity): i64
```

## events

What happened, for whoever wants to know: published by one part of a game and taken by another, by its
type (KiranComponent).

```cyrius
kiran_publish(events, &hit, &err)?;
...
var many = kiran_drain<Hit>(events);                 # takes all that wait
for (var i = 0; i < many; i += 1) {
    var hit: *Hit = kiran_drained<Hit>(events, i);   # in the order in which they came
}
```

What was taken stays where it is until the next kiran_drain of its type, and what it owns with it. What is
published in the meantime waits for that one.

So only one can take them. Several who want to know of the same things read them instead, each with a KiranReader of
its own, which says how far it has got:

```cyrius
var mine: KiranReader;                               # kept from frame to frame, and all 0 at first
var many = kiran_read<Hit>(events, &mine);           # those that are new to this one
for (var i = 0; i < many; i += 1) { var hit: *Hit = kiran_read_at<Hit>(events, &mine, i); }
```

That needs somebody who says when a frame is over, as kiran's loop does: kiran_events_next_frame. From then on an
event is there until the end of the frame after its own, whether anybody has taken or read it or not. Whoever looks
once in a frame sees each one once, and nothing piles up that nobody wants.

```cyrius
# In `waiting` are those that came last, in `taken` those before them, of each type: without frames these are what the
# last kiran_drain has taken, and with them (`framed` 1) what came in the frame before. `marks` has a KiranEventMark for
# each type.
struct KiranEvents { waiting: KiranStores; taken: KiranStores; marks: KiranStores; framed; }

# Events of a type are numbered from 0 on. `first` is the number of the oldest one that is still there, `next` that of
# the first one that no kiran_drain has taken, and `from` that of the first one that the last kiran_drain took.
struct KiranEventMark { first; next; from; many; }

# How far somebody has read the events of a type: all before number `next`, and the last kiran_read gave those from
# number `from` on. With all bits 0 it begins with the oldest one there is.
struct KiranReader { next; from; many; }

# Begins without any. Returns 1, or 0 when there is no memory.
fn kiran_events_init(e: *KiranEvents): i64

# Gives the memory back, and what the events own.
fn kiran_events_drop(e: *KiranEvents): i64

# Lets it wait behind those of its type. A copy is kept, and from then on what the event owns belongs to `e`. `Err`
# without memory, or when another type has the same name; then it is still the caller's.
fn kiran_publish<E: KiranComponent>(e: *KiranEvents, event: *E, err: *KiranError): Result

# Takes all that wait of this type. Those that were taken before are given back. Returns how many there are now.
fn kiran_drain<E: KiranComponent>(e: *KiranEvents): i64

# Number i of those that the last kiran_drain of this type has taken, the first one 0, or 0 when there is none.
fn kiran_drained<E: KiranComponent>(e: *KiranEvents, i): *E

# Finds those of this type that are new to `r`, and takes them from nobody else. Returns how many there are. Each that
# is still there is found once: see above for how long that is.
fn kiran_read<E: KiranComponent>(e: *KiranEvents, r: *KiranReader): i64

# Number i of those that the last kiran_read with `r` has found, the first one 0, or 0 when there is none, or not any
# more.
fn kiran_read_at<E: KiranComponent>(e: *KiranEvents, r: *KiranReader, i): *E

# Says that a frame is over: whatever came in the frame before this one is given back, of all types. Once in a frame,
# when everybody has looked. kiran's loop does it.
fn kiran_events_next_frame(e: *KiranEvents): i64

# How many of this type wait.
fn kiran_event_count<E: KiranComponent>(e: *KiranEvents): i64

# Gives back all events of all types, those that wait and those that were taken.
fn kiran_events_clear(e: *KiranEvents): i64
```

## commands

Several components at once, and changes to a world that wait.

```cyrius
var new = kiran_commands_spawn(commands, &err)?;     # nobody is there yet
kiran_bundle_with(new, &health, &err)?;
kiran_commands_despawn(commands, crate, &err)?;
...
kiran_commands_apply(commands, world, &err)?;        # now it happens, in this order
```

```cyrius
# Components that nobody has yet, in the order in which they were added.
struct KiranBundle { first; last; }

# One of them. Its value lies behind it.
struct KiranBundled { next; name: cstring; size; drop; }

# Begins with nothing in it.
fn kiran_bundle_init(b: *KiranBundle): i64

# Gives back what is in it, unless it was given to somebody.
fn kiran_bundle_drop(b: *KiranBundle): i64

# Adds a component. Of two of one type the later one counts. A copy is kept, and from then on what the value owns
# belongs to the bundle. `Err` without memory; then it is still the caller's.
fn kiran_bundle_with<T: KiranComponent>(b: *KiranBundle, value: *T, err: *KiranError): Result

# Gives the entity all of it, and leaves the bundle empty; or gives it nothing, and the bundle keeps what it has:
# when the entity isn't there, without memory, or when two types have the same name.
fn kiran_bundle_apply(b: *KiranBundle, w: *KiranWorld, entity, err: *KiranError): Result

# Changes that wait: a vec of KiranCommand, in the order in which they were asked for.
struct KiranCommands { list; }

enum KiranCommandKind {
    _KIRAN_COMMAND_SPAWN = 0;
    _KIRAN_COMMAND_DESPAWN = 1;
    _KIRAN_COMMAND_SET = 2;
    _KIRAN_COMMAND_REMOVE = 3;
}

# One of them. `with` is what a new entity gets, or the one component that `entity` gets; `name` and `size` are the
# type's that it loses.
struct KiranCommand { kind; entity; name: cstring; size; with: KiranBundle; }

# Begins without any. Returns 1, or 0 when there is no memory.
fn kiran_commands_init(c: *KiranCommands): i64

# Gives the memory back. What still waits doesn't happen.
fn kiran_commands_drop(c: *KiranCommands): i64

# A new entity, once they are applied. `Ok` with its *KiranBundle: what is added to that by kiran_bundle_with, the
# entity will have. `Err` without memory.
fn kiran_commands_spawn(c: *KiranCommands, err: *KiranError): Result

# Takes the entity out of the world, once they are applied.
fn kiran_commands_despawn(c: *KiranCommands, entity, err: *KiranError): Result

# Gives the entity this value, once they are applied, if it is still there then. For who owns what, see
# kiran_bundle_with.
fn kiran_commands_set<T: KiranComponent>(c: *KiranCommands, entity, value: *T, err: *KiranError): Result

# Takes the entity's value of this type away, once they are applied.
fn kiran_commands_remove<T: KiranComponent>(c: *KiranCommands, entity, err: *KiranError): Result

# How many wait.
fn kiran_commands_count(c: *KiranCommands): i64

# Lets them all happen, in their order, and leaves none. Whoever asks for something while they do has it done as
# well. `Err` when one of them couldn't be done, for want of memory or because two types have the same name: it is
# left out as a whole, the others are done, and the error is the first one's.
fn kiran_commands_apply(c: *KiranCommands, w: *KiranWorld, err: *KiranError): Result
```

## scheduler

What a game does in each step, and in which order: its systems.

```cyrius
kiran_scheduler_add_fn(systems, "wind", KIRAN_STAGE_PHYSICS, &blow, &err)?;
var fall = kiran_scheduler_add(systems, &gravity, &err)?;      # a type that says what it does (KiranSystem)
kiran_scheduler_after(systems, fall, "wind", &err)?;
...
kiran_scheduler_run(systems, world, &err)?;                    # once for each step
```

They run one after another: first those of the first stage, then those of the next. Within a stage they run in the
order in which they were added, and only what somebody asked for by kiran_scheduler_after and _before changes that:
whoever has to wait runs as soon as all that it waits for are done.

```cyrius
# When a system runs.
enum KiranSystemStage {
    # What the player does.
    KIRAN_STAGE_INPUT = 0;
    # Bodies move, by steps of one length.
    KIRAN_STAGE_PHYSICS = 1;
    # The rules of the game.
    KIRAN_STAGE_GAME_LOGIC = 2;
    # What there is to see and to hear.
    KIRAN_STAGE_RENDER = 3;
}

# What a type says to be a system.
trait KiranSystem {
    # Its name, by which others wait for it. Several may have the same one.
    fn system_name(self): cstring;
    # The stage in which it runs, a KIRAN_STAGE_*.
    fn system_stage(self): i64;
    # What it does in each step. `err` is never 0.
    fn system_run(self, world: *KiranWorld, err: *KiranError): Result;
}

# A function as a system. It gets the world and a *KiranError, and returns 0 when all went well, or else the code that
# it has put there. A closure is one as well: `|world, err| { ...; return 0; }`.
struct KiranFnSystem { name: cstring; stage; run; }

# A system that was added. `it` is the system: the game's own, or `own` for a function. `rules` are the KiranRule that
# it asked for. The copy of its name lies behind it.
struct KiranScheduled { it: dyn KiranSystem; own: KiranFnSystem; name: cstring; stage; rules; }

# That it runs before all systems of a name, or else after them. The copy of that name lies behind it.
struct KiranRule { next; before; }

# The systems: `list` is a vec of the KiranScheduled in the order in which they were added, `order` one of the same in
# the order in which they run, once `sorted` is 1. While they are `running` that stays as it is.
struct KiranScheduler { list; order; sorted; running; }

# Begins without any. Returns 1, or 0 when there is no memory.
fn kiran_scheduler_init(s: *KiranScheduler): i64

# Gives the memory back. The systems themselves are the game's.
fn kiran_scheduler_drop(s: *KiranScheduler): i64

# Adds a system: `kiran_scheduler_add(systems, &gravity, &err)`. It stays the game's, and has to stay where it is for as
# long as they run. Its name and stage are asked for now. `Ok` with its number, for kiran_scheduler_after and _before;
# `Err` without memory or when there is no such stage. A system that is added while they run has its turn from the next
# time on.
fn kiran_scheduler_add(s: *KiranScheduler, system: dyn KiranSystem, err: *KiranError): Result

# Adds a function, see KiranFnSystem. Otherwise like kiran_scheduler_add.
fn kiran_scheduler_add_fn(s: *KiranScheduler, name: cstring, stage, run, err: *KiranError): Result

# From now on the system of this number runs after all of its stage that are called `name`, whether they are there
# already or not. A name that nobody in its stage has changes nothing. Systems that would wait for each other in a
# circle don't wait for one another. `Err` without memory, or for a number that no system has.
fn kiran_scheduler_after(s: *KiranScheduler, system, name: cstring, err: *KiranError): Result

# The same the other way round: it runs before all of them.
fn kiran_scheduler_before(s: *KiranScheduler, system, name: cstring, err: *KiranError): Result

# One step: every system runs once. When one fails the others still run, and the first failure is what is told, with the
# system's name in front of it: `gravity: there is no such entity: 3v1`. `Err` as well when there is no memory to put
# them in order; then none has run.
fn kiran_scheduler_run(s: *KiranScheduler, world: *KiranWorld, err: *KiranError): Result

# How many systems there are.
fn kiran_scheduler_count(s: *KiranScheduler): i64

# The name of the one that runs as number i, the first one 0. 0 when there is none, or no memory to put them in order.
# For a system that asks, while they run, this is their order in this step, with those behind it that were added since.
fn kiran_scheduler_name(s: *KiranScheduler, i): cstring
```

## states

What a game is at, and how it gets from one to the next: the menu, playing, a pause.

```cyrius
var menu = kiran_states_add(states, &main_menu, &err)?;        # a type that says what it does (KiranState)
var pause = kiran_states_add_named(states, "pause", &err)?;    # one that does nothing
...
kiran_states_go(states, pause, &err)?;                         # from anywhere in a step
kiran_states_apply(states, world, &err)?;                      # between two steps it happens
kiran_states_update(states, world, &err)?;
```

The states are kept beside the world and not in it: they get it to work on.

```cyrius
# What a type says to be a state of a game. All but the name may be left out.
trait KiranState {
    # Its name.
    fn state_name(self): cstring;
    # The game comes to it. `err` is never 0, here and below.
    fn state_enter(self, world: *KiranWorld, err: *KiranError): Result { return Ok(0); }
    # The game leaves it.
    fn state_exit(self, world: *KiranWorld, err: *KiranError): Result { return Ok(0); }
    # A step while the game is at it.
    fn state_update(self, world: *KiranWorld, err: *KiranError): Result { return Ok(0); }
}

# A state with a name and nothing to do.
struct KiranNamedState { name: cstring; }

# A state that was added: the game's own, or `own` for one that only has a name. The copy of that lies behind it.
struct KiranStated { it: dyn KiranState; own: KiranNamedState; }

# The states: `list` is a vec of the KiranStated. The game is at number `current`, and is to go to `next`, or to -1 when
# it stays.
struct KiranStates { list; current; next; }

# Begins without any. The first one that is added is the one that the game is at. Returns 1, or 0 when there is no
# memory.
fn kiran_states_init(m: *KiranStates): i64

# Gives the memory back. The states themselves are the game's.
fn kiran_states_drop(m: *KiranStates): i64

# Adds a state: `kiran_states_add(states, &main_menu, &err)`. It stays the game's, and has to stay where it is for as
# long as the states are used. `Ok` with its number, or `Err` without memory. The first one is what the game is at
# from then on, without a state_enter.
fn kiran_states_add(m: *KiranStates, state: dyn KiranState, err: *KiranError): Result

# Adds one that only has a name, of which a copy is kept. Otherwise like kiran_states_add.
fn kiran_states_add_named(m: *KiranStates, name: cstring, err: *KiranError): Result

# The game is to go to the state of this number, once kiran_states_apply is called. What was asked for last counts, and
# the state that it is at already is left and entered again. `Err` for a number that no state has, and nothing changes.
fn kiran_states_go(m: *KiranStates, state, err: *KiranError): Result

# Goes where kiran_states_go was told to, if it was: the state that the game is at is left, and then the other one
# entered. `Err` when one of them fails, with its name in front: `menu: out of memory`. The game goes there all the
# same, and of two failures the first is told. Who asks for another state while this happens gets it with the next
# call.
fn kiran_states_apply(m: *KiranStates, world: *KiranWorld, err: *KiranError): Result

# A step of the state that the game is at. `Err` when that fails, with its name in front.
fn kiran_states_update(m: *KiranStates, world: *KiranWorld, err: *KiranError): Result

# The name of the state that the game is at, or 0 when there are none.
fn kiran_states_name(m: *KiranStates): cstring

# Its number.
fn kiran_states_current(m: *KiranStates): i64

# How many states there are.
fn kiran_states_count(m: *KiranStates): i64
```

## archetypes

Another place for components, where those who have the same types stand together.

```cyrius
kiran_bundle_with(b, &place, &err)?;
kiran_bundle_with(b, &speed, &err)?;
kiran_archetypes_set(birds, bird, b, &err)?;          # all that it has, at once
var p: *Place = kiran_archetypes_get<Place>(birds, bird);
```

```cyrius
var q: KiranArchetypeQuery;
kiran_archetype_query<Place>(birds, &q);
kiran_archetype_query_with<Speed>(&q);
while (kiran_archetype_query_next(&q) == 1) {
    var its: *Speed = kiran_archetype_query_get<Speed>(&q);
}
```

All with one set of types are an archetype: a table with a row for each of them and a column for each type. The values
of a column lie one behind the other, so going through many of them is quick, and a query looks only at the tables
that have its types. In return an entity has to be taken out and put in as a whole.

A game that wants this has it beside the components of its world. The two know nothing of each other: who is
despawned there has to be removed here as well.

The address of a value is good until its entity is set again or removed, or anybody else is taken out of the same
table: the last row then moves into the gap.

```cyrius
# `list` is a vec of the KiranArchetype in the order in which they were first needed, and `by_types` finds one by what
# _kiran_archetype_key makes of its types. `kinds` has a store without values for each type that ever came, so that
# two of one name are noticed, and `places` where each entity is, by its slot.
struct KiranArchetypes { list; by_types; kinds: KiranStores; places: KiranStore; }

# One table: `columns` are its types, with the values by their row, and `who` has the entity of each row. `same` is
# another table with the same key, or 0.
struct KiranArchetype { same; who: KiranStore; columns: KiranStores; }

# Where an entity is.
struct KiranPlace { entity; archetype; row; }

# Begins without anybody. Returns 1, or 0 when there is no memory.
fn kiran_archetypes_init(a: *KiranArchetypes): i64

# Gives everything back, and what the values own.
fn kiran_archetypes_drop(a: *KiranArchetypes): i64

# Puts the entity in with all that is in the bundle, in place of what it had here, and leaves the bundle empty. Of two
# of one type the later one counts. An entity that gets values of the same types again keeps its row. One that had the
# same slot in the world before it is gone from there, and is taken out here. `Err` without memory, or when two types
# have the same name: then nothing has changed, and the bundle keeps what it has.
fn kiran_archetypes_set(a: *KiranArchetypes, entity, b: *KiranBundle, err: *KiranError): Result

# Takes the entity out, with all that it has here. Returns whether it was there.
fn kiran_archetypes_remove(a: *KiranArchetypes, entity): i64

# The entity's value of this type, to read or to change, or 0: when it has none here, or isn't here.
fn kiran_archetypes_get<T: KiranComponent>(a: *KiranArchetypes, entity): *T

# Whether the entity is here.
fn kiran_archetypes_has(a: *KiranArchetypes, entity): i64

# How many entities are here.
fn kiran_archetypes_entities(a: *KiranArchetypes): i64

# How many tables there are. One stays when its last entity leaves.
fn kiran_archetypes_count(a: *KiranArchetypes): i64

# How many entities are in table number i, the first one 0.
fn kiran_archetype_size(a: *KiranArchetypes, i): i64

# How many types table number i has.
fn kiran_archetype_types(a: *KiranArchetypes, i): i64

# Whether this type is one of them.
fn kiran_archetype_contains<T: KiranComponent>(a: *KiranArchetypes, i): i64

# Where a query is: at `entity`, which is in row `row` of `table`. That is number `number`, -1 before the first one
# and -2 at the end. `who` is the address of the row's entity. `names` and `sizes` are the query's types, `many` of
# them, and for each `columns` has its store in this table, `strides` how far apart its values are, and `values` the
# address of the one in this row. Blocks don't move, so going on is adding up.
struct KiranArchetypeQuery {
    entity; archetypes; table; number; row; who; many;
    names: i64[KIRAN_QUERY_TYPES]; sizes: i64[KIRAN_QUERY_TYPES]; columns: i64[KIRAN_QUERY_TYPES];
    strides: i64[KIRAN_QUERY_TYPES]; values: i64[KIRAN_QUERY_TYPES];
}

# Begins a query for everybody who has an A.
fn kiran_archetype_query<A: KiranComponent>(a: *KiranArchetypes, q: *KiranArchetypeQuery): i64

# Before it goes on for the first time: only who has a B as well. Returns 1, or 0 past KIRAN_QUERY_TYPES of them; then
# the query finds nobody.
fn kiran_archetype_query_with<B: KiranComponent>(q: *KiranArchetypeQuery): i64

# Goes on to the next one. Returns 1 with them in `q.entity`, or 0 at the end.
fn kiran_archetype_query_next(q: *KiranArchetypeQuery): i64

# The value of this type of whom the query is at, or 0: when the query isn't about it, or when they were removed.
fn kiran_archetype_query_get<T: KiranComponent>(q: *KiranArchetypeQuery): *T
```

## floats

Lists of f32s that lie one behind the other, and points as one list for each axis. What is done to all of
them goes by whole blocks, with the language's f32v_add and f32v_mul.

```cyrius
kiran_points3_push(birds, 1.0, 2.0, 3.0, &err)?;
kiran_points3_translate(birds, 0.0, 0.5, 0.0);        # all of them at once
var y = kiran_floats_at(kiran_points_axis(birds, 1), 7);          # one of them, to read or to change
```

Each number is rounded once by what is done to it, and is the same on every target. Only the bits of a NaN are the
processor's own, except in a sum or a product of two lists.

```cyrius
# A list: `len` f32s at `at`, with room for `room`. To read `v.at[i]` is good for i from 0 to below `len`, until the
# list grows. All bits 0 is an empty list.
struct KiranFloats { at: *f32; len; room; }

# Begins empty. It takes no memory before the first number.
fn kiran_floats_init(v: *KiranFloats): i64

# Gives the memory back. The list is empty then, and can be used again.
fn kiran_floats_drop(v: *KiranFloats): i64

# Makes room for `room` numbers in all, so that adding up to there needs no memory. Returns 1, or 0 without memory.
fn kiran_floats_reserve(v: *KiranFloats, room): i64

# Adds a number at the end. Returns 1, or 0 without memory; then the list is as it was.
fn kiran_floats_push(v: *KiranFloats, x: f32): i64

# Makes it `len` numbers long, at least 0: what is too much goes, and what is missing is `x`. Returns 1, or 0 without
# memory; then the list is as it was.
fn kiran_floats_resize(v: *KiranFloats, len, x: f32): i64

# The address of number i, the first one 0, to read or to change, or 0 when there is none. Those behind it follow.
fn kiran_floats_at(v: *KiranFloats, i): *f32

# How many there are.
fn kiran_floats_count(v: *KiranFloats): i64

# Takes them all out. The memory stays for the next ones.
fn kiran_floats_clear(v: *KiranFloats): i64

# Puts f(x) in the place of each x, for the address of a `fn f(x: f32): f32`. For a sum or a product with one number see
# kiran_floats_shift and kiran_floats_scale, which are much quicker.
fn kiran_floats_apply(v: *KiranFloats, f): i64

# Adds number i of the other list to number i of this one, for as many as both have.
fn kiran_floats_add(v: *KiranFloats, other: *KiranFloats): i64

# Adds x to each.
fn kiran_floats_shift(v: *KiranFloats, x: f32): i64

# Multiplies each by x.
fn kiran_floats_scale(v: *KiranFloats, x: f32): i64

# The f32 nearest to the sum of them all, whatever order they are in (ADR 008).
fn kiran_floats_sum(v: *KiranFloats): f32

# The f32 nearest to the sum of the products of number i here and number i there, for as many as both have.
fn kiran_floats_dot(v: *KiranFloats, other: *KiranFloats): f32

# Points in the plane.
struct KiranPoints2 { x: KiranFloats; y: KiranFloats; }

# Points in space.
struct KiranPoints3 { x: KiranFloats; y: KiranFloats; z: KiranFloats; }

# The list for axis k of points, 0 for x, 1 for y and 2 for z, which only points in space have.
fn kiran_points_axis(p, k): *KiranFloats

# Begins without any.
fn kiran_points2_init(p: *KiranPoints2): i64

# Gives the memory back.
fn kiran_points2_drop(p: *KiranPoints2): i64

# Adds a point. `Ok` with its number, or `Err` without memory.
fn kiran_points2_push(p: *KiranPoints2, x: f32, y: f32, err: *KiranError): Result

# Copies the x and y of point i to `out`. Returns 1, or 0 when there is none.
fn kiran_points2_get(p: *KiranPoints2, i, out: *f32): i64

# How many there are.
fn kiran_points2_count(p: *KiranPoints2): i64

# Moves them all.
fn kiran_points2_translate(p: *KiranPoints2, dx: f32, dy: f32): i64

# Multiplies all their coordinates.
fn kiran_points2_scale(p: *KiranPoints2, factor: f32): i64

# Takes them all out.
fn kiran_points2_clear(p: *KiranPoints2): i64

# Begins without any.
fn kiran_points3_init(p: *KiranPoints3): i64

# Gives the memory back.
fn kiran_points3_drop(p: *KiranPoints3): i64

# Adds a point. `Ok` with its number, or `Err` without memory.
fn kiran_points3_push(p: *KiranPoints3, x: f32, y: f32, z: f32, err: *KiranError): Result

# Copies the x, y and z of point i to `out`. Returns 1, or 0 when there is none.
fn kiran_points3_get(p: *KiranPoints3, i, out: *f32): i64

# How many there are.
fn kiran_points3_count(p: *KiranPoints3): i64

# Moves them all.
fn kiran_points3_translate(p: *KiranPoints3, dx: f32, dy: f32, dz: f32): i64

# Moves each by its own way, number i of the three lists, for as many as these have.
fn kiran_points3_add(p: *KiranPoints3, x: *KiranFloats, y: *KiranFloats, z: *KiranFloats): i64

# Takes them all out.
fn kiran_points3_clear(p: *KiranPoints3): i64
```

## pool

Objects that are used again: whoever needs one gets one that somebody else has given back, with all that it
keeps, such as lists that have grown already.

```cyrius
kiran_pool_init<Spark>(pool, &spark_make, &spark_drop);
var s: *Spark = kiran_pool_acquire<Spark>(pool);      # 0 without memory
...
kiran_pool_release(pool, s);
```

An object comes back as it was given back, and not as new. For plain memory there is no need of this: fl_alloc and
fl_free of the stdlib use theirs again as well. And for memory that lives for one frame there is the stdlib's arena:
arena_new(bytes) once, arena_alloc(arena, bytes) in a frame, and arena_reset(arena) before the next one.

```cyrius
# The objects: `free` is a vec of those that nobody has, or 0 before there was any; the last one to come back is the
# first to go. `size` is the type's, `make` and `drop` the addresses of what is called for a new one and for one that
# goes for good. To read: `in_use` is how many somebody has, `peak` the most that ever were, and `made` how many were
# made.
struct KiranPool { free; size; make; drop; in_use; peak; made; }

# What stands in front of each object: whose it is, by the pool's `free`, which stays where it is when the pool itself
# moves into a world; and whether somebody has it.
struct KiranPooled { whose; taken; }

# Begins without any, for objects of this type. `make` is the address of a `fn spark_make(s: *Spark): i64` that fills in
# a new one, whose bytes are all 0, and returns 1, or 0 when it can't; for 0 a new one stays all 0. `drop` is that of a
# `fn spark_drop(s: *Spark): i64` that gives back what one owns, or 0.
fn kiran_pool_init<T>(p: *KiranPool, make, drop): i64

# Gives back those that nobody has, and the pool's own memory. Whoever still has one has to release it before.
fn kiran_pool_drop(p: *KiranPool): i64

# One of the objects: the last one that was given back, or a new one if there is none. 0 without memory, or when `make`
# can't.
fn kiran_pool_acquire<T>(p: *KiranPool): *T

# Gives an object back for others. Returns 1, or 0 when it isn't one that somebody has from this pool; so giving one
# back twice does no harm.
fn kiran_pool_release(p: *KiranPool, one): i64

# How many there are that nobody has.
fn kiran_pool_available(p: *KiranPool): i64

# Makes new ones until there are `count` that nobody has. Returns 1, or 0 when there was no memory for all of them.
fn kiran_pool_warm(p: *KiranPool, count): i64

# Gives some of those back for good that nobody has, until there are `most`.
fn kiran_pool_shrink(p: *KiranPool, most): i64
```

## jobs

Work that is spread over the processor's cores: threads that wait for something to do.

```cyrius
kiran_jobs_init(jobs, kiran_cores() - 1);             # once
...
kiran_jobs_scope(jobs, 100, &turn_some, birds, &err)?;     # turn_some(birds, i, err) for i from 0 to 99
```

A scope is over when all of its jobs are, and the caller works on them as well. What comes out of it is the same for
any number of threads, as long as no job touches what another one writes. While jobs run,

  - all may read the world, by kiran_get, kiran_resource, kiran_query and their like,
  - each may change values whose address it has, if nobody else reads or changes them,
  - nobody may give or take anything: no kiran_set, kiran_spawn, kiran_publish and so on. Each job can have a
```cyrius
KiranCommands of its own for that, which are applied one after another when the scope is over.
```

```cyrius
# A pool. Its `hub`, which its threads share, stays where it is when the pool itself moves into a world.
struct KiranJobs { hub; }

# `first` to `last` are the KiranJob that nobody has begun, guarded by `lock`. `bell` is a channel on which a thread
# without work waits; there is room on it for one ring for each thread. `threads` is a vec of their handles, `ids` one
# of the numbers that the system gives them.
struct KiranJobsHub { lock; bell; first; last; threads; ids; }

# A job that waits: run(with, err).
struct KiranJob { next; run; with; }

# The jobs of one kiran_jobs_scope: run(with, i, err) for each i below `many`. `next` is the next one to begin, `done`
# how many are over, and the last one rings `bell`. `users` is how many still look at this: the caller, and those who
# were asked to help. Of the failures the one with the smallest i counts: `failed_at`, or -1, and what it said.
struct KiranJobScope { next; done; many; run; with; bell; users; failed_at; failed; why: KiranError; }

# How many cores this program may run on, at least 1. On a system that kiran can't ask it is 2.
fn kiran_cores(): i64

# What number a thread of the pool has, and what it shares with the others.
struct KiranJobsPlace { hub; at; }

# Begins with so many threads, at least 1; kiran_cores() - 1 leaves a core to the caller, who works as well. If the
# system gives fewer, the pool goes on with those, and without any the jobs run where they are asked for: see
# kiran_jobs_threads. Returns 1, or 0 when there is no memory. (The lock's 8 bytes are the program's for good.)
fn kiran_jobs_init(p: *KiranJobs, threads): i64

# Ends the pool: what was submitted is still done, and then its threads end. Returns 1, or 0 when a job of its own
# asks for this: it can't wait for itself, and nothing happens.
fn kiran_jobs_drop(p: *KiranJobs): i64

# How many threads there are, without the caller's.
fn kiran_jobs_threads(p: *KiranJobs): i64

# Lets `run` be done some time, by one of the threads: a `fn run(with, err: *KiranError): i64`, which returns 0 when
# all went well, or else the code that it has put there. Nobody waits for it, and a failure is told in the log.
# Without threads or memory it is done at once, before this returns.
fn kiran_jobs_submit(p: *KiranJobs, run, with): i64

# What a thread is asked to do to help with a scope: `with` is that and the pool's lock.
struct KiranJobHelp { scope; lock; }

# Does run(with, i, err) for each i from 0 to below `many`, by all threads that are free and the caller, and returns
# when all are over. `run` is a `fn run(with, i, err: *KiranError): i64`, which returns 0 when all went well, or else
# the code that it has put there; `err` is never 0. A job may have a scope of its own on the same pool.
#
# When some fail the others are still done, and of the failures the one with the smallest i is told: `job 3: there is
# no such entity: 7v0`. `Ok` with `many` otherwise. Without threads or memory the caller does them all.
fn kiran_jobs_scope(p: *KiranJobs, many, run, with, err: *KiranError): Result
```

## hierarchy

Entities that hang on others: a sword on a hand, the hand on a figure.

```cyrius
kiran_set_parent(world, sword, hand, &err)?;          # it goes where the hand goes
kiran_despawn_tree(world, figure, &err)?;             # with all that hangs on it
```

Each entity has one parent at most, in its KiranParent, and a parent has the list of its children. The functions
here keep the two in step. Who writes a KiranParent by hand is moved along by kiran_propagate_transforms all the
same, but is on no list, and kiran_despawn_tree doesn't find it.

```cyrius
# On whom an entity hangs. The parent may be gone; then it hangs on nobody.
struct KiranParent { entity; }

# Who hangs on an entity: a vec of their ids, in the order in which they came. One of them counts only if it names
# this entity as its parent.
struct KiranChildren { list; }

# Lets `child` hang on `parent`, as the last one on its list, and no longer on whom it did before. `Ok` with the
# child; `Err` when one of the two isn't there, when the child would hang on itself, straight or by way of others, or
# without memory. Then nothing has changed.
fn kiran_set_parent(w: *KiranWorld, child, parent, err: *KiranError): Result

# Lets `child` hang on nobody, and takes it off the list of its parent, where the others keep their order. Returns
# whether it hung on somebody.
fn kiran_remove_parent(w: *KiranWorld, child): i64

# Takes an entity out of the world with all that hangs on it, and off the list of its parent. kiran_despawn knows
# nothing of all this, and leaves the children with a parent that is gone. `Ok` with how many went, or `Err` when the
# entity isn't there. It needs no memory.
fn kiran_despawn_tree(w: *KiranWorld, entity, err: *KiranError): Result
```

## turn

A turn as somebody writes it, around an axis by so many degrees, and as the quaternion of a
KiranTransform.

```cyrius
var q: HQuatf;
kiran_turn_set(&q, 0.0, 0.0, 1.0, 60.0);             # as in a scene: turn = [0, 0, 1, 60]
kiran_transform_turn(&t, &q);
```

Looking from the axis's end toward its beginning, it goes round against the clock. The axis may have any length.

```cyrius
# The turn around the axis (x, y, z) by so many degrees. Returns 1, or 0 when that is no turn: without an axis, or
# when a number is none or has no end. Then `q` is not turned at all.
fn kiran_turn_set(q: *HQuatf, x: f64, y: f64, z: f64, degrees: f64): i64

# The other way round: the axis, of length 1, and the degrees from 0 to 360 of the quaternion q, into the 4 f64s at
# `out`. They have as few digits as say the same turn, 60 and not 59.99999987. Returns 0 when q isn't turned, or is no
# turn.
#
# kiran_turn_set makes q of them again, to the last bit, if q can come from there. One that is a little longer or
# shorter than 1, as a program's own sums make them, comes back with length 1.
fn kiran_turn_get(q: *HQuatf, out: *f64): i64

# Turns q further by the turn `by`, about the axes of whoever sees it, and not its own. The result has length 1, however
# long the two are, so that many turns one after the other don't add up to something else. Returns 0, and q stays, when
# one of them is no turn.
fn kiran_turn_further(q: *HQuatf, by: *HQuatf): i64
```

## transform

Where an entity is, how it is turned and how large, and where that puts it once it hangs on others.

```cyrius
var t: KiranTransform;
kiran_transform_init(&t);
kiran_transform_move(&t, 1.0, 2.0, 3.0);
kiran_set(world, sword, &t, &err)?;
...
kiran_propagate_transforms(world, &err)?;             # once in a frame, when all have moved
var g: *KiranGlobalTransform = kiran_get<KiranGlobalTransform>(world, sword);
```

Every element of a matrix is the f32 nearest to the exact one, also at the end of a long chain (C17, C42). It is
worked out in f64s, with a bound for how far off they can be. Where that can't tell which f32 is the nearest, it is
done once more with 159 bits, which happens once in millions, or where parts cancel out. That holds as long as the
sizes along a way don't multiply to less than 1e-270 or more than 1e270.

```cyrius
# Where, how turned and how large, seen from the parent. The turn is a quaternion of length 1; one of another length
# is taken as it is, by the same formula.
struct KiranTransform { position: HVec3f; rotation: HQuatf; scale: HVec3f; }

# The same as a matrix, seen from the world: what kiran_propagate_transforms makes of it and of the parents.
struct KiranGlobalTransform { matrix: HMat4f; }

# In the middle, not turned, and as large as it is.
fn kiran_transform_init(t: *KiranTransform): i64

# Puts it there. The rest stays.
fn kiran_transform_move(t: *KiranTransform, x: f32, y: f32, z: f32): i64

# Turns it so, by a quaternion such as hisab's glam_quatf_from_axis_angle makes. The rest stays.
fn kiran_transform_turn(t: *KiranTransform, q: *HQuatf): i64

# Makes it so large along each axis. The rest stays.
fn kiran_transform_size(t: *KiranTransform, x: f32, y: f32, z: f32): i64

# The matrix of an entity that isn't moved at all.
fn kiran_global_transform_init(g: *KiranGlobalTransform): i64

# The matrix of a transform, first its size, then its turn, then its place: each element the f32 nearest to the exact
# one. It doesn't look at any parent.
fn kiran_transform_matrix(t: *KiranTransform, out: *HMat4f): i64

# What is remembered of an entity: in which round it was looked at, what came out (a _KIRAN_SPOT_*), the slot of its
# parent or -1, and the slot below it on the way that was gone up. `g` is its matrix as seen from the world, and `e`
# and `n` how far off that can be, see _kiran_spot_product.
#
# Who hasn't moved, and hangs on nobody who has, keeps its matrix. So it is remembered what that was made from: `made`
# is the round in which it was, or 0 when it has none, `on` the slot of the one above it and `of` the `made` of that,
# or 0 for nobody, and `own` the bits of its own transform, with `has` 1, or 0 when it had none. `wide` is 1 when it
# needed the 159 bits, and `m` is the finished matrix, as somebody else may write into the KiranGlobalTransform.
struct KiranSpot {
    round; state; up; below; made; on; of; has; wide; own: i64[5]; m: i64[8]; g: f64[12]; e: f64[12]; n: f64[3];
}

# The same in 159 bits, for those that need it.
struct KiranSpotWide { round; below; g: f64[36]; }

# How often that was done in this world, and how many entities needed the 159 bits the last time.
struct KiranSpotRound { round; exact; }

enum KiranSpotState {
    # On the way that is being gone up.
    _KIRAN_SPOT_PATH = 0;
    # Neither it nor anybody above has a transform.
    _KIRAN_SPOT_NONE = 1;
    # It has a matrix.
    _KIRAN_SPOT_DONE = 2;
    # It hangs on a circle, or is on one.
    _KIRAN_SPOT_CIRCLE = 3;
}

# What a round works with: the stores of the types, the first two 0 when nobody has one.
struct KiranSpots { world; round; transforms; parents; placed; wides; globals; many; exact; }

# Gives a KiranGlobalTransform to everybody who has a KiranTransform, or hangs on somebody who does: the matrix of its
# own transform behind those of all parents, each element the f32 nearest to the exact one. Without a transform of its
# own an entity has its parent's. Who hangs on somebody that is gone hangs on nobody. In a circle there is nobody to
# begin from, so whoever is on one or hangs on it keeps what it has. Once in a frame, after everything has moved. Who
# hasn't moved since the last time, and hangs on nobody who has, costs little.
#
# `Ok` with how many have one, or `Err` without memory; then some have the new one and some what they had.
fn kiran_propagate_transforms(w: *KiranWorld, err: *KiranError): Result
```

## parts

What an entity can have besides its place: a name, tags, a light, a note, and how its surface looks.

```cyrius
var tags: KiranTags;
if (kiran_tags_init(&tags) == 1 && kiran_tags_add(&tags, str_from("enemy")) == 1) {
    kiran_set(world, goblin, &tags, &err)?;
}
```

The texts in them are their own, copied into memory of fl_allocator(), and go with them. So a text is never put in
by hand: the functions here take one and copy it.

```cyrius
# What an entity is called. Several may have the same name.
struct KiranName { text: Str; }

# What is written below an entity's entry in a CYML scene: a description, what a figure says. It is not in 1.1.0.
struct KiranNote { text: Str; }

# Words by which a game finds its entities again. `list` is a vec of Strs.
struct KiranTags { list; }

# What kind of light somebody has. Append-only.
enum KiranLightKind {
    # It shines all around from where the entity is, and gets weaker with the distance, as a bulb does.
    KIRAN_LIGHT_LAMP = 0;
    # It shines on everything evenly, from far away.
    KIRAN_LIGHT_SUN = 1;
    # It shines from where the entity is into one direction.
    KIRAN_LIGHT_SPOT = 2;
}

# An entity that shines. `intensity` is how brightly, `of` what it is, and `color` how much red, green and blue it
# has. A sun and a spotlight shine to where the entity looks, along its -z. A lamp and a spotlight reach
# `max_distance` metres, or without an end for 0, and a spotlight has a cone of `angle` degrees from one side to the
# other. What stands in its way throws a `shadow`, if a lamp or a spotlight is to have that: it costs time in each
# frame. The first sun has shadows without being asked.
struct KiranLight {
    intensity: f32; of: KiranLightKind; color: f32[3]; max_distance: f32; angle: f32; shadow: bool;
}

# A white lamp, this bright, without shadows.
fn kiran_light_init(l: *KiranLight, intensity: f32): i64

# Names it `text`. Returns 1, or 0 without memory.
fn kiran_name_init(n: *KiranName, text: Str): i64

# Gives the memory back, of a name that no world has taken.
fn kiran_name_drop(n: *KiranName): i64

# Notes `text`. Returns 1, or 0 without memory.
fn kiran_note_init(n: *KiranNote, text: Str): i64

# Gives the memory back, of a note that no world has taken.
fn kiran_note_drop(n: *KiranNote): i64

# Begins without a tag. Returns 1, or 0 without memory.
fn kiran_tags_init(t: *KiranTags): i64

# Gives the memory back, of tags that no world has taken.
fn kiran_tags_drop(t: *KiranTags): i64

# Adds a tag behind the others. Returns 1, or 0 without memory. Whether it is there already is for kiran_tags_has.
fn kiran_tags_add(t: *KiranTags, tag: Str): i64

# Whether it has this tag.
fn kiran_tags_has(t: *KiranTags, tag: Str): i64

# Makes `m` the same as `from`, with a texture path of its own: for a material from a scene, from JSON or put together
# by hand, before a world takes it. Returns 1, or 0 without memory.
fn kiran_material_copy(m: *KiranMaterial, from: *KiranMaterial): i64

# Gives the memory back, of such a copy that no world has taken.
fn kiran_material_drop(m: *KiranMaterial): i64
```

## scene_check

The mistakes in a scene that loads: a template that isn't there, a light below 0, a shape that
nobody knows. Putting it into a world passes over them, so whoever makes scenes asks here first.

```cyrius
# What is being looked at. `out` is the vec of the mistakes, `d` whose they are, and `prefab` whether that is one.
struct KiranSceneCheck { a; out; d: *KiranEntityDef; prefab; bad; }

# Lists the mistakes of a scene that kiran_scene_spawn passes over: `entity 'table/lamp': there is no such prefab:
# lmap`. `Ok` with a vec of Strs in the memory of `a`, which is empty when there are none, or `Err` without memory.
# They stand in the order of the file, those of the scene itself and of the prefabs first. Of words that kiran doesn't
# know there are 100 at the most: `entity 'lamp': there is no such word: positoin (position?)`. One that begins with an
# underscore is somebody's own, and no mistake.
fn kiran_scene_check(s: *KiranSceneDef, a, err: *KiranError): Result

# Lists which files of a scene aren't there, seen from the working directory, or begin as no such file does, as
# kiran_scene_check does for what is wrong in the scene itself: `entity 'door': there is no such sound: sounds/dor.wav`,
# `entity 'guard': this is no model: notes.glb`. It looks for models, pictures, sounds, films and scripts, and reads
# only the first bytes: whether the rest of a file is right shows when it is loaded.
fn kiran_scene_check_files(s: *KiranSceneDef, a, err: *KiranError): Result
```

## origin

What an entity from a scene remembers of its entry there: whose it is, what it is called in the file,
its prefab, and the sound, the body, the words and the place that it has there. By that a changed scene finds its
entities again (scene_update.cyr), and a saved one keeps its ids, its digits and its prefabs (scene_save.cyr).

```cyrius
# `root` is the entity at the top of its tree in the scene, or itself, and leads there even when those in between are
# gone. `parent` is whom it hangs on in the scene; the game may have hung it elsewhere since. `index` says where it
# stands among the others, and `group` is the first entity of all that were spawned together. `called` is its id in
# the file, and `id` is 1, or else its name. `sound`, `physics` and the `words` are copies, or 0. `position`, `turn`
# and `size` are where the file or its prefab puts it, how turned and how large, and `placed`, `turned` and `sized`
# whether they give a place, a turn and a size. `own` is what its entry says in words of somebody's own, or 0.
#
# `prefab` is the id of the prefab that it was made of, or 0. `said` has what its entry says itself, a bit for each
# _KIRAN_SAID_* and, from _KIRAN_SAID_WORDS on, for each of the words; the rest is the prefab's, or nobody's. `own_tags`
# is how many tags the entry has, which are its first ones.
#
# When whoever does something with one of these parts has failed (kiran_scene_handle), `missed` has a bit for it, by its
# KIRAN_SCENE_*, and the part is still the one before. `late` is how a body should have been moved, see KiranSpawned.
struct KiranSceneOrigin {
    root; parent; index; group;
    called: Str; id;
    sound: *KiranSoundDef; physics: *KiranPhysicsDef; words: i64[_KIRAN_SCENE_WORDS];
    position: f64[3]; placed; turn: f64[4]; turned; size: f32[3]; sized;
    missed; late; own: Str;
    prefab: Str; said; own_tags;
}
```

## spawn

A scene, put into a world: each of its entities becomes one there, hanging on whom the file says.

```cyrius
var t, scene = kiran_scene_load_file("levels/one.cyml", &err);
...
kiran_scene_spawn(world, scene, KIRAN_ENTITY_NONE, 0, &err)?;
kiran_scene_free(scene);
```

An entity gets a KiranName and a KiranTransform, and a KiranLight, KiranTags, a KiranMaterial and a KiranNote when
it or its prefab has one. What a prefab says is a default: it counts for what the entity itself doesn't say. Of tags
both count, the entity's first. A place in the file is seen from the entity that this one hangs on, as in a
KiranTransform.

Sounds, bodies, rooms and the like are for the libraries that make sounds and move bodies, and the core does without
them. Each tells the world what to do with its own, by kiran_scene_handle; until then they are passed over.

```cyrius
# An entity whose sound, body or word (words.cyr) the scene has just given, changed or taken away. `def` is what the
# scene says of it, with `def.sound`, `def.physics` and `def.words`, which are 0 when it has none any more. `position`
# is where it is, seen from whom it hangs on, and `turn` an axis and degrees when `turned` is 1: from its prefab if it
# doesn't say so itself, and as the f64s that the file means. `placed` is 1 when the file says where that is. A body
# begins there, and not where the f32s of the KiranTransform are (C5).
#
# `before` is the *KiranSoundDef, *KiranPhysicsDef or *KiranWordDef that the scene gave it earlier, or 0. `moved` is 1
# for a body that is still the same, when the scene has it in another place now, turned otherwise or of another size,
# or somebody whom it hangs on; and 3 when one of them is turned otherwise. `size` is how large the scene has it, 1
# for as it is. When an entity goes because the scene has it no more, `def` says no more than its name, and it is
# still there. `scene` is what the scene is called, or 0 then. `ways` is where bodies keep how those above them are seen
# from the world, see KiranSpawnWays, or 0.
struct KiranSpawned {
    entity; def: *KiranEntityDef;
    position: f64[3]; placed; turn: f64[4]; turned; size: f32[3];
    before; moved; scene: Str; ways: *KiranSpawnWays;
}

# How entities are seen from the world that others of the scene hang on, for as long as it is being spawned or brought
# in line, when nobody moves: a level can have a chain of thousands, and the way up to its top would be gone for each
# of them. Whoever wants to know keeps it here (physics_scene.cyr). `by_entity` finds them by _kiran_key, or is 0 as
# long as there are none, and `last` is the block that was added last.
struct KiranSpawnWays { by_entity; last: *KiranSpawnWay; }

# What such a block begins with: the one that was added before it, whose it is, and one of those who hang on that,
# while they wait for it.
struct KiranSpawnWay { before: *KiranSpawnWay; entity; below: *KiranSpawnWay; }

# An entity that is saved. `def` is its entry, with all that the core knows of it. What is put into that comes from
# the memory of `al`.
struct KiranSaved { entity; def: *KiranEntityDef; al; }

# Who does something with a sound or a body, by KIRAN_SCENE_*: a function, or 0; and who says what it is by now. It is
# a resource of the world.
struct KiranSceneHandlers { call: i64[_KIRAN_SCENE_PARTS]; save: i64[_KIRAN_SCENE_PARTS]; }

# Lets `call` do what there is to do for each entity of a scene that has this part, a KIRAN_SCENE_*, and later when
# the scene changes it (kiran_scene_update). It is a function `fn(world: *KiranWorld, one: *KiranSpawned, err:
# *KiranError)`, called once everything else is on the entity, which it may give more but has to leave where it is. It
# returns 0, or the code that it has put into `err`, and then nothing of the scene is spawned. 0 for `call` ends it.
fn kiran_scene_handle(w: *KiranWorld, part, call, err: *KiranError): Result

# Lets `call` say what this part of an entity is by now, a KIRAN_SCENE_*, whenever one is saved. It is a function
# `fn(world: *KiranWorld, one: *KiranSaved, err: *KiranError)` that puts it into `one.def`, where there is what its
# scene gave it, or 0. It returns 0, or the code that it has put into `err`, and then nothing is saved. 0 for `call`
# ends it: what its scene gave it is saved.
fn kiran_scene_handle_saving(w: *KiranWorld, part, call, err: *KiranError): Result

# All that a scene gives an entity, before it has it. `has` says which of them there are, and `stores` where each
# goes. Making them and finding room can fail; then giving them can't.
struct KiranParts {
    name: KiranName; place: KiranTransform; origin: KiranSceneOrigin; light: KiranLight; tags: KiranTags;
    material: KiranMaterial; note: KiranNote;
    has: i64[_KIRAN_PARTS]; stores: i64[_KIRAN_PARTS];
}

# Puts all entities of a scene into the world: each one before those that hang on it, and those in the order of the
# file. Those that hang on nobody in the scene hang on `parent`, or on nobody for KIRAN_ENTITY_NONE. The scene isn't
# changed, and isn't needed any more afterwards; it can be spawned as often as one likes.
#
# `Ok` with a vec of those entities, in the memory of `a`, or with 0 for `a` = 0. `Err` when the parent isn't there,
# without memory, or when a handler fails; then nothing of the scene is in the world.
#
# A mistake such as a prefab that isn't there is passed over: kiran_scene_check tells of those.
fn kiran_scene_spawn(w: *KiranWorld, s: *KiranSceneDef, parent, a, err: *KiranError): Result

# Spawns one entity from a prefab of the scene, as an entry of the scene that says no more than `prefab = "..."` would
# be: for what comes while the game goes on, a shot or a barrel. It is called `name`, or as the prefab is for 0, and
# hangs on `parent`, or on nobody for KIRAN_ENTITY_NONE. Afterwards the game puts it where it has to be. It isn't one
# of the scene's own entries: kiran_scene_update leaves it alone.
#
# `Ok` with the entity. `Err` when there is no such prefab, when the parent isn't there, when a handler fails, or
# without memory; then there is no new entity.
fn kiran_scene_spawn_prefab(w: *KiranWorld, s: *KiranSceneDef, prefab: Str, name: Str, parent,
  err: *KiranError): Result
```

## body_spot

Where an entity of a scene is in the world, and how large, from the whole way up of what it hangs on:
for its body, which hangs on nobody. All in 159 bits, and rounded once at the end. How it is turned is worked out in
body_spot_2d.cyr or body_spot_3d.cyr.

```cyrius
# How an entity is seen from the world, in 159 bits: a matrix as in transform.cyr, how large the sums can have been
# that each of its numbers is what is left of, and 1 or -1 for each axis, whether it is mirrored. `rounded` is 1 when
# something in it was: from then on what is next to nothing is nothing.
#
# `area` and `area_most` are the same for what it makes of areas: its column c is the cross of the two other columns
# of the turn and size in `g`. How large the picture's plane is afterwards, and whether it is seen from behind, can't
# be told from `g` when it is stretched far more one way than the other. Of a product only the last column is there.
struct KiranBodySpot {
    g: f64[36]; area: f64[27]; most: f64[12]; area_most: f64[9]; mirrored: f64[3]; rounded;
}

# Somebody on whom others hang, and how it is seen from the world; without what that makes of areas. `before` is the one
# that was added before it, and `below` who hangs on it and waits for it.
struct KiranAbove { before: *KiranAbove; below: *KiranAbove; entity; state; spot: KiranBodySpot; }

# All of those that whoever goes through many entities has come across, for as long as nobody moves, or hangs on
# somebody else. A level can have a chain of thousands, and for each of them the way up to its top would be gone, in
# every step. `by_entity` finds them by _kiran_key, or is 0 as long as there are none, and `last` was added last. It is
# all 0 at first, and _kiran_aboves_free gives its memory back.
struct KiranAboves { by_entity; last: *KiranAbove; }
```

## scene_update

A scene that has changed, brought into a world where an earlier version of it is.

```cyrius
var t, roots = kiran_scene_spawn(world, scene, KIRAN_ENTITY_NONE, a, &err);
...
kiran_scene_update(world, changed, roots, a, &err)?;
```

Entities are found again by their id in the file, or by their name where it has none; of several with one name, in
their order. They stay who they are, whatever the game has hung them on since.

```cyrius
# An entity that came from an earlier version. `called` is what it was called there, or its name if the game made it.
# `up` is on whom it hung in the scene, `first`, `last` and `next` who hung on it, in their order there, and `same`
# the next one with the same name. `ours` is 1 when it is one of those to be updated, and `kept` once the new version
# has it, too. `back` is 1 for one that is kept, but that the game had hung on somebody who goes. `d` is its entry in
# the earlier version, when that is still known, and then `entity` is none for somebody who isn't there any more.
struct KiranOld {
    entity; index; called: Str;
    up: *KiranOld; first: *KiranOld; last: *KiranOld; next: *KiranOld; same: *KiranOld;
    ours; kept; back; d: *KiranEntityDef;
}

# An entry of the new version, and who it is: `old`, or 0 for somebody new. `parts` is what it gets, and `before` what
# it remembered of the earlier version, once that is replaced. `moved` is what the scene has changed of its place, or of
# that of somebody above it (_kiran_origin_moved). `away` is 1 for somebody whom the game has taken out of the world,
# and who stays out of it. `stood` is where somebody with a body was, when `stands` is 1.
struct KiranFit {
    d: *KiranEntityDef; old: *KiranOld; entity; index;
    up: *KiranFit; first: *KiranFit; next: *KiranFit;
    parts: *KiranParts; before: *KiranSceneOrigin; moved; away; stands; stood: KiranTransform;
}

# All that an update works with. It lies in the arena `al`. `olds` is a vec of the KiranOld, and `by_entity` finds
# them by their ids; `fits` is a vec of the KiranFit, each before those below it. `was` is the earlier version, for a
# scene whose file has changed, or 0: then only what the two say differently is touched.
struct KiranUpdate { al; w: *KiranWorld; s: *KiranSceneDef; was: *KiranSceneDef; olds; by_entity; fits; group; }

# Brings the entities of the vec `roots`, which came from an earlier version of the scene, in line with it: who is
# still in it is changed where they are, who is new is spawned, and who isn't in it any more goes, wherever they are
# by now, with all that the game has hung on them. Whoever is to stay is taken off them before. `roots` is what
# kiran_scene_spawn returned, in the memory of `a`, and has afterwards who is at the top now. `Ok` with how many entries
# the scene has.
#
# The scene says where somebody is, and their name, light, tags, surface and note, whatever the game has made of
# those. A turn and a size of the game's own stay as long as the scene has none. A sound and a body are only touched
# when the scene says something else of them than before, and whoever has a body that isn't touched stays where they
# are.
#
# `Err` without memory, and then nothing has changed. `Err` also when a handler fails: all else is done then, the
# other handlers as well. The one that failed is asked again with the next update, also when that is the same scene.
fn kiran_scene_update(w: *KiranWorld, s: *KiranSceneDef, roots, a, err: *KiranError): Result
```

## scene_save

Entities of a world, written as a scene.

```cyrius
var t, text = kiran_scene_save(world, roots, str_from("One"), KIRAN_SCENE_CYML, a, &err);
if (t == Ok) { file_write_atomic("levels/one.cyml", str_data(text), str_len(text)); }
```

Written are the name, the place, the turn and the size of an entity, its light, tags, surface and note, and its
sound and its body: what they are by now, if somebody says so (kiran_scene_handle_saving), and otherwise what its
scene gave it. An entity from a scene keeps its id, and what nobody has changed since has the digits that it had in
the file.

An entity doesn't know the scene that it came from, but for its prefab's name. So what a prefab gave it is written as
its own. Whoever still has that scene hands it over, and then its description and its prefabs are written as well, and
of whoever is made of one only what is different:

```cyrius
var t, text = kiran_scene_save_from(world, level, roots, KIRAN_SCENE_CYML, a, &err);
```

```cyrius
# What is being saved. `marks` has a byte for each slot of the world: 1 for an entity below another one that is
# listed, 2 for one that is saved. `code` is what somebody failed with who says what a sound or a body is, and then
# `err` is written; or 0 when there was no memory. `from` is the scene that they came from, or 0.
struct KiranSaving { w: *KiranWorld; s: *KiranSceneDef; marks; code; err: *KiranError; from: *KiranSceneDef; }

# Makes the record of a scene of the entities of the vec `entities`, and all that hangs on them: what kiran_scene_load
# makes of a file. An editor changes something in it and writes it by kiran_scene_write. `from` is the scene that they
# came from, for its name, its description and its prefabs; kiran_scene_save_from says what it does. For 0 the scene has
# no name.
#
# `Ok` with a *KiranSceneDef, which kiran_scene_free gives back; `Err` without memory. Its texts and lists are partly
# those of the world and of `from`, so it is good for as long as nobody changes either, and it goes before them.
fn kiran_scene_describe(w: *KiranWorld, from: *KiranSceneDef, entities, err: *KiranError): Result

# Writes the entities of the vec `entities`, and all that hangs on them, as a scene called `name`. `Ok` with the text,
# a Str in the memory of `a`; `Err` without memory, or when the format can't say it: TOML only goes
# KIRAN_SCENE_TOML_LEVELS levels deep. It is also `Err` when nobody could load the text again, see kiran_scene_write.
# Who hangs on somebody else of the list is written once, there, and who is gone is left out.
fn kiran_scene_save(w: *KiranWorld, entities, name: Str, format, a, err: *KiranError): Result

# The same for entities that came from the scene `from`, wherever they are by now: with its name, its description, its
# words of somebody's own and all of its prefabs. Whoever is made of one of these is so in the text as well, and says
# only what is different, and what their entry said before. So who changes the prefab changes all of them. Somebody who
# has lost something that their prefab has, such as a light or a tag, is written in full, and without the prefab: a
# scene has no words for that.
fn kiran_scene_save_from(w: *KiranWorld, from: *KiranSceneDef, entities, format, a, err: *KiranError): Result

# What the entry of an entity from a scene says in words of somebody's own, those that begin with an underscore, or 0
# when it has none: as lines of TOML, `_score = 5`. kiran only keeps them, and saves them with the scene.
fn kiran_scene_own(w: *KiranWorld, entity): Str
```

## watch

Files that are looked at again and again, to see whether they have changed.

```cyrius
kiran_watcher_watch(&watcher, "shaders/water.wgsl", &err)?;
...
var changed = kiran_watcher_poll(&watcher);          # now and then: a vec of their paths, as Strs
```

A file has changed when its time or its size is another one, an older time as well: that is what a backup leaves, or
another version that is checked out. Nothing is read. A file that isn't there is passed over until it is back.

```cyrius
# A file: its path, and its time and size at the last look, or -1 for both to be told of it in any case.
struct KiranWatched { path: Str; time; size; }

# The files. `list` is a vec of the KiranWatched in the order in which they came, `by_path` finds them, and `changed`
# is what the last look returned, with room for all.
struct KiranWatcher { list; by_path; changed; }

# Begins without any. Returns 1, or 0 without memory.
fn kiran_watcher_init(w: *KiranWatcher): i64

# Gives the memory back.
fn kiran_watcher_drop(w: *KiranWatcher): i64

# Watches the file at `path` as it is now. Call it before the file is read: then no change can come in between. The
# path has to stay in the working directory (kiran_asset_path_check), and the file has to be there. `Err` if not, or
# without memory. One that is watched already is from now on as it is now.
fn kiran_watcher_watch(w: *KiranWatcher, path: cstring, err: *KiranError): Result

# Watches it no longer. Returns whether it was watched.
fn kiran_watcher_unwatch(w: *KiranWatcher, path: cstring): i64

# Looks at all of them. Returns a vec with the paths of those that have changed since the last look, as Strs, in the
# order in which they came. It is the watcher's, and good until the next look, or until one of them is no longer
# watched. It needs no memory.
fn kiran_watcher_poll(w: *KiranWatcher): i64

# How many there are.
fn kiran_watcher_count(w: *KiranWatcher): i64

# Whether the file at `path` is one of them.
fn kiran_watcher_has(w: *KiranWatcher, path: cstring): i64
```

## reload

Scenes and shaders that are changed while the game runs.

```cyrius
kiran_scene_reloader_load(&scenes, world, "levels/one.cyml", 0, &err)?;
...
var t, many = kiran_scene_reloader_poll(&scenes, world, &err);       # now and then
if (t == Err) { println(kiran_error_text(&err)); }                   # levels/one.cyml: line 3: ...
```

When a file has changed, only what it says differently changes in the world: whose colour is another one gets that,
who is new in it comes, and who isn't in it any more goes, with all that hangs on them. All others stay who and where
they are, and who was taken out of the world by the game stays out of it. If the file can't be loaded, all stays as it
is until it changes once more. A level begins anew with another kiran_scene_reloader_load.

```cyrius
# A scene and its file: `group` is the first entity that it has spawned, or none, and `was` what the file said then.
struct KiranReloaded { path: Str; group; was: *KiranSceneDef; }

# The scenes, a vec of the KiranReloaded, and their files.
struct KiranSceneReloader { watcher: KiranWatcher; scenes; }

# Its files, to look at and not to change.
fn kiran_scene_reloader_watcher(r: *KiranSceneReloader): *KiranWatcher

# Begins without any. Returns 1, or 0 without memory.
fn kiran_scene_reloader_init(r: *KiranSceneReloader): i64

# Gives the memory back. The entities stay in their world.
fn kiran_scene_reloader_drop(r: *KiranSceneReloader): i64

# Whether the scene in the file at `path` is one of them.
fn kiran_scene_reloader_has(r: *KiranSceneReloader, path: cstring): i64

# Loads the scene in the file at `path`, spawns it, and watches the file from then on. `Ok` with a vec of the entities
# at its top in the memory of `a`, or with 0 for `a` = 0. If it was loaded before it begins anew: the entities that came
# from it go, with all that hangs on them.
#
# `Err` when the path leaves the working directory (kiran_asset_path_check), when the scene can't be loaded or
# spawned, or without memory. Then nothing has changed, and a file that wasn't watched before isn't now.
fn kiran_scene_reloader_load(r: *KiranSceneReloader, w: *KiranWorld, path: cstring, a, err: *KiranError): Result

# Looks at the files of all scenes, and brings what came from those that have changed in line with them: see at the top
# of this file. `Ok` with how many. A scene that can't be loaded keeps its entities, and is tried again when its file
# changes once more; the others are loaded all the same, and `Err` tells of the first of them.
fn kiran_scene_reloader_poll(r: *KiranSceneReloader, w: *KiranWorld, err: *KiranError): Result

# That a shader's file has changed: an event.
struct KiranShaderChanged { path: Str; }

# The files of shaders.
struct KiranShaderReloader { watcher: KiranWatcher; }

# Begins without any. Returns 1, or 0 without memory.
fn kiran_shader_reloader_init(r: *KiranShaderReloader): i64

# Gives the memory back.
fn kiran_shader_reloader_drop(r: *KiranShaderReloader): i64

# Watches the shader at `path`. See kiran_watcher_watch.
fn kiran_shader_reloader_watch(r: *KiranShaderReloader, path: cstring, err: *KiranError): Result

# Watches all shaders in the folder at `path`, files whose names end with .wgsl, in the order of their names, and none
# in the folders below it. `Ok` with how many; one that can't be watched is passed over. `Err` when the folder can't
# be read, or without memory.
fn kiran_shader_reloader_watch_folder(r: *KiranShaderReloader, path: cstring, err: *KiranError): Result

# Looks at all of them. Returns a vec with the paths of those that have changed. See kiran_watcher_poll.
fn kiran_shader_reloader_poll(r: *KiranShaderReloader): i64

# Looks at all of them, and publishes a KiranShaderChanged for each that has changed to the KiranEvents of the world.
# `Ok` with how many. Without a KiranEvents it does nothing, and they are told once there is one. `Err` without
# memory; those that couldn't be told are told the next time.
fn kiran_shader_reloader_notify(r: *KiranShaderReloader, w: *KiranWorld, err: *KiranError): Result

# How many there are.
fn kiran_shader_reloader_count(r: *KiranShaderReloader): i64
```

## input

What the player does: keys, the mouse, a gamepad, touches and text. A window tells kiran of each thing
as it happens, and the game asks when it needs to know.

```cyrius
kiran_input_process(input, KiranKeyPressed(KIRAN_KEY_W), &err)?;                 # from the window
...
if (kiran_is_key_pressed(input, KIRAN_KEY_W) == 1) { ... }                       # it is held
if (kiran_is_key_just_pressed(input, KIRAN_KEY_SPACE) == 1) { ... }              # in this frame
...
kiran_input_clear_frame(input);                                                  # when a frame begins
```

"Just" pressed is what was pressed since the frame began, also when it was let go again before anybody asked.

```cyrius
# A key, by the number that keyboards give it: its usage in the HID Usage Tables 1.4, page 0x07. bhumi and setu send
# these numbers, and cylander's cyl_usage makes them of Linux's keycodes. A key is a place on the keyboard: the one
# that has an A on it on a US keyboard. Others than these are counted as well, from 1 to 255. As JSON they have
# 1.1.0's names.
enum KiranKey {
    KIRAN_KEY_A = 0x04; KIRAN_KEY_B = 0x05; KIRAN_KEY_C = 0x06; KIRAN_KEY_D = 0x07; KIRAN_KEY_E = 0x08;
    KIRAN_KEY_F = 0x09; KIRAN_KEY_G = 0x0A; KIRAN_KEY_H = 0x0B; KIRAN_KEY_I = 0x0C; KIRAN_KEY_J = 0x0D;
    KIRAN_KEY_K = 0x0E; KIRAN_KEY_L = 0x0F; KIRAN_KEY_M = 0x10; KIRAN_KEY_N = 0x11; KIRAN_KEY_O = 0x12;
    KIRAN_KEY_P = 0x13; KIRAN_KEY_Q = 0x14; KIRAN_KEY_R = 0x15; KIRAN_KEY_S = 0x16; KIRAN_KEY_T = 0x17;
    KIRAN_KEY_U = 0x18; KIRAN_KEY_V = 0x19; KIRAN_KEY_W = 0x1A; KIRAN_KEY_X = 0x1B; KIRAN_KEY_Y = 0x1C;
    KIRAN_KEY_Z = 0x1D;
    # The digits above the letters.
    KIRAN_KEY_1 = 0x1E; KIRAN_KEY_2 = 0x1F; KIRAN_KEY_3 = 0x20; KIRAN_KEY_4 = 0x21; KIRAN_KEY_5 = 0x22;
    KIRAN_KEY_6 = 0x23; KIRAN_KEY_7 = 0x24; KIRAN_KEY_8 = 0x25; KIRAN_KEY_9 = 0x26; KIRAN_KEY_0 = 0x27;
    KIRAN_KEY_ENTER = 0x28; KIRAN_KEY_ESCAPE = 0x29; KIRAN_KEY_BACKSPACE = 0x2A; KIRAN_KEY_TAB = 0x2B;
    KIRAN_KEY_SPACE = 0x2C; KIRAN_KEY_MINUS = 0x2D; KIRAN_KEY_EQUALS = 0x2E; KIRAN_KEY_LEFT_BRACKET = 0x2F;
    KIRAN_KEY_RIGHT_BRACKET = 0x30; KIRAN_KEY_BACKSLASH = 0x31; KIRAN_KEY_SEMICOLON = 0x33;
    KIRAN_KEY_APOSTROPHE = 0x34; KIRAN_KEY_GRAVE = 0x35; KIRAN_KEY_COMMA = 0x36; KIRAN_KEY_PERIOD = 0x37;
    KIRAN_KEY_SLASH = 0x38; KIRAN_KEY_CAPS_LOCK = 0x39;
    KIRAN_KEY_F1 = 0x3A; KIRAN_KEY_F2 = 0x3B; KIRAN_KEY_F3 = 0x3C; KIRAN_KEY_F4 = 0x3D; KIRAN_KEY_F5 = 0x3E;
    KIRAN_KEY_F6 = 0x3F; KIRAN_KEY_F7 = 0x40; KIRAN_KEY_F8 = 0x41; KIRAN_KEY_F9 = 0x42; KIRAN_KEY_F10 = 0x43;
    KIRAN_KEY_F11 = 0x44; KIRAN_KEY_F12 = 0x45;
    KIRAN_KEY_INSERT = 0x49; KIRAN_KEY_HOME = 0x4A; KIRAN_KEY_PAGE_UP = 0x4B; KIRAN_KEY_DELETE = 0x4C;
    KIRAN_KEY_END = 0x4D; KIRAN_KEY_PAGE_DOWN = 0x4E;
    KIRAN_KEY_RIGHT = 0x4F; KIRAN_KEY_LEFT = 0x50; KIRAN_KEY_DOWN = 0x51; KIRAN_KEY_UP = 0x52;
    KIRAN_KEY_LEFT_CTRL = 0xE0; KIRAN_KEY_LEFT_SHIFT = 0xE1; KIRAN_KEY_LEFT_ALT = 0xE2; KIRAN_KEY_LEFT_SUPER = 0xE3;
    KIRAN_KEY_RIGHT_CTRL = 0xE4; KIRAN_KEY_RIGHT_SHIFT = 0xE5; KIRAN_KEY_RIGHT_ALT = 0xE6;
    KIRAN_KEY_RIGHT_SUPER = 0xE7;
}

# A button of the mouse, by its number in the same tables, page 0x09.
enum KiranMouseButton {
    KIRAN_MOUSE_LEFT = 1; KIRAN_MOUSE_RIGHT = 2; KIRAN_MOUSE_MIDDLE = 3; KIRAN_MOUSE_BACK = 4; KIRAN_MOUSE_FORWARD = 5;
}

# A button of a gamepad, by where it is: south is A or a cross, east B or a circle, west X or a square, and north Y or
# a triangle. The sticks can be pressed as well.
enum KiranGamepadButton {
    KIRAN_PAD_SOUTH = 1; KIRAN_PAD_EAST = 2; KIRAN_PAD_WEST = 3; KIRAN_PAD_NORTH = 4;
    KIRAN_PAD_UP = 5; KIRAN_PAD_DOWN = 6; KIRAN_PAD_LEFT = 7; KIRAN_PAD_RIGHT = 8;
    KIRAN_PAD_LEFT_BUMPER = 9; KIRAN_PAD_RIGHT_BUMPER = 10; KIRAN_PAD_LEFT_STICK = 11; KIRAN_PAD_RIGHT_STICK = 12;
    KIRAN_PAD_START = 13; KIRAN_PAD_SELECT = 14; KIRAN_PAD_HOME = 15;
}

# What of a gamepad has a value from -1 to 1: the sticks, to the right and up or down, and the triggers.
enum KiranGamepadAxis {
    KIRAN_AXIS_LEFT_X = 1; KIRAN_AXIS_LEFT_Y = 2; KIRAN_AXIS_RIGHT_X = 3; KIRAN_AXIS_RIGHT_Y = 4;
    KIRAN_AXIS_LEFT_TRIGGER = 5; KIRAN_AXIS_RIGHT_TRIGGER = 6;
}

# What a finger does.
enum KiranTouchPhase {
    KIRAN_TOUCH_STARTED = 1; KIRAN_TOUCH_MOVED = 2; KIRAN_TOUCH_ENDED = 3;
    # The system has taken it away.
    KIRAN_TOUCH_CANCELLED = 4;
}

# Where the mouse is.
struct KiranMousePlace { x: f64; y: f64; }

# How far the wheel was turned, sideways and up.
struct KiranScroll { dx: f64; dy: f64; }

# The value that an axis has now.
struct KiranAxisValue { axis: KiranGamepadAxis; value: f64; }

# A finger, by a number that it keeps for as long as it is there.
struct KiranTouch { id: u64; x: f64; y: f64; phase: KiranTouchPhase; }

# Something that happened. It is a value and takes no memory: `KiranKeyPressed(KIRAN_KEY_W)`. As JSON it is 1.1.0's,
# and a key, a button or an axis that there isn't is refused.
enum KiranInputEvent: union {
    KiranKeyPressed(KiranKey) = 1;
    KiranKeyReleased(KiranKey) = 2;
    KiranMouseMoved(KiranMousePlace) = 3;
    KiranMousePressed(KiranMouseButton) = 4;
    KiranMouseReleased(KiranMouseButton) = 5;
    KiranMouseScrolled(KiranScroll) = 6;
    KiranPadPressed(KiranGamepadButton) = 7;
    KiranPadReleased(KiranGamepadButton) = 8;
    KiranAxisMoved(KiranAxisValue) = 9;
    KiranTouched(KiranTouch) = 10;
    # Text that was typed, a character or more.
    KiranTyped(Str) = 11;
    # Whether the cursor is held in the window, for a game that looks around with the mouse.
    KiranCursorLocked(bool) = 12;
}

# The mouse is at (x, y) now.
fn kiran_mouse_moved(x: f64, y: f64): KiranInputEvent

# The wheel was turned.
fn kiran_mouse_scrolled(dx: f64, dy: f64): KiranInputEvent

# An axis has this value now.
fn kiran_axis_moved(axis, value: f64): KiranInputEvent

# A finger is at (x, y) now, or was.
fn kiran_touched(id, x: f64, y: f64, phase): KiranInputEvent

# What is held, what was just pressed and what was just let go: a bit for each number.
struct KiranHeld { now: i64[4]; down: i64[4]; up: i64[4]; }

# The state of a keyboard, a mouse, a gamepad and a touch screen. `axes` are by their numbers; `over` and `under` have
# a bit for each that went past 0.5 or -0.5 since the frame began. The mouse was at `from` when it did, or where it
# was first seen. `touches` is `touched` KiranTouch in the order in which they came, with room for `touch_room`;
# `text` is `typed` bytes, and the last word is in what the player is.
struct KiranInput {
    keys: KiranHeld; mouse: KiranHeld; pad: KiranHeld;
    axes: f64[_KIRAN_AXES]; over; under;
    x: f64; y: f64; from_x: f64; from_y: f64; seen;
    scroll_x: KiranSum64; scroll_y: KiranSum64; scrolled;
    touches: *KiranTouch; touched; touch_room;
    text; typed; text_room;
    locked; context: Str;
}

# Begins with nothing held, and the mouse at (0, 0). It takes no memory.
fn kiran_input_init(i: *KiranInput): i64

# Gives its memory back, and begins anew.
fn kiran_input_drop(i: *KiranInput): i64

# Takes note of what has happened. `Ok(1)`, or `Ok(0)` for what is passed over: a key, a button or an axis that there
# isn't, or a number that is none, but for the end of a touch, which counts wherever it was. `Err` without memory,
# which only a new finger and text need.
fn kiran_input_process(i: *KiranInput, e: KiranInputEvent, err: *KiranError): Result

# Begins a frame: nothing is just pressed or just let go any more, the mouse and the wheel haven't moved, and nothing
# is typed. What is held stays held.
fn kiran_input_clear_frame(i: *KiranInput): i64

# Whether a key is held.
fn kiran_is_key_pressed(i: *KiranInput, key): i64

# Whether it was pressed in this frame.
fn kiran_is_key_just_pressed(i: *KiranInput, key): i64

# Whether it was let go in this frame.
fn kiran_is_key_just_released(i: *KiranInput, key): i64

# The same of a button of the mouse.
fn kiran_is_mouse_button_pressed(i: *KiranInput, button): i64

# See kiran_is_key_just_pressed.
fn kiran_is_mouse_button_just_pressed(i: *KiranInput, button): i64

# See kiran_is_key_just_released.
fn kiran_is_mouse_button_just_released(i: *KiranInput, button): i64

# The same of a button of the gamepad.
fn kiran_is_gamepad_button_pressed(i: *KiranInput, button): i64

# See kiran_is_key_just_pressed.
fn kiran_is_gamepad_button_just_pressed(i: *KiranInput, button): i64

# See kiran_is_key_just_released.
fn kiran_is_gamepad_button_just_released(i: *KiranInput, button): i64

# The value of an axis, from -1 to 1. It is 0 until the axis moves, and for one that there isn't.
fn kiran_gamepad_axis(i: *KiranInput, axis): f64

# Where the mouse is.
fn kiran_mouse_position(i: *KiranInput): (f64, f64)

# How far the mouse has moved in this frame, rounded once, whatever way it took (C40). The first place where it is
# seen is no way.
fn kiran_mouse_delta(i: *KiranInput): (f64, f64)

# How far the wheel was turned in this frame, all of it added up without any error (C41).
fn kiran_scroll_delta(i: *KiranInput): (f64, f64)

# How many fingers there are.
fn kiran_touch_count(i: *KiranInput): i64

# Finger number n, from 0 on, in the order in which they came, or 0. Its address is good until the next event.
fn kiran_touch_at(i: *KiranInput, n): *KiranTouch

# The finger with this id, or 0.
fn kiran_touch(i: *KiranInput, id): *KiranTouch

# What was typed in this frame: how many bytes, and where they are, for a Str of them. They are good until the next
# event.
fn kiran_text_input(i: *KiranInput): (i64, i64)

# Whether the cursor is held in the window.
fn kiran_is_cursor_locked(i: *KiranInput): i64

# Says in what the player is, "menu" or "gameplay": a word of the game's own, which kiran only keeps. `Err` without
# memory, and then it stays the one before.
fn kiran_input_set_context(i: *KiranInput, context: cstring, err: *KiranError): Result

# In what the player is, or "" before anybody said it.
fn kiran_input_context(i: *KiranInput): cstring
```

## actions

What a game wants the player to do, "jump", and the keys, buttons and sticks that do it.

```cyrius
kiran_actions_bind(actions, "jump", KiranBindKey(KIRAN_KEY_SPACE), &err)?;
kiran_actions_bind(actions, "jump", KiranBindGamepad(KIRAN_PAD_SOUTH), &err)?;
...
if (kiran_is_action_just_pressed(actions, "jump", input) == 1) { ... }
```

```cyrius
# What does an action: a key, a button, or a stick or trigger that goes past half of its way, in the one direction or
# the other. As JSON it is 1.1.0's: `{"Key":"Space"}`.
enum KiranInputBinding: union {
    KiranBindKey(KiranKey) = 1;
    KiranBindMouse(KiranMouseButton) = 2;
    KiranBindGamepad(KiranGamepadButton) = 3;
    KiranBindAxisPositive(KiranGamepadAxis) = 4;
    KiranBindAxisNegative(KiranGamepadAxis) = 5;
}

# An action: its name and `count` KiranInputBinding at `bindings`, in the order in which they were bound, with `room`.
struct KiranAction { name: Str; bindings; count; room; }

# The actions in the order in which they were first bound, a vec of the KiranAction, and by their names.
struct KiranActions { list; by_name; }

# Begins without any. Returns 1, or 0 without memory.
fn kiran_actions_init(a: *KiranActions): i64

# Gives the memory back.
fn kiran_actions_drop(a: *KiranActions): i64

# Lets a key, a button or a stick do the action as well. `Err` when there is no such key, or without memory, and then
# nothing has changed.
fn kiran_actions_bind(a: *KiranActions, name: cstring, b: KiranInputBinding, err: *KiranError): Result

# How many actions there are.
fn kiran_action_count(a: *KiranActions): i64

# Whether an action is done now: whether any of what does it is held. 0 for one that nobody has bound.
fn kiran_is_action_pressed(a: *KiranActions, name: cstring, i: *KiranInput): i64

# Whether an action was begun in this frame, also when it is over by now: a stick that went past half of its way and
# back counts as a key does that was pressed and let go (C36).
fn kiran_is_action_just_pressed(a: *KiranActions, name: cstring, i: *KiranInput): i64

# How much an action is done: 1 for a key or a button that is held, and for a stick or a trigger its own value, with
# its sign, whichever direction is bound. The first one that is held, or has moved by more than a tenth, says it. 0 if
# none does.
fn kiran_action_axis(a: *KiranActions, name: cstring, i: *KiranInput): f64

# The actions as JSON, in the order in which they were first bound: `Ok` with a Str in the memory of `a`. `Err`
# without memory, or for a key without a name.
fn kiran_actions_to_json(actions: *KiranActions, a, err: *KiranError): Result

# Begins `actions` with what the JSON `text` says. `Ok` with how many there are. `Err` when it is no JSON, or speaks
# of a key that there isn't, which is told with the action's name, or without memory; then `actions` is not begun.
fn kiran_actions_from_json(actions: *KiranActions, text: Str, err: *KiranError): Result
```

## game

The loop of a game: what happens in a frame, in which order, with a window or without one.

```cyrius
kiran_game_start(world, &err)?;
kiran_scheduler_add_fn(kiran_game_systems(world), "jump", KIRAN_STAGE_INPUT, &jump, &err)?;
...
while (kiran_game_frame(world, seconds, &err)? == 1) { ... }   # with what the last one took, and then it is drawn
```

```cyrius
kiran_game_play(world, 600, &err)?;                            # or so many steps, as fast as they go
```

A frame is as long as it takes to draw a picture. The world goes on in steps, which are always alike, 60 in a second
(clock.cyr): none in one frame, and two in the next. So a game goes the same way on a fast machine and on a slow one,
and without any picture, as long as it is given the same input in the same steps. In each step the systems run of

```cyrius
KIRAN_STAGE_INPUT, KIRAN_STAGE_PHYSICS and KIRAN_STAGE_GAME_LOGIC
```

and then what waits in the world's KiranCommands is done. What moves there moves by clock.timestep, and the time there
is kiran_world_tick, in steps: the clock's other times are those of the frames. After the steps of a frame, also when
there was none, those of KIRAN_STAGE_RENDER run once: what there is to see and to hear. They know how far the next
step is due, by kiran_game_part. At the end every entity gets its matrix (kiran_propagate_transforms), and the game
draws.

The loop is a resource of the world, so that systems reach it: they can pause the game or end it. Whoever runs a game
in a window of their own, as an editor does, calls kiran_game_frame as well, hands over what happens in the window
(kiran_game_input), and can pause, go on step by step, and stop.

```cyrius
# The loop. `parts` is a vec of 3 · n functions, see kiran_game_along. `paused` and `over` are 1 when it is. `asked` is
# how many steps are still to be done in the pause. `playing` is 1 in a frame. There are two states of what the player
# does, as a step and a picture each have what is new to them: one is the world's KiranInput, `here` says which, and the
# other one waits in `input`. `part` is for kiran_game_part, and `pace` is
# what kiran_game_pace says, or 0. `hurry` is 1 in kiran_game_play.
struct KiranGame {
    systems: KiranScheduler; parts; paused; over; asked; playing; here; part: f64; pace; hurry;
    input: KiranInput;
}

# Gives a world its loop, and a KiranClock, KiranEvents, KiranCommands and a KiranInput, unless it has them. It comes
# before the level, whose cameras go along with somebody then (follow.cyr). One that is there already stays as it is.
# `Ok` with 1, or with 0 when it was there. `Err` without memory.
fn kiran_game_start(w: *KiranWorld, err: *KiranError): Result

# The game's systems, or 0 before kiran_game_start.
fn kiran_game_systems(w: *KiranWorld): *KiranScheduler

# Lets a part of kiran go along with the loop: `step` is called before the systems of each step, `after` once they are
# done and cameras have followed, and `picture` before those of KIRAN_STAGE_RENDER. Each is a function as a system is
# one, and any may be 0. They are called in the order in which they came. `Ok` with 1, or with 0 when the three go along
# already. `Err` without a loop or without memory.
fn kiran_game_along(w: *KiranWorld, step, after, picture, err: *KiranError): Result

# Lets somebody say how long frames count: pace(world, seconds), with the address of a frame's f64, which it may change
# a little, before its steps. That is for what has a clock of its own, such as a sound card. 0 for nobody. Returns
# whether there is a loop.
fn kiran_game_pace(w: *KiranWorld, pace): i64

# Hands the game something that the player has done, between two frames or in one. What is "just" pressed is so in the
# next step, and in the next picture: once for each of the two, whether there are steps in this frame or not. Also the
# mouse's way, the wheel and what is typed is what came since the last step, or since the last picture. So a camera that
# turns with the mouse belongs into KIRAN_STAGE_RENDER, and a figure that jumps into KIRAN_STAGE_INPUT.
#
# `Ok` with 1, or with 0 for what is passed over, see kiran_input_process. `Err` without a loop or without memory.
fn kiran_game_input(w: *KiranWorld, e: KiranInputEvent, err: *KiranError): Result

# The first failure of a frame: the others go on, and this is what is told.
struct KiranGameFailure { code; why: *KiranError; }

# Plays a frame, `seconds` after the one before it: all steps that are due by then, and a picture. In a pause there are
# no steps but those that somebody has asked for, and no time passes; pictures go on, so that a menu can be there.
#
# `Ok` with 1 as long as the game goes on, and with 0 once it is over (kiran_game_stop): then nothing happens any more.
# `Err` when a system or a part of kiran has failed, with the first failure. All others have run nevertheless, and the
# next frame can be played. `Err` also without a loop, or when a system calls this.
fn kiran_game_frame(w: *KiranWorld, seconds: f64, err: *KiranError): Result

# Plays so many steps, each in a frame of its own, as fast as they go: for a game without a window. Each picture shows
# what its step has made, and not the way there, and so does the world afterwards. A pause counts here as well. `Ok`
# with how many steps there were, which are less when the game was over before. `Err` as in kiran_game_frame, right
# after the frame in which it was.
fn kiran_game_play(w: *KiranWorld, steps, err: *KiranError): Result

# Which part of the way from before the last step to now this picture shows, from 0 to 1: for the systems of
# KIRAN_STAGE_RENDER that draw something on its way. 1 without a loop.
fn kiran_game_part(w: *KiranWorld): f64

# Pauses the game for 1, and goes on for 0. From within a step it counts after that one. Returns whether it was paused
# before.
fn kiran_game_pause(w: *KiranWorld, paused): i64

# Whether it is paused.
fn kiran_game_is_paused(w: *KiranWorld): i64

# Lets a game that is paused go on by so many steps, which the next frame does, and stays paused. Returns 1, or 0 when
# it isn't paused.
fn kiran_game_ahead(w: *KiranWorld, steps): i64

# Ends the game: after the step or the picture that is being made, no step comes any more, and the next frame says that
# it is over. The world stays as it is.
fn kiran_game_stop(w: *KiranWorld): i64

# Whether it is over.
fn kiran_game_is_over(w: *KiranWorld): i64
```

## camera

Where a camera is and what it looks at, and the matrices that bring the world in front of it.

```cyrius
var c: KiranCamera;
kiran_camera_init(&c);
kiran_camera_move(&c, 0.0, 2.0, 6.0);
kiran_camera_look_at(&c, 0.0, 1.0, 0.0);
var m: HMat4f;
kiran_camera_view_projection(&c, &m);
```

A camera's own directions are x to the right, y up and z behind it. Depth goes from 0 at the near plane to 1 at the
far one, as in Vulkan and WebGPU. Matrices are kept column after column, and every element is one of the two f32s
around the exact one, however far away the camera is and however much cancels out (C18, C43, C44, C49).

```cyrius
# A camera. It is at `position` and looks at `target`, and `up` is what it takes for up: any direction that isn't the
# one that it looks in. `fov_y` is how much of the world it sees from top to bottom, in radians, `aspect` how many
# times as wide as high that is, and it sees what is from `near` to `far` away.
struct KiranCamera { position: HVec3f; target: HVec3f; up: HVec3f; fov_y: f32; aspect: f32; near: f32; far: f32; }

# A camera without perspective, for a game that is flat: what its borders are, and from where to where it sees.
struct KiranOrthoCamera { left: f32; right: f32; bottom: f32; top: f32; near: f32; far: f32; }

# A camera 10 before the middle and 5 above it that looks there: 60 degrees, 16 to 9, from 0.1 to 1000.
fn kiran_camera_init(c: *KiranCamera): i64

# Puts it there. It goes on looking at the same place.
fn kiran_camera_move(c: *KiranCamera, x: f32, y: f32, z: f32): i64

# Lets it look there.
fn kiran_camera_look_at(c: *KiranCamera, x: f32, y: f32, z: f32): i64

# What a camera looks along, without any rounding: where it is, `ahead` as far as its target, and `side` and `above`,
# which are at right angles to that and to each other. Then 1 over the length of each of these three, the length of
# `ahead`, and the square of that. `askew` is 1 when there is no `side`: the camera looks where up is, or has no up.
struct KiranLook {
    eye: KiranExactPoint; ahead: KiranExactPoint; side: KiranExactPoint; above: KiranExactPoint;
    by_ahead: KiranWide; by_side: KiranWide; by_above: KiranWide; far: KiranWide; far2: KiranExact; askew;
}

# What a projection makes of right, up and ahead: x and y by these factors, and depth `near` to 0 and `far` to 1, where
# `deep` is far / (near - far).
struct KiranLens { x: f64; y: f64; deep: f64; }

# The matrix from the world to the camera. It looks along -z when it is where it looks, and takes some other direction
# for up when it looks along its own, or has none. A camera with a place that is no number, or has no end, has no
# matrix either: every element is a NaN.
fn kiran_camera_view(c: *KiranCamera, out: *HMat4f): i64

# Both in one: from the world to what is seen. Each element is rounded once, and not the two matrices and then their
# product.
fn kiran_camera_view_projection(c: *KiranCamera, out: *HMat4f): i64

# The matrix from the camera to what is seen.
fn kiran_camera_projection(c: *KiranCamera, out: *HMat4f): i64

# The camera for a screen of 1280 by 720.
fn kiran_ortho_init(c: *KiranOrthoCamera): i64

# One that is as large as a screen: 0, 0 is its upper left corner, and y goes down.
fn kiran_ortho_screen(c: *KiranOrthoCamera, width: f32, height: f32): i64

# One with 0, 0 in its middle, that sees so far to each side, up and down, and y goes up.
fn kiran_ortho_centered(c: *KiranOrthoCamera, half_width: f32, half_height: f32): i64

# Its matrix.
fn kiran_ortho_projection(c: *KiranOrthoCamera, out: *HMat4f): i64
```

## frustum

Boxes around what is in the world, and whether a camera sees them, so that only those are drawn.

```cyrius
var f: KiranFrustum;
kiran_frustum_of_camera(&f, &camera);                 # once in a frame
...
if (kiran_frustum_sees(&f, &box) == 1) { ... }        # for everything there is
```

A box that can be seen is never left out, not even one that only touches the edge of the picture (C4, C50). The
other way round nothing is promised: a box beside a corner of the view can count as seen.

What a camera sees lies between six planes, and a box is out of sight when all of it is beyond one of them. That is
worked out in f64s, with a bound for how far off they can be. Where the bound can't tell, it is done once more
without any error.

```cyrius
# A box along the axes of the world: its smallest corner and its largest one.
struct KiranBox { min: HVec3f; max: HVec3f; }

# The box between these two corners.
fn kiran_box_set(b: *KiranBox, min: *HVec3f, max: *HVec3f): i64

# The box that goes so far to both sides of a place. A size below 0 is taken as if it was above.
fn kiran_box_around(b: *KiranBox, center: *HVec3f, half: *HVec3f): i64

# Whether a place is in the box, or on its edge.
fn kiran_box_contains(b: *KiranBox, x: f32, y: f32, z: f32): i64

# Whether two boxes have anything in common, if only an edge.
fn kiran_box_intersects(a: *KiranBox, b: *KiranBox): i64

# Its middle.
fn kiran_box_center(b: *KiranBox, out: *HVec3f): i64

# What a camera sees, or a matrix. There are six planes, left, right, below, above, near and far, each with 8 numbers
# in `n`: a place is before one when x·n0 + y·n1 + z·n2 + n3 is not below 0. x, y and z are counted from `eye`. n4 to
# n6 are n0 to n2 without their signs. The sum can be off by n7, for the largest of x, y and z, and by `off` besides.
# The rest is what it was made from.
struct KiranFrustum { n: f64[48]; off: f64[6]; eye: f64[3]; of_camera; camera: KiranCamera; matrix: HMat4f; }

# What is seen by a matrix such as kiran_camera_view_projection or kiran_ortho_projection makes: also what a light
# sees that throws shadows. Something in it that is no number hides nothing.
fn kiran_frustum_of_matrix(f: *KiranFrustum, m: *HMat4f): i64

# What a camera sees. It goes by the camera itself and not by its matrix, whose elements are rounded: only so a box at
# the very edge is told right. A camera that is nowhere, or that is infinitely narrow, hides nothing.
fn kiran_frustum_of_camera(f: *KiranFrustum, c: *KiranCamera): i64

# Whether any of a box may be seen: 0 only if all of it is beyond one of the six planes. A box with a corner that is
# no number, or has no end, counts as seen.
fn kiran_frustum_sees(f: *KiranFrustum, b: *KiranBox): i64

# The same for one box and a matrix. For more boxes make a KiranFrustum of it.
fn kiran_box_is_visible(b: *KiranBox, m: *HMat4f): i64
```

## controllers

What moves a camera: around a place, freely like somebody who flies, or behind whatever it
follows.

```cyrius
var orbit: KiranOrbit;
kiran_orbit_init(&orbit);
kiran_orbit_rotate(&orbit, dx * 0.01, dy * 0.01);     # whenever the mouse moves
kiran_orbit_apply(&orbit, &camera);
```

A little is added in every frame, for hours. So a controller keeps the exact value behind each number that it moves,
and the number is the f32 nearest to it, at any frame rate (C1, C15, C37 to C39). The numbers are there to read and
to write: from another one that a game puts there it goes on.

```cyrius
# A camera that goes around `target`, `distance` away: `yaw` to the side and `pitch` up, both in radians. What is
# behind the limits is the controller's own.
struct KiranOrbit {
    distance: f32; yaw: f32; pitch: f32; target: HVec3f;
    min_pitch: f32; max_pitch: f32; min_distance: f32; max_distance: f32;
    sums: i64[18];
}

# 10 away from the middle, a little above it, and nearly to the top and the bottom. It can come as near as 1 and go as
# far as 100.
fn kiran_orbit_init(o: *KiranOrbit): i64

# Turns it so far to the side and up. An angle that is no number, or has no end, turns nothing.
fn kiran_orbit_rotate(o: *KiranOrbit, dyaw: f32, dpitch: f32): i64

# Brings it so much nearer, or takes it away with a number below 0.
fn kiran_orbit_zoom(o: *KiranOrbit, delta: f32): i64

# Puts the camera where the controller has it, and lets it look at the target.
fn kiran_orbit_apply(o: *KiranOrbit, c: *KiranCamera): i64

# A camera that flies, `speed` in a second. It looks `yaw` to the side and `pitch` up, in radians. What is behind them
# is the controller's own.
struct KiranFly { speed: f32; yaw: f32; pitch: f32; sums: i64[12]; at: i64[105]; }

# 10 in a second, along z.
fn kiran_fly_init(f: *KiranFly): i64

# Turns it so far to the side and up, but not quite to the top or the bottom: 1.5 is 86 degrees. An angle that is no
# number, or has no end, turns nothing.
fn kiran_fly_rotate(f: *KiranFly, dyaw: f32, dpitch: f32): i64

# The direction that it looks in, of length 1.
fn kiran_fly_forward(f: *KiranFly, out: *HVec3f): i64

# The direction to its right, of length 1. It is level, whatever the pitch.
fn kiran_fly_right(f: *KiranFly, out: *HVec3f): i64

# Flies for `dt` seconds: `forward`, `right` and straight `up`, 1 at full speed and below 0 the other way. The camera
# then looks where the controller does. Returns 1, or 0 when one of the numbers is none or has no end, the camera's
# place with them; then nothing changes.
fn kiran_fly_move(f: *KiranFly, c: *KiranCamera, forward: f32, right: f32, up: f32, dt: f32): i64

# A camera that follows somebody, `offset` away from them. The larger `smoothing` is, the sooner it catches up: in a
# second all but e^-smoothing of the way, 0.7 % with 5, whatever the frames are (C1). `at` is the controller's own.
struct KiranFollow { offset: HVec3f; smoothing: f32; at: f64[9]; }

# 5 above them and 10 before.
fn kiran_follow_init(f: *KiranFollow): i64

# Follows for `dt` seconds whom it finds at `target`, and looks there. A time below 0, or one that is no number, moves
# nothing. Returns 1, or 0 when a place is no number or has no end; then nothing changes.
fn kiran_follow_move(f: *KiranFollow, c: *KiranCamera, target: *HVec3f, dt: f32): i64
```

## sight

What somebody sees through a camera: where a place in the world is on the picture, and what is under a
pixel. For a name over a head, a line around what is chosen, and a click.

```cyrius
var v: KiranSight;
kiran_sight_set(&v, &camera, 1280.0, 720.0);          # once for each picture
var spot: KiranPixel;
if (kiran_sight_point(&v, &place, &spot) == 1) { ... }       # spot.x and spot.y, in pixels
var hit: KiranSightHit;
if (kiran_sight_hit(&v, world, entities, x, y, 0.5, &hit) == 1) { ... }       # hit.entity
```

It goes by the camera itself. The elements of its matrix are rounded to f32s, and a million away from the middle of
the world that moves a place by two pixels. All is worked out in f64s, with a bound for how far off they can be. Where
the bound can't tell which f32 is the nearest, or on which side of a plane something is, it is done once more without
any error but the last one. So is who is hit by a click, and who of two is nearer.

Taken over from salai, the editor, which had it first.

```cyrius
# A camera and its picture, `width` by `height` pixels. `there` is 1 when anything can be seen by it at all. A place is
# within the two planes when `near_side` times how far it is beyond the near one isn't below 0, and `far_side` times
# how far it is beyond the far one isn't above it. `look` is what the camera looks along, and `wide` and `high` by how
# much x and y grow, of a place that is 1 ahead.
#
# The rest is for the quick way, when `quick` is 1: right, up and ahead along each axis of the world in f64s, `off` how
# far off each can be, and `by_x` and `by_y` the same as `wide` and `high`.
struct KiranSight {
    camera: KiranCamera; width: f32; height: f32; there; near_side; far_side;
    look: KiranLook; wide: KiranWide; high: KiranWide;
    quick; along: f64[12]; off: f64[12]; by_x: f64; by_y: f64;
}

# A place on a picture: pixels from the left and from the top, and the depth, 0 at the near plane and 1 at the far one.
struct KiranPixel { x: f32; y: f32; depth: f32; }

# A line on a picture, from `ax`, `ay` to `bx`, `by`.
struct KiranPixelLine { ax: f32; ay: f32; bx: f32; by: f32; }

# A place as the camera sees it, in f64s: how far to the right, up and ahead it is, and how far off each can be.
struct KiranSightWay { x: f64; y: f64; z: f64; x_off: f64; y_off: f64; z_off: f64; }

# Looks through a camera at a picture of this size in pixels. Returns whether anything can be seen: not by a camera that
# is nowhere, sees no angle, or has both planes in one place, and not on a picture without a size.
fn kiran_sight_set(v: *KiranSight, c: *KiranCamera, width: f32, height: f32): i64

# Where a place is on the picture: each number of `out` is the f32 nearest to the exact one. Returns 1, or 0 for a place
# that isn't from the near plane to the far one, or is nowhere. One beside the picture has a spot too, outside of it.
fn kiran_sight_point(v: *KiranSight, at: *HVec3f, out: *KiranPixel): i64

# Where the line from `a` to `b` is on the picture. What is before the near plane is cut off, and the cut is where the
# line meets the plane; what is beyond the far one stays. Returns 1, or 0 when nothing is left of it.
fn kiran_sight_line(v: *KiranSight, a: *HVec3f, b: *HVec3f, out: *KiranPixelLine): i64

# Whether any of a ball may be seen: 0 only if all of it is beyond one of the six planes of the view. One that touches a
# plane counts as seen, and so may one beside a corner of the view. Nothing is seen of a ball that is nowhere, or whose
# radius is below 0 or no number.
fn kiran_sight_sees(v: *KiranSight, at: *HVec3f, radius: f32): i64

# Who was hit by a click: how far from the camera the ray meets the ball around the entity, and where the entity is.
struct KiranSightHit { entity; distance: f32; position: HVec3f; }

# The entity of the vec `entities` whose marker is nearest to `x`, `y` on the picture, in pixels, and not farther than
# `reach`. Of markers in the same place the one in front counts, and then the first. KIRAN_ENTITY_NONE when there is
# none.
fn kiran_sight_nearest(v: *KiranSight, world: *KiranWorld, entities, x: f32, y: f32, reach: f32): i64

# The ray from a camera through a pixel: `x` to the right and `y` up for each step ahead, and `long` how long such a
# step is. `middle` is 1 for the very middle of the picture, where x and y are 0.
struct KiranSightRay { x: KiranWide; y: KiranWide; long: KiranWide; middle; }

# The way in the world from the camera through the pixel `x`, `y`, 1 long, for whoever asks what is there, such as
# kiran_physics_raycast: each number of `out` is the f32 nearest to the exact one. It begins where the camera is.
# Returns 1, or 0 when nothing is seen or the pixel is none; one beside the picture has a way too.
fn kiran_sight_ray(v: *KiranSight, x: f32, y: f32, out: *HVec3f): i64

# Who of the vec `entities` is hit first by the ray from the camera through the pixel `x`, `y`: each is a ball of
# `radius` around its place, and who is around the camera doesn't count. Of two that are hit equally far away it is the
# first. Returns 1 with who that is in `out`, or 0 for nobody, and `out` stays as it is.
fn kiran_sight_hit(v: *KiranSight, world: *KiranWorld, entities, x: f32, y: f32, radius: f32,
  out: *KiranSightHit): i64
```

## follow

A camera that goes along behind somebody, or anything else that does: how a level says it, and how it
moves in the loop of a game (game.cyr).

```cyrius
[[entities]]
name = "Eye"
camera = {}
follow = { of = "Player", distance = 6, height = 2.5, lag = 0.15, turn_lag = 0.3, farthest = 10 }
```

It trails whom it follows and looks at that place, which is called the middle here. The middle makes up half of its
way to them in each `lag` seconds, and half of what they rise or sink in each `height_lag`. Behind them is where their
z points, as what has a front in kiran has it where its -z points; that way turns after them, half of the turn in each
`turn_lag`. With an `offset` in place of `distance` and `height` it stays on one side, however they turn.

All of it happens in steps, so a game goes the same way with any number of pictures. Between two steps it is seen a
part of the way, as bodies are (ADR 030), so the one in the middle of the picture doesn't tremble there.

```cyrius
# Somebody who follows `who`, an entity, or for none whoever is called `of`, by the id or the name in a level. `fixed`
# is 1 for an `offset`, and else it is `distance` behind and `height` above. The lags are in seconds, 0 for none, and
# for a `height_lag` below 0 it is that of `lag`. It is never farther away than `farthest`, or 0 for no such limit. With
# `walls` it comes closer when there is one in between, if the world has bodies in three dimensions.
#
# The rest is its own: `begun` is 1 when it knows where it is. `now` has the middle, which way it looks from, in
# radians, and how much of its distance is left before a wall, each as a KiranWide; `before` the same before the last
# step. `home` is its KiranTransform for `now`, and `between` is 1 when it is seen elsewhere.
struct KiranFollower {
    of: Str; who; distance: f32; height: f32; offset: HVec3f; fixed;
    lag: f32; height_lag: f32; turn_lag: f32; farthest: f32; walls: bool;
    begun; between; now: f64[15]; before: f64[15]; home: KiranTransform;
}

# Gives its text back.
fn kiran_follower_drop(f: *KiranFollower): i64

# Who finds out whether a wall is in between, for all that follow in a world: a function `fn(world: *KiranWorld, entity,
# who, from: *f64, to: *f64): f64` that says how much of the way from the middle to the camera is free, from 0 to 1.
struct KiranFollowWalls { free; }

# Follows whoever is called `of` in the level, or has that name: 6 behind and 2.5 above, without any lag. The text is
# copied. Returns 1, or 0 without memory. kiran_follower_of is for an entity.
fn kiran_follower_init(f: *KiranFollower, of: Str): i64

# Follows this entity from now on, and is there at once.
fn kiran_follower_of(f: *KiranFollower, who): i64

# Stays on one side: this far away along each axis of the world.
fn kiran_follower_offset(f: *KiranFollower, x: f32, y: f32, z: f32): i64

# Is where it belongs with the next step, without a way there: for whoever has been put somewhere else.
fn kiran_follower_cut(f: *KiranFollower): i64

# Lets everybody who follows somebody go on by a step of `dt` seconds. Whom they follow has to be where they are by
# then: kiran's loop does it at the end of each step. Whoever follows hangs on nobody, and the game doesn't move them.
fn kiran_followers_step(w: *KiranWorld, dt: f64): i64

# Lets everybody who follows somebody be seen `part` of the way from where they were before the last step to where they
# are now, from 0 to 1: see kiran_clock_part.
fn kiran_followers_show(w: *KiranWorld, part: f64): i64

# Lets the `follow` of levels count from now on. kiran_game_start does it, and a game with a loop of its own calls it
# before its level is spawned, and then kiran_followers_step in each step and kiran_followers_show for each picture.
# `Ok`, or `Err` without memory.
fn kiran_followers_start(w: *KiranWorld, err: *KiranError): Result
```

## player

Whom somebody moves by keys and mouse, as a level says it:

```cyrius
player = { speed = 4, run = 7, jump = 1.2, turn = 0.1 }
```

W, A, S, D or the arrows walk, shift runs, space jumps, and the mouse turns while the window holds it. The figure's
front is where its -z points, and forward is there, so with a camera behind it (follow.cyr) it walks where the camera
looks. When a camera looks at it from one side all the time, by an `offset`, forward is away from that camera, the
mouse turns nobody, and the figure looks where it walks.

With physics it is a body: walls stop it, it pushes crates, and what it stands on takes it along (motion_3d.cyr,
motion_2d.cyr). In two dimensions A and D walk, and W jumps as well. Without a body it just goes, over flat ground.

It happens at the beginning of each step, before the systems of the game, so these can have the last word.

```cyrius
# Somebody like that: `speed` and `run` in metres a second, `jump` how many metres high, and `turn` how many degrees for
# each pixel that the mouse moves.
#
# The rest is its own. `yaw` is which way it looks, in degrees around y, as it was when `pixels`, all that the mouse has
# moved since, were 0. `asks` is how many seconds it is still to jump once it can, and `stands` whether it stood on
# something in the last step.
struct KiranPlayer { speed: f32; run: f32; jump: f32; turn: f32; yaw: f64; asks: f64; stands; pixels: KiranSum64; }

# How a player moves who has a body: `go(world, entity, want, dt)`, with a KiranPlayerWant, returns whether it has
# moved them. `flat` is 1 when bodies have two dimensions. The bundle for physics has it.
struct KiranPlayerBodies { go; flat; }

# Where somebody wants to go: along each axis of the world in metres a second, `ahead` of that in two dimensions, and
# `jump` metres up, or 0. What comes of it is `stands` and `jumps`, whether it stands on something, and has jumped.
struct KiranPlayerWant { x: f64; z: f64; ahead: f64; jump: f64; stands; jumps; }

# Somebody who walks 4 m/s, runs 7, jumps 1.2 m high and turns by a tenth of a degree for each pixel.
fn kiran_player_init(p: *KiranPlayer): i64

# Whether somebody stood on something in the last step: always 1 without a body.
fn kiran_player_stands(p: *KiranPlayer): i64

# Moves all of them for a step of `dt` seconds, by what the world's KiranInput has in it. kiran's loop does it.
fn kiran_players_step(w: *KiranWorld, dt: f64): i64

# Lets the `player` of levels count from now on. kiran_game_start does it.
fn kiran_players_start(w: *KiranWorld, err: *KiranError): Result
```

## values

Numbers and texts of a game by their names: what it says in a text over the picture, and what the sliders
and ticks of its menus set.

```cyrius
kiran_value_set(world, "letters", 2.0, &err)?;         # "{letters} letters left" says 2 letters left
kiran_value_say(world, "time", str_from("0:47"), &err)?;
var loud: f64 = kiran_value(world, "volume");          # what a slider with sets = "volume" stands at
```

They are a resource of the world, and are there from the first one on.

```cyrius
# One of them: its name, and a number, or a text when that isn't 0. Both texts are its own.
struct KiranValue { name: Str; text: Str; number: f64; }

# All of them: a vec of KiranValues. `changed` is one more each time that one is another than before.
struct KiranValues { list; changed; }

# Lets a value be this number. `Ok` with 1, or with 0 when it was that before. `Err` without memory.
fn kiran_value_set(w: *KiranWorld, name: cstring, x: f64, err: *KiranError): Result

# Lets a value be this text, which is copied. `Ok` and `Err` as above.
fn kiran_value_say(w: *KiranWorld, name: cstring, text: Str, err: *KiranError): Result

# Whether there is one of this name.
fn kiran_value_is_there(w: *KiranWorld, name: cstring): i64

# The number of this name, or 0 when there is none, or a text.
fn kiran_value(w: *KiranWorld, name: cstring): f64

# Gives another world all values of this one, such as the next level what was set in a menu. `Ok`, or `Err` without
# memory, and then it has those before.
fn kiran_values_carry(from: *KiranWorld, to: *KiranWorld, err: *KiranError): Result

# What a text says now, in the memory of `al`: `{name}` is the value of that name, and stays as it is when there is
# none. Returns 0 without memory. `al` is best an arena, as what it takes to put the text together stays in there.
fn kiran_text_now(w: *KiranWorld, says: Str, al): Str
```

## menus

Texts over the picture and menus, as a level says them, and what a menu does. Nothing of it is drawn
here: kiran-menus does that, and hands over what the mouse and the keys have chosen.

```cyrius
text = { says = "{letters} letters left", at = "top left", size = 30 }
```

```cyrius
menu = { title = "The tide waits", at = "middle", width = 460, opens = "escape" }
```

and below the menu, each an entity of its own, in their order:

```cyrius
button = { says = "Go on", does = "go on" }
slider = { says = "Sound", sets = "volume", from = 0, to = 100 }
tick = { says = "Turn the mouse the other way", sets = "other way" }
```

While a menu is open the game waits. Who is pressed is told by a KiranPressed, and what a slider or a tick stands at
is a value (values.cyr). Sizes are for a picture of 720 lines, and grow with it.

```cyrius
# A text over the picture: what it says, with values in `{}`, where `at`, a KiranTextAt, how high its letters are, red,
# green and blue from 0 to 1, and how far it is from there to the right and down. On a menu only `says` counts.
struct KiranCaption { says: Str; at; size: f32; color: f32[3]; offset: f32[2]; }

# Where on the picture. Append-only.
enum KiranTextAt {
    KIRAN_AT_TOP_LEFT = 0; KIRAN_AT_TOP = 1; KIRAN_AT_TOP_RIGHT = 2;
    KIRAN_AT_LEFT = 3; KIRAN_AT_MIDDLE = 4; KIRAN_AT_RIGHT = 5;
    KIRAN_AT_BOTTOM_LEFT = 6; KIRAN_AT_BOTTOM = 7; KIRAN_AT_BOTTOM_RIGHT = 8;
}

# A menu: its title, or 0, where it is and how wide, the key that opens it, a KIRAN_KEY_*, or 0, and whether it is
# `open` when the level begins. `begun` is its own: 1 once that was looked at.
struct KiranMenu { title: Str; at; width: f32; opens; open; begun; }

# What is on a menu. `does` is what happens when a button is pressed, or 0 when that is only told. `sets` is the value
# that a slider moves between `from` and `to`, or that a tick makes 1 or 0.
struct KiranButton { says: Str; does: Str; }

struct KiranSlider { says: Str; sets: Str; from: f32; to: f32; }

struct KiranTick { says: Str; sets: Str; }

# Somebody has pressed a button, moved a slider or set a tick: `entity` is that, and `menu` what it is on. An event.
struct KiranPressed { entity; menu; }

# How many menus can be open one behind the other.
const KIRAN_MENUS_DEEP = 8;

# What is open: `deep` menus, of which the last is seen. `waited` is 1 when the game was paused before, and goes on
# being so. `asks` is 1 when this level is to begin anew and 2 when it is to be another one, whose file is `level`.
# `changed` is one more with everything that opens or closes, and `fresh` 1 when that was in this frame, so that the key
# that has opened a menu doesn't close it as well. A resource.
struct KiranMenus { open: i64[KIRAN_MENUS_DEEP]; deep; waited; asks; level: Str; changed; fresh; }

# Gives the texts of a text back.
fn kiran_caption_drop(c: *KiranCaption): i64

# Gives the texts of a menu back.
fn kiran_menu_drop(m: *KiranMenu): i64

# Gives the texts of a button back.
fn kiran_button_drop(b: *KiranButton): i64

# Gives the texts of a slider back.
fn kiran_slider_drop(s: *KiranSlider): i64

# Gives the texts of a tick back.
fn kiran_tick_drop(t: *KiranTick): i64

# The menu that is open and seen, or KIRAN_ENTITY_NONE.
fn kiran_menu_open_now(w: *KiranWorld): i64

# Opens a menu, on top of the one that is open. The game waits from now on. `Ok` with 1, or with 0 for an entity that
# has no KiranMenu, for one that is open already, and when KIRAN_MENUS_DEEP are. `Err` without memory.
fn kiran_menu_open(w: *KiranWorld, entity, err: *KiranError): Result

# Closes the menu that is seen, for 0, so that the one behind it is seen again; or all of them, for 1. Once none is open
# any more the game goes on, unless it was paused before. Returns how many are still open.
fn kiran_menu_close(w: *KiranWorld, all): i64

# The menu that is called so, by its id or its name in the level, or KIRAN_ENTITY_NONE.
fn kiran_menu_find(w: *KiranWorld, called: Str): i64

# Whether a menu has asked for a level: 1 for this one anew, 2 for another one, whose file is kiran_level_asked_file,
# and else 0. Who plays the levels looks after each frame, and begins it with a world of its own.
fn kiran_level_asked(w: *KiranWorld): i64

# The file of that other level, or 0.
fn kiran_level_asked_file(w: *KiranWorld): Str

# Presses a button, as the mouse does: it is told, and does what it does. So a script or a test can press one as well.
# `Ok` with 1, or with 0 for who is no button. `Err` without memory, or when there is no such menu.
fn kiran_menu_press(w: *KiranWorld, entity, err: *KiranError): Result

# Moves a slider to x, or sets a tick to 1 or 0, as the mouse does. `Ok` with 1, or with 0 when it stood there already,
# and for who is neither. `Err` without memory.
fn kiran_menu_set(w: *KiranWorld, entity, x: f64, err: *KiranError): Result
```

## grading

The look of a whole picture: how bright it is, how colourful, how hard. What a game or a level sets,
and nothing else; who does something with it is the renderer (soorat.cyr) and, for pictures in memory, tones.cyr.

```cyrius
var evening: KiranColorGrading;
kiran_grading_init(&evening);
evening.exposure = f32_from(-0.5);
kiran_set(world, camera, &evening, &err)?;            # for what this camera sees, or
kiran_set_resource(world, &evening, &err)?;           # for all cameras that have none of their own
```

```cyrius
# How a picture is changed. `exposure` is in stops, from -5 to 5: each doubles the light, and -1 halves it.
# `hue_shift` turns all colours by so many degrees. `saturation` is how much of the colours there is: 0 is grey, and 1
# is as before. `vibrance` adds to pale colours more than to strong ones. `brightness` is added, from -1 to 1.
# `contrast` is how far apart bright and dark are, and 1 is as before. `vignette` darkens the corners, and 0 doesn't.
struct KiranColorGrading {
    exposure: f32; hue_shift: f32; saturation: f32; vibrance: f32; brightness: f32; contrast: f32; vignette: f32;
}

# Leaves a picture as it is.
fn kiran_grading_init(g: *KiranColorGrading): i64

# Whether it leaves a picture as it is.
fn kiran_grading_is_neutral(g: *KiranColorGrading): i64
```

## render

What is to be drawn: pictures, meshes, and from which camera, for whatever it is that draws.

```cyrius
r.renderer_begin(&err)?;
r.renderer_submit(KiranDrawCamera(camera), &err)?;
r.renderer_submit(KiranDrawMesh(mesh), &err)?;
r.renderer_end(&err)?;
```

`r` is a KiranRenderer. The one here, KiranNullRenderer, draws nothing and remembers what it was told: for tests,
and for a server that has no screen. The one for a graphics card is in the bundle for rendering.

```cyrius
# The window that a renderer draws in, and how. The title is the game's.
struct KiranRenderConfig { width: u32; height: u32; vsync: bool; fullscreen: bool; title: Str; }

# A window of 1280 by 720 with the name Kiran, that waits for the screen.
fn kiran_render_config_init(c: *KiranRenderConfig): i64

# A picture on the screen: which one, where, how large, turned by so many radians, and what its colours are multiplied
# by, red, green, blue and how solid it is.
struct KiranSprite {
    texture_id: u64; x: f32; y: f32; width: f32; height: f32; rotation: f32; color: f32[4];
}

# A mesh in the world: which one, where, as a matrix column after column, and of what material.
struct KiranMesh { mesh_id: u64; transform: f32[16]; material_id: u64; }

# A colour: how much red, green and blue, and how solid it is, from 0 to 1.
struct KiranColor { red: f32; green: f32; blue: f32; solid: f32; }

# A light in the world: what it is, where, and into which direction it shines, if it does that.
struct KiranLit { light: KiranLight; position: HVec3f; direction: HVec3f; }

# What the sky gives, a resource for whoever makes one: the bundle for weather, or a game. `sun` shines on a world that
# has no sun of its own, `color` is behind everything, and `ambient` is how much light comes from all sides. `look` says
# what these are where somebody is, or is 0: a function `fn(world: *KiranWorld, place: *f32, sky: *KiranSky)`, which is
# called for the place of the camera, in each frame.
struct KiranSky { sun: KiranLit; color: KiranColor; ambient: f32; look; }

# The shapes of a KiranGizmos, `shapes`, which has to stay as it is until the frame is over.
struct KiranDrawn { shapes; }

# Something to draw. It is a value and takes no memory. Append-only.
enum KiranDraw: union {
    # Fills everything with a colour, see kiran_draw_clear.
    KiranDrawClear(KiranColor) = 1;
    KiranDrawSprite(KiranSprite) = 2;
    KiranDrawMesh(KiranMesh) = 3;
    # From here on the world is seen from this camera.
    KiranDrawCamera(KiranCamera) = 4;
    # A light for this frame.
    KiranDrawLight(KiranLit) = 5;
    # How much light there is everywhere, from all sides.
    KiranDrawAmbient(KiranColor) = 6;
    # A mesh that throws no shadow.
    KiranDrawMeshBare(KiranMesh) = 7;
    # Lines on top of the picture.
    KiranDrawGizmos(KiranDrawn) = 8;
    # How the whole picture looks in this frame. Without one it is as it is.
    KiranDrawGrading(KiranColorGrading) = 9;
}

# Fills everything with this colour.
fn kiran_draw_clear(red: f32, green: f32, blue: f32, solid: f32): KiranDraw

# What a type says to be a renderer. Each frame begins, gets what is to be drawn, and ends. Through a `dyn` it takes
# an error from everybody, and no 0 for who doesn't ask why (L21).
trait KiranRenderer {
    # Gets ready to draw.
    fn renderer_start(self, config: *KiranRenderConfig, err: *KiranError): Result;
    # A frame begins.
    fn renderer_begin(self, err: *KiranError): Result;
    # Draws something in it.
    fn renderer_submit(self, draw: KiranDraw, err: *KiranError): Result;
    # The frame is over, and is shown.
    fn renderer_end(self, err: *KiranError): Result;
    # Gives back all that it has.
    fn renderer_stop(self, err: *KiranError): Result;
}

# A renderer that draws nothing. To read: whether it is `ready`, how many `frames` are over, and what the last one was
# told, `count` of the KiranDraw, see kiran_null_renderer_draw. The rest is its own.
struct KiranNullRenderer { ready; frames; count; in_frame; room; draws; }

# Begins without anything. It takes memory with the first thing that is drawn.
fn kiran_null_renderer_init(r: *KiranNullRenderer): i64

# Gives the memory back.
fn kiran_null_renderer_drop(r: *KiranNullRenderer): i64

# Thing i that the last frame was told, or 0. It stays there until the next frame begins.
fn kiran_null_renderer_draw(r: *KiranNullRenderer, i): *KiranDraw
```

## document

JSON whose numbers may be missing, for the types that 1.1.0 reads so. The compiler has JSON for types
in which all has to be there (ADR 011); these put the frame around its texts together themselves, and read by
bayan's tree. And the opposite: strict reading of what comes from elsewhere.

```cyrius
# A document that is read: its text, where errors go, and the list and the place in it that is looked at, or 0.
struct KiranDoc { text; err: *KiranError; list: cstring; at; }
```

## animation

Which animation somebody plays, and how one goes over into the next.

```cyrius
var a: KiranAnimState;
kiran_anim_init(&a);
var idle = kiran_anim_add(&a, "idle", 0, &err)?;               # clip 0, again and again
var stroke = kiran_anim_add_once(&a, "stroke", 1, 0.8, &err)?; # clip 1, once, 0.8 s long
kiran_anim_connect(&a, idle, stroke, 0.1, "hit", &err)?;       # goes over within 0.1 s
kiran_anim_connect(&a, stroke, idle, 0.2, "rest", &err)?;
...
if (blow == 1) { kiran_anim_set(&a, "hit", 1, &err)?; }
if (kiran_anim_is_over(&a) == 1) { kiran_anim_set(&a, "rest", 1, &err)?; }
kiran_anim_tick(&a, seconds);                                  # once in each frame
kiran_anim_playback(&a, &p);                                   # which clips to show, at which second
```

The clips are whoever draws them has; here they are numbers. Times are added up without any error and rounded where
they are read (ADR 008), so a blend ends in the frame in which its time is over. An animation that plays once stays
at its end, and the next one runs from the moment at which its blend begins (ADR 012).

```cyrius
# An animation: its name, the clip that it shows, how many times as fast, whether it begins again at its end, and how
# many seconds the clip has. That is only needed for one that plays once, and 0 is for not known.
struct KiranAnimNode { name: Str; clip_index: u64; speed: f32; looping: bool; length: f32; }

# From which animation to which, within how many seconds, and what starts it.
struct KiranAnimTransition { from: u64; to: u64; duration: f32; trigger: Str; }

# Something that is on or off, by its name. As JSON it is `["hit",true]`.
struct KiranAnimParam { name: Str; value: bool; }

# A transition and the number of its trigger.
struct KiranAnimWay { way: KiranAnimTransition; param; }

# The animations of somebody. To read and to write: `current` is the one that plays, and `time` how many seconds of it
# have passed, times its speed. The rest is its own. `nodes`, `ways` and `params` are lists with their counts and for
# how many there is room. While one animation goes over into another, `target` is that one's number and `trigger` that
# of the param that started it, both with 1 added and 0 for none; `alpha` how much of it there is, `duration` of the
# blend in seconds, and `target_time` how far it is. `sums` has the exact values behind `time`, behind `target_time`,
# and the age of the blend. All bits 0 is one that is ready.
struct KiranAnimState {
    current; time: f32;
    nodes; count; room; ways; way_count; way_room; params; param_count; param_room;
    target; trigger; alpha: f32; duration: f32; target_time: f32;
    sums: i64[30];
}

# What to show: the clip `clip_index` at `time`, and when `blending` is 1 the clip `blend_index` at `blend_time` as
# well, of which there is `blend_alpha`, from 0 to 1, and the rest of the first. once and blend_once: 1 for a clip
# that is not to begin again. Past its end it shows its last pose.
#
# `sums` has the exact values behind the two times, for a clip that begins again and again: after a week the steps of an
# f32 are as large as a picture is long. They don't count when they are of another time, as in a playback that somebody
# has filled in by hand.
struct KiranAnimPlayback {
    clip_index; time: f32; once; blending; blend_index; blend_time: f32; blend_once; blend_alpha: f32; sums: i64[20];
}

# Begins without any animation. It takes memory with the first one.
fn kiran_anim_init(a: *KiranAnimState): i64

# Gives the memory back.
fn kiran_anim_drop(a: *KiranAnimState): i64

# How many animations there are.
fn kiran_anim_node_count(a: *KiranAnimState): i64

# Animation i, or 0. All of it but its name can be changed. The address is good until one is added.
fn kiran_anim_node(a: *KiranAnimState, i): *KiranAnimNode

# How many transitions there are.
fn kiran_anim_transition_count(a: *KiranAnimState): i64

# Transition i, or 0. All of it but its trigger can be changed. The address is good until one is added.
fn kiran_anim_transition(a: *KiranAnimState, i): *KiranAnimTransition

# Adds an animation that shows this clip again and again: `Ok` with its number, from 0. The first one is what plays at
# the beginning. `Err` without memory, and then nothing has changed.
fn kiran_anim_add(a: *KiranAnimState, name: cstring, clip_index, err: *KiranError): Result

# The same for one that plays once and then stays as it is at its end, `length` seconds after its beginning. With 0
# for a length that is not known, its time goes on, and only what draws it can stop at the end.
fn kiran_anim_add_once(a: *KiranAnimState, name: cstring, clip_index, length: f32, err: *KiranError): Result

# Lets the animation `from` go over into `to` within `duration` seconds, at once for 0, when `trigger` is on. When
# several could, it is the one that was connected first. An animation that isn't there never comes, but it may be
# added later. `Err` without memory, and then nothing has changed.
fn kiran_anim_connect(a: *KiranAnimState, from, to, duration: f32, trigger: cstring, err: *KiranError): Result

# Turns something on, or off for 0, by its name. It stays so, and what has started a transition is off once that is
# over. `Err` for a new name without memory; one that a transition has never needs any.
fn kiran_anim_set(a: *KiranAnimState, name: cstring, on, err: *KiranError): Result

# Whether it is on. What nobody has turned on is off.
fn kiran_anim_is_set(a: *KiranAnimState, name: cstring): i64

# Lets `dt` seconds pass. A transition whose trigger is on begins now, unless there is a blend already, and ends once
# its time is over; both can happen in the same frame, but no second one begins in it. A time below 0, or one that is
# no number or has no end, counts as 0.
fn kiran_anim_tick(a: *KiranAnimState, dt: f32): i64

# What to show now. Without any animation it is clip 0.
fn kiran_anim_playback(a: *KiranAnimState, out: *KiranAnimPlayback): i64

# The name of the animation that plays, or "". While there is a blend that is still the old one.
fn kiran_anim_name(a: *KiranAnimState): cstring

# Whether one animation is going over into another.
fn kiran_anim_is_blending(a: *KiranAnimState): i64

# Whether the animation that plays is at its end: only for one that plays once, and whose length is known.
fn kiran_anim_is_over(a: *KiranAnimState): i64

# The animations and where they are as JSON: `Ok` with a Str in the memory of `al`, `Err` without memory. A number
# that is none, or has no end, is `null`.
fn kiran_anim_to_json(a: *KiranAnimState, al, err: *KiranError): Result

# Begins `a` with what the JSON `text` says: `Ok` with how many animations it has. `Err` when it is no JSON, or what
# it says is wrong, which is told, or without memory; then `a` is not begun.
fn kiran_anim_from_json(a: *KiranAnimState, text: Str, err: *KiranError): Result
```

## gizmos

Shapes that show what a game knows, while it is made: how far somebody can hear, where a ray has gone,
which box was hit. They are lines on top of the picture, and are there for one frame.

```cyrius
kiran_gizmos_clear(g);                                 # at the beginning of each frame
...
kiran_gizmos_sphere(g, &place, 5.0, &red, &err)?;      # from wherever something is worth seeing
```

A resource of the world, so that every system can draw. What draws the game takes them from there.

```cyrius
# From `a` to `b`.
struct KiranLine { a: HVec3f; b: HVec3f; color: KiranColor; }

# The edges of a box along the axes, from its least corner to its greatest.
struct KiranWireBox { min: HVec3f; max: HVec3f; color: KiranColor; }

# A ball around `center`.
struct KiranWireSphere { center: HVec3f; radius: f32; color: KiranColor; }

# From `origin` so far into this direction, whose length is 1.
struct KiranRay { origin: HVec3f; direction: HVec3f; length: f32; color: KiranColor; }

# A small cross at `position`, of this size.
struct KiranCross { position: HVec3f; size: f32; color: KiranColor; }

# One of them. It is a value and takes no memory.
enum KiranGizmo: union {
    KiranGizmoLine(KiranLine) = 1;
    KiranGizmoBox(KiranWireBox) = 2;
    KiranGizmoSphere(KiranWireSphere) = 3;
    KiranGizmoRay(KiranRay) = 4;
    KiranGizmoPoint(KiranCross) = 5;
}

# The shapes of this frame, `count` of them; see kiran_gizmo. The rest is its own.
struct KiranGizmos { count; room; list; }

# Begins without any. It takes memory with the first shape, and keeps it from frame to frame.
fn kiran_gizmos_init(g: *KiranGizmos): i64

# Gives the memory back.
fn kiran_gizmos_drop(g: *KiranGizmos): i64

# How many shapes there are.
fn kiran_gizmos_count(g: *KiranGizmos): i64

# Shape i, in the order in which they were drawn, or 0. The address is good until another one is drawn.
fn kiran_gizmo(g: *KiranGizmos, i): *KiranGizmo

# Forgets them all, for a new frame.
fn kiran_gizmos_clear(g: *KiranGizmos): i64

# Adds one: `Ok` with how many there are, `Err` without memory.
fn kiran_gizmos_draw(g: *KiranGizmos, one: KiranGizmo, err: *KiranError): Result

# Draws a line from `a` to `b`. This and those below answer as kiran_gizmos_draw does.
fn kiran_gizmos_line(g: *KiranGizmos, a: *HVec3f, b: *HVec3f, color: *KiranColor, err: *KiranError): Result

# Draws the edges of a box.
fn kiran_gizmos_box(g: *KiranGizmos, min: *HVec3f, max: *HVec3f, color: *KiranColor, err: *KiranError): Result

# Draws a ball.
fn kiran_gizmos_sphere(g: *KiranGizmos, center: *HVec3f, radius: f32, color: *KiranColor, err: *KiranError): Result

# Draws a ray from `origin`, `length` into a direction of length 1.
fn kiran_gizmos_ray(g: *KiranGizmos, origin: *HVec3f, direction: *HVec3f, length: f32, color: *KiranColor,
    err: *KiranError): Result

# Draws a small cross at a point.
fn kiran_gizmos_point(g: *KiranGizmos, position: *HVec3f, size: f32, color: *KiranColor, err: *KiranError): Result
```

## profiler

How long frames take, and the systems in them, for a line on the screen or for whoever looks for what
is slow.

```cyrius
kiran_profiler_begin(p);
kiran_profiler_time(p, "physics", &physics);           # or kiran_profiler_record, with what was measured
kiran_profiler_end(p);
...
var text = kiran_profiler_text(p, kiran_entity_count(w), al, &err)?;     # FPS: 60 | Frame: 16.67ms | ...
```

Times are whole nanoseconds, of a clock that only goes forwards. What is worked out from them is rounded once.

```cyrius
# A system: its name, and its average in nanoseconds, of which a new frame counts for a tenth and all earlier ones for
# the rest; -1 until a frame with it is over. `mean` is that average, unrounded.
struct KiranProfiled { name: Str; average; mean: KiranWide; }

# How long a system took in this frame: its name, and the number of the KiranProfiled.
struct KiranTiming { name: Str; nanoseconds; system; }

# The times of frames. To read: how many `frames` are over, and how many of them were slow, `slow_frames`. The rest is
# its own. `history` is a ring with the last frames, `room` at most and `held` by now, the oldest at `oldest` once it
# is full; `sum` is that of all in it. A frame is slow past `limit` nanoseconds, and `slow_ms` is what that comes from.
struct KiranProfiler {
    frames; slow_frames;
    history; room; held; oldest; sum;
    slow_ms: f64; limit;
    started; start;
    systems; system_count; system_room; timings; timing_count; timing_room;
}

# Begins with room for 120 frames, of which those are slow that take longer than a 60th of a second. Returns 1, or 0
# without memory.
fn kiran_profiler_init(p: *KiranProfiler): i64

# The same for the last `history` frames, at least 1, and with another limit in milliseconds. One below 0, or one that
# is no number, is a 60th of a second.
fn kiran_profiler_init_with(p: *KiranProfiler, history, slow_ms: f64): i64

# Gives the memory back.
fn kiran_profiler_drop(p: *KiranProfiler): i64

# A frame begins, and forgets what the systems took in the one before.
fn kiran_profiler_begin(p: *KiranProfiler): i64

# Notes that the system `name` took so many nanoseconds in this frame; below 0 counts as 0. Returns 1, or 0 when there
# is no memory for it: only a new name needs any, and a frame with more systems than any before.
fn kiran_profiler_record(p: *KiranProfiler, name: cstring, nanoseconds): i64

# Calls `what`, a function or a closure without arguments, and notes what it took under this name. Returns what that
# returns.
fn kiran_profiler_time(p: *KiranProfiler, name: cstring, what): i64

# The frame is over. Returns 1, or 0 and does nothing when none has begun.
fn kiran_profiler_end(p: *KiranProfiler): i64

# How long the last frames took on average, in nanoseconds, or 0 before the first one is over.
fn kiran_profiler_average(p: *KiranProfiler): i64

# How many of them there were in a second, on average, or 0.
fn kiran_profiler_fps(p: *KiranProfiler): f64

# How long the longest of them took, in nanoseconds, or 0.
fn kiran_profiler_worst(p: *KiranProfiler): i64

# How many systems there are.
fn kiran_profiler_system_count(p: *KiranProfiler): i64

# System i with its average, in the order in which they first came, or 0. The address is good until a new one comes.
fn kiran_profiler_system(p: *KiranProfiler, i): *KiranProfiled

# The average of the system of this name in nanoseconds, or -1 when no frame with it is over.
fn kiran_profiler_system_average(p: *KiranProfiler, name: cstring): i64

# How many systems have been noted in this frame, or in the last one while no other has begun.
fn kiran_profiler_timing_count(p: *KiranProfiler): i64

# Number i of them, in their order, or 0. The address is good until the next one is noted.
fn kiran_profiler_timing(p: *KiranProfiler, i): *KiranTiming

# How long a frame may take until it is slow, in milliseconds.
fn kiran_profiler_slow_limit(p: *KiranProfiler): f64

# How many of 100 frames were slow, of all since the beginning.
fn kiran_profiler_slow_percent(p: *KiranProfiler): f64

# A few lines for the screen: `Ok` with a Str in the memory of `al`, `Err` without memory.
#
#     FPS: 60 | Frame: 16.67ms | Worst: 17.12ms | Entities: 42
#     Systems:
#       physics 0.500ms
#     Slow: 3 (0.5%)
#
# Each number is rounded once, from the nanoseconds, and a half goes up (C48).
fn kiran_profiler_text(p: *KiranProfiler, entities, al, err: *KiranError): Result
```

## assets

The files that a game uses: a number for each, what kind it is, how large, and whether it has changed.

```cyrius
var brick = kiran_assets_register_auto(&assets, "textures/brick.png", &err)?;
...
var changed = kiran_assets_poll(&assets);              # now and then: a vec of their numbers
```

A path is kept in its plain form: `textures/./brick.png` and `textures//brick.png` are the file textures/brick.png.

```cyrius
# What a file is. As JSON it is its name, `"Texture"`.
enum KiranAssetKind {
    KIRAN_ASSET_TEXTURE = 1;
    KIRAN_ASSET_SOUND = 2;
    KIRAN_ASSET_SCENE = 3;
    KIRAN_ASSET_SHADER = 4;
    KIRAN_ASSET_MODEL = 5;
    KIRAN_ASSET_SCRIPT = 6;
    KIRAN_ASSET_OTHER = 7;
}

# The number that no asset has. Those of assets begin with 1, and are never used again. As JSON it is a number.
const KIRAN_NO_ASSET = 0;

# An asset. To read: its number, its path, its kind, how many bytes its file had at the last look, 0 when it wasn't
# there, and whether that look found it `changed`. `time` and `stamp` are what the file had then, or -1.
struct KiranAsset { handle; path: Str; kind: KiranAssetKind; size; changed; time; stamp; }

# The assets. `list` is a vec of the KiranAsset by their numbers, `by_path` finds them, and `changed` is what the last
# look returned, with room for all.
struct KiranAssets { list; by_path; changed; }

# Begins without any. Returns 1, or 0 without memory.
fn kiran_assets_init(r: *KiranAssets): i64

# Gives the memory back.
fn kiran_assets_drop(r: *KiranAssets): i64

# The kind of a file by the ending of its name, "png" or "PNG", without the point. A scene is a CYML or a TOML file
# (ADR 010). KIRAN_ASSET_OTHER for one that is not known.
fn kiran_asset_kind_of(ending: cstring): i64

# The same for a whole path. A name that only begins with a point, like .gitignore, has no ending.
fn kiran_asset_kind_of_path(path: cstring): i64

# Gives a file a number and looks after it from now on, also when it isn't there yet: `Ok` with the number, the same as
# before for a file that has one. The path has to stay in the working directory (kiran_asset_path_check). `Err` if not,
# without memory, or for a kind that there isn't.
fn kiran_assets_register(r: *KiranAssets, path: cstring, kind, err: *KiranError): Result

# The same, with the kind that the ending of the name says.
fn kiran_assets_register_auto(r: *KiranAssets, path: cstring, err: *KiranError): Result

# The number of the file at `path`, or KIRAN_NO_ASSET.
fn kiran_assets_find(r: *KiranAssets, path: cstring): i64

# The asset with this number, or 0. It stays where it is.
fn kiran_asset(r: *KiranAssets, handle): *KiranAsset

# How many there are.
fn kiran_assets_count(r: *KiranAssets): i64

# The number of the next asset of this kind behind number `after`, or KIRAN_NO_ASSET when there is none:
#
#     for (var h = kiran_assets_next(r, kind, 0); h != 0; h = kiran_assets_next(r, kind, h)) { ... }
fn kiran_assets_next(r: *KiranAssets, kind, after): i64

# How many bytes all of them have together.
fn kiran_assets_size(r: *KiranAssets): i64

# Looks at all of them. Returns a vec with the numbers of those that have changed since the last look, in their order,
# and of those that are there for the first time (C35). A file has changed when its time or its size is another one;
# one that is gone is passed over until it is back. The vec is the registry's, and good until the next look or the next
# file. It needs no memory.
fn kiran_assets_poll(r: *KiranAssets): i64

# Whether the last look found it changed.
fn kiran_asset_is_changed(r: *KiranAssets, handle): i64
```

## loader

Files that are read a few in each frame, so that a game with many of them doesn't stand still.

```cyrius
kiran_loader_add(&loader, brick, "textures/brick.png");
...
kiran_loader_poll(&loader, 2);                         # in each frame: reads two at most
for (var one = kiran_loader_take(&loader); one != 0; one = kiran_loader_take(&loader)) {
    if (one.status == KIRAN_LOAD_READY) { ... }        # one.data, one.size
    kiran_load_free(one);
}
```

Each file is read whole, and by the thread that asks: one that is large takes its time. kiran_loader_poll_in lets the
threads of a KiranJobs read them instead, and the game goes on meanwhile.

```cyrius
# How many bytes a file may have: 256 MiB.
const KIRAN_ASSET_MOST = 0x10000000;

# How far a file is.
enum KiranLoadStatus {
    KIRAN_LOAD_PENDING = 1;
    # Being read by another thread.
    KIRAN_LOAD_LOADING = 2;
    KIRAN_LOAD_READY = 3;
    KIRAN_LOAD_FAILED = 4;
}

# A file that is wanted: the number of its asset, or whatever else the game knows it by, and its path. Once it is
# KIRAN_LOAD_READY its `size` bytes are at `data`, and when it has KIRAN_LOAD_FAILED `error` says why, see
# kiran_load_error. `next` is the loader's, and so are `work`, a _KiranLoadWork for both threads, and `code`, what came
# of it.
struct KiranLoad { handle; path: Str; status: KiranLoadStatus; data; size; next; work; code; error: KiranError; }

# Files that are wanted, from `first` to `last`, and those that are done, in the order in which they were asked for.
struct KiranLoader { first; last; pending; done_first; done_last; done; }

# Begins without any.
fn kiran_loader_init(l: *KiranLoader): i64

# Gives the memory back, also of what nobody has taken.
fn kiran_loader_drop(l: *KiranLoader): i64

# Gives back a file that was taken, with its bytes. Whoever wants to keep these sets `data` to 0, and calls fl_free for
# them later. One that is being read is given back once it is.
fn kiran_load_free(one: *KiranLoad): i64

# Asks for the file at `path`. Returns 1, or 0 without memory. Whether the path is a right one is seen when it is read.
fn kiran_loader_add(l: *KiranLoader, handle, path: cstring): i64

# Reads the next files, `most` at most, in the order in which they were asked for. A path that leads out of the working
# directory fails, and so does what is no ordinary file, or has more than KIRAN_ASSET_MOST bytes. Returns how many are
# done by this, read or failed.
fn kiran_loader_poll(l: *KiranLoader, most): i64

# Like kiran_loader_poll, but the threads of `p` read the files, `most` at a time at most, and this waits for none:
# call it in each frame. They are done in the order in which they were asked for, also when a later one was quicker.
# Returns how many have become done by this. Without threads it reads `most` of them itself.
fn kiran_loader_poll_in(l: *KiranLoader, p: *KiranJobs, most): i64

# Takes the next file that is done, for kiran_load_free, or 0.
fn kiran_loader_take(l: *KiranLoader): *KiranLoad

# Why a file couldn't be read: `there is no such file: textures/brik.png`. "" for one that could.
fn kiran_load_error(one: *KiranLoad): cstring

# How many files are still to be read.
fn kiran_loader_pending(l: *KiranLoader): i64

# How many are done and wait to be taken.
fn kiran_loader_done(l: *KiranLoader): i64

# Whether there are any still to be read.
fn kiran_loader_is_busy(l: *KiranLoader): i64
```

## preprocess

What is done to a game's files before it runs: textures are made smaller, meshes quicker to draw.

```cyrius
var texture = KiranCompress { str_from("bc7"), 80 };
kiran_pipeline_add(&p, KIRAN_ASSET_TEXTURE, KiranStepCompressTexture(texture), &err)?;
kiran_pipeline_add(&p, KIRAN_ASSET_TEXTURE, KiranStepGenerateMipmaps(), &err)?;
var done = kiran_pipeline_run(&p, KIRAN_ASSET_TEXTURE, &bytes, al, &err)?;
```

This is the list of steps, and what a build writes down about them. No step changes a file yet: 1.1.0 had none that
did. The two for textures are hada's work, once it is in the engine.

A program makes its pipeline once, or reads it, and keeps it: what is in it is the heap's for good (ADR 011).

```cyrius
# A texture's format, as whoever compresses it calls it, and how good it has to be, from 0 to 100.
struct KiranCompress { format: Str; quality; }

# A command for whoever builds. kiran runs none.
struct KiranCustom { command: Str; }

# A step. As JSON it is `"OptimizeMesh"`, or `{"CompressTexture":{"format":"bc7","quality":80}}`.
enum KiranPreprocessStep: union {
    # Packs a texture for the graphics card.
    KiranStepCompressTexture(KiranCompress) = 1;
    # Puts the triangles of a mesh into the order that is drawn quickest.
    KiranStepOptimizeMesh() = 2;
    # Makes the smaller versions of a texture, for what is far away.
    KiranStepGenerateMipmaps() = 3;
    # Leaves out animations that nobody plays.
    KiranStepStripAnimations() = 4;
    KiranStepCustom(KiranCustom) = 5;
}

# A step and the kind of assets that it is for. As JSON it is `["Texture","GenerateMipmaps"]`.
struct KiranPipelineStep { kind: KiranAssetKind; step: KiranPreprocessStep; }

# Steps in the order in which they are done. `KiranPipeline_from_json_str` reads what `KiranPipeline_to_json` writes,
# and refuses what _kiran_pipeline_check does.
struct KiranPipeline { steps: Vec<KiranPipelineStep>; }

# Begins without any step. Returns 1, or 0 without memory.
fn kiran_pipeline_init(p: *KiranPipeline): i64

# Adds a step for assets of this kind, behind the others: `Ok` with how many there are. Its texts have to stay as they
# are. `Err` for a kind or a quality that there isn't, or without memory.
fn kiran_pipeline_add(p: *KiranPipeline, kind, step: KiranPreprocessStep, err: *KiranError): Result

# How many steps there are.
fn kiran_pipeline_count(p: *KiranPipeline): i64

# Step i with its kind, or 0.
fn kiran_pipeline_step(p: *KiranPipeline, i): *KiranPipelineStep

# Which step comes next for assets of this kind, behind step `after`, or -1:
#
#     for (var i = kiran_pipeline_next(p, kind, -1); i >= 0; i = kiran_pipeline_next(p, kind, i)) { ... }
fn kiran_pipeline_next(p: *KiranPipeline, kind, after): i64

# The bytes of a file.
struct KiranBytes { data; size; }

# Takes the bytes of an asset through the steps for its kind: `Ok` with a vec of what was done, a line for each as a
# Str, `compress_texture(bc7, q=80)`. All of that is in the memory of `al`. For now the bytes stay as they are, see
# above. `Err` without memory.
fn kiran_pipeline_run(p: *KiranPipeline, kind, bytes: *KiranBytes, al, err: *KiranError): Result
```

## log

What kiran tells while it runs, on the stdlib's sakshi. The whole file is compiled only with
`-D KIRAN_LOGGING`: without it kiran has no trace of logging, and needs no sakshi.

An event is one line, as raasta and pravash have it: where it comes from, what it says, and its values.

```cyrius
kiran::world: the time of this frame is no number, 0 is used dt=NaN
```

Whoever has one to tell writes, between `#ifdef KIRAN_LOGGING` and `#endif`:

```cyrius
var e: KiranEvent;
_kiran_event(&e, SK_WARN, "kiran::world", "the time of this frame is no number, 0 is used");
_kiran_event_f64(&e, "dt", dt);
_kiran_event_end(&e);
```

Levels are sakshi's: SK_ERROR, SK_WARN, SK_INFO, SK_DEBUG and SK_TRACE, and sakshi_set_level says which pass. The
line is on the stack, so any thread may tell one. A line for a person is cut by sakshi at 256 bytes with its time; a
hook (sakshi_set_emit_hook) gets all of it.

```cyrius
# An event that is being put together. `on` is 0 when its level does not pass, and then nothing else is done.
struct KiranEvent { level; on; text: KiranText; line: u8[_KIRAN_EVENT_LINE]; }
```
