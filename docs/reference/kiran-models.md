# kiran-models.cyr

dist/kiran-models.cyr: what is seen of a world, for every renderer: models, figures that move, pictures. It goes behind soorat-gltf.cyr or soorat-gpu-gltf.cyr, sankoch-zlib.cyr and chitra.cyr, and needs no graphics card.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## looks

What is seen of an entity: a model or a simple shape, a picture, and the camera; and how levels say it.
What it has for a surface is a KiranMaterial, and how it shines a KiranLight, both of the core.

```cyrius
var m: KiranModel;
if (kiran_model_init(&m, str_from("models/guard.glb")) == 0) { return 1; }
kiran_set(world, guard, &m, &err)?;
```

```cyrius
model = { source = "models/guard.glb" }                    # the same in a level
model = { shape = "ball" }
```

What draws them is in stage.cyr.

```cyrius
# The simple shapes: each is 1 m large along each axis, with its middle where the entity is. Append-only.
enum KiranShape {
    # None: the model is in a file.
    KIRAN_SHAPE_NONE = 0;
    KIRAN_SHAPE_BOX = 1;
    KIRAN_SHAPE_BALL = 2;
    # It stands along y.
    KIRAN_SHAPE_CYLINDER = 3;
    # It lies, and is seen from above.
    KIRAN_SHAPE_PLANE = 4;
}

# What an entity looks like: a model from the .glb file `source`, whose text is the component's own, or a `shape`.
# When it isn't `visible` it isn't drawn, and it throws a `shadow` in the sun if that is true.
struct KiranModel { source: Str; shape: KiranShape; visible: bool; shadow: bool; }

# A picture on the screen, from the file `source`, whose text is the component's own: `width` times `height` pixels
# large, or as large as it is in the file when they are 0. Its upper left corner is where the entity is, x pixels from
# the left and y from above; its z says which picture lies on which, the greater on the lesser. The entity's turn
# about z turns it about its middle, and its KiranMaterial colours it.
struct KiranPicture { source: Str; width: f32; height: f32; visible: bool; }

# A camera, where the entity is. It looks along the entity's -z, with its y for up, and sees `fov` degrees from above
# to below, from `near` metres to `far`. The first one that is `on` is used.
struct KiranView { fov: f32; near: f32; far: f32; on: bool; }

# Gives its text back, of one that no world has taken.
fn kiran_model_drop(m: *KiranModel): i64

# The same for a picture.
fn kiran_picture_drop(p: *KiranPicture): i64

# The model in this file, visible and with a shadow. Returns 1, or 0 without memory.
fn kiran_model_init(m: *KiranModel, source: Str): i64

# A simple shape instead.
fn kiran_model_shape(m: *KiranModel, shape): i64

# The picture in this file, as large as it is there. Returns 1, or 0 without memory.
fn kiran_picture_init(p: *KiranPicture, source: Str): i64

# A camera that sees 60 degrees, from 10 cm to 1 km.
fn kiran_view_init(v: *KiranView): i64

# Lets the entities of levels look like what the levels say of them from now on: `model`, `picture`, `camera` and
# `grading`.
# Their `light` and `material` the core has already. Whoever draws calls it (kiran_stage_start); a program without a
# screen that wants to know what somebody looks like can as well. `Ok`, or `Err` without memory.
fn kiran_looks_start(w: *KiranWorld, err: *KiranError): Result
```

## models

Reads a model from a .glb or .gltf file, by soorat: its pieces with their surfaces and places, its
pictures, its bones and its movements. It needs no graphics card; what draws a model is in stage.cyr.

```cyrius
var file = kiran_model_load(str_from("models/guard.glb"), &err)?;             # a KiranModelFile
...
kiran_model_unload(file);
```

```cyrius
# How many bytes a file with a model can have, and how many all that comes out of it: a file can describe far more
# than it has.
const KIRAN_MODEL_MOST = 268435456;

# How many bytes of JSON a model can have. Reading them takes up to 30 times as much memory for a moment. In a .gltf
# file that is all of it, also shapes and pictures that are written into it; a .glb file has them behind its JSON.
const KIRAN_MODEL_JSON_MOST = 33554432;

# How many bones all skeletons that bend a model can have together. To pose so many takes some 30 ms.
const KIRAN_MODEL_BONES_MOST = 8192;

# Whether one can see through a surface: append-only.
enum KiranSeeThrough {
    KIRAN_THROUGH_NOT = 0;
    # As far as its colour and its picture say: glass.
    KIRAN_THROUGH_PARTLY = 1;
    # What is less solid than `cut` isn't there, and all else is solid: leaves.
    KIRAN_THROUGH_HOLES = 2;
}

# What the pictures on a surface are of, append-only: its colour; how rough it is, in green, and how much of a metal, in
# blue; which way each point of it looks, its bumps; how much of the light from all sides gets there, in red; and how
# it glows.
enum KiranPictureOf {
    KIRAN_PICTURE_COLOR = 0; KIRAN_PICTURE_METAL = 1; KIRAN_PICTURE_BUMPS = 2; KIRAN_PICTURE_SHADE = 3;
    KIRAN_PICTURE_GLOW = 4;
}

const KIRAN_PICTURES = 5;

# How a picture goes on beyond its edges, append-only: again and again, with its last points, or in a mirror.
enum KiranPictureEdge { KIRAN_EDGE_AGAIN = 0; KIRAN_EDGE_LAST = 1; KIRAN_EDGE_MIRROR = 2; }

# Of what a piece is. `color` and `glow` are its colour and how it glows by itself, `metallic` how much of a metal it is
# and `roughness` how rough, from 0 to 1. `bumps` is how high its bumps are, and `shade` how much its picture of the
# shade counts. `pictures` has a number for each KIRAN_PICTURE_*, which the numbers above are multiplied with, or -1,
# and `edges` a KIRAN_EDGE_* for each. Of a surface with holes only what is at least as solid as `cut` is there. When
# `both` is 1 it is seen from behind as well.
struct KiranModelSurface {
    color: f32[4]; glow: f32[3]; metallic: f32; roughness: f32; bumps: f32; shade: f32; cut: f32;
    through: KiranSeeThrough; both; pictures: i64[KIRAN_PICTURES]; edges: i64[KIRAN_PICTURES];
}

# A piece of a model: `vertices` has soorat's SrVertex3D and `indices` u32s, three for each triangle. `surface` is the
# number of its surface, or -1 when the file doesn't say, and `place` the matrix of where it is in the model. It lies
# between `low` and `high`, before it is put there.
#
# When `skin` isn't -1 it is bent by the bones of that skeleton: `bent` has the same vertices as SrSkinnedVertex3Ds,
# which name four bones each and how much of it each has. `reaches` has six f32s for each of _KIRAN_MODEL_DEEP bones,
# between which corners what it moves lies, and nothing when the first is larger than the fourth; and behind these the
# same for what none of them moves. `first` is the first of its bones among all that a KiranFigure has. Such a piece
# has no place of its own.
struct KiranPiece {
    vertices; vertex_count; indices; index_count; surface; place: f32[16]; low: f32[3]; high: f32[3];
    skin; bent; reaches; first;
}

# A model. `pictures` has two i64s for each: where its bytes are and how many, as a PNG or JPEG file has them.
# `skeletons` has SrSkeletons and `clips` SrAnimationClips, whose joints are those of the first skeleton. `above` has
# for each skeleton a list with a matrix for each bone: that of what it all hangs on which is no bone.
#
# `posed` are the `posed_count` skeletons that bend some piece, two i64s for each: its number, and which of a
# KiranFigure's bones is its first one. All of them have `bones` that can be moved.
struct KiranModelFile {
    limit: i64[8]; pieces; piece_count; surfaces; surface_count; pictures; picture_count;
    skeletons; skeleton_count; clips; clip_count; above; posed; posed_count; bones;
}

# Piece i of a model.
fn kiran_model_piece(m: *KiranModelFile, i): *KiranPiece

# Surface i of it.
fn kiran_model_surface(m: *KiranModelFile, i): *KiranModelSurface

# Gives a model back.
fn kiran_model_unload(m: *KiranModelFile): i64

# How many bones skeleton i of a model has, of those that can be moved.
fn kiran_model_bones(m: *KiranModelFile, i): i64

# Reads a model from the `len` bytes at `bytes`, which aren't needed any more afterwards; `name` is for the error.
# `Ok` with a *KiranModelFile for kiran_model_unload; `Err` with KIRAN_ERR_FILE for what is no model or a broken one,
# with why, or without memory.
fn kiran_model_read(bytes, len, name: Str, err: *KiranError): Result

# Reads a model from its file, which has to be in the working directory, as every asset (kiran_asset_path_check).
# Answers as kiran_model_read does.
fn kiran_model_load(path: Str, err: *KiranError): Result

# One of the simple shapes as a model with one piece: `Ok` with a *KiranModelFile, or `Err` without memory.
fn kiran_model_simple(shape, err: *KiranError): Result
```

## figures

Poses a model that has bones: from what a KiranAnimState says is to be shown to where each bone is.
Whoever draws bends the shape by that; soorat does it on the graphics card. This needs no card.

```cyrius
var f = kiran_figure_new(model, &err)?;               # a KiranFigure
kiran_figure_pose(f, &playback);                      # once in a frame
var bones = kiran_figure_bones(f, 0);                 # the matrices that bend piece 0
```

```cyrius
# Somebody with a pose. `one` and `other` have the bones of the first skeleton as two movements have them, if it bends
# something, and `places` has a matrix for each bone of the skeletons that do, one skeleton after the other.
struct KiranFigure { model: *KiranModelFile; one; other; places; }

# Gives it back. The model stays, or may be gone already.
fn kiran_figure_drop(f: *KiranFigure): i64

# Whether a model has bones that bend a piece of it.
fn kiran_model_bends(m: *KiranModelFile): i64

# Somebody of this model, which has to stay as long as they do. `Ok` with a *KiranFigure for kiran_figure_drop, at
# rest, or `Err` without memory.
fn kiran_figure_new(m: *KiranModelFile, err: *KiranError): Result

# Puts somebody into the pose that this says, or at rest for 0. Two movements at a time go over into each other. The
# clips of a file move its first skeleton; others stay at rest. Returns 1, or 0 without memory, and then the pose is
# that of before.
fn kiran_figure_pose(f: *KiranFigure, b: *KiranAnimPlayback): i64

# The matrices of the bones that bend piece i, 16 f32s each, as many as kiran_model_bones says; or 0 for a piece that no
# bone bends. They stay where they are, and the next pose changes them.
fn kiran_figure_bones(f: *KiranFigure, i): i64

# Between which corners piece i lies in this pose, into `low` and `high`: at least, as each corner of it is somewhere
# between where its bones would put it. Returns 1, or 0 for a piece that no bone bends, or that is nowhere that can be
# said.
fn kiran_figure_box(f: *KiranFigure, i, low: *f32, high: *f32): i64
```

## shelf

What is drawn again and again, each once and with a number: the shapes of models, their surfaces, and
pictures. A KiranMesh and a KiranSprite have these numbers, from 1 on, and whoever draws looks here what they mean.

```cyrius
var s: *KiranShelf = kiran_resource_mut<KiranShelf>(world);
var id = kiran_shelf_picture(s, str_from("coin.png"), &err)?;
```

```cyrius
# A shape: `vertices` has soorat's SrVertex3D and `indices` u32s. It lies between `low` and `high`. Each time that it
# has become another one `version` is one more. A place that nobody has any more is 0 all over.
#
# One that bones bend also has its vertices in `bent`, as SrSkinnedVertex3Ds. Somebody who has such a shape in a pose of
# their own has a number of their own, whose `of` is that of the shape, and 0 for all others: `joints` has the
# matrices of their `joint_count` bones, 16 f32s each, `pose` the number of that pose (kiran_shelf_pose), and the rest
# is as for the shape.
struct KiranShelfMesh {
    vertices; vertex_count; indices; index_count; version; low: f32[3]; high: f32[3]; bent; of; joints; joint_count;
    pose;
}

# Why a picture can't be seen, append-only.
enum KiranPictureWhy {
    # It can, or has no bytes.
    _KIRAN_PICTURE_RIGHT = 0;
    # It is of no kind that can be read.
    _KIRAN_PICTURE_UNKNOWN = 1;
    _KIRAN_PICTURE_BROKEN = 2;
    # It is too large, or the others have taken all that there is.
    _KIRAN_PICTURE_NO_ROOM = 3;
    # The graphics card doesn't take it.
    _KIRAN_PICTURE_NO_CARD = 4;
}

# A picture: its pixels, `width` times `height`, each as red, green, blue and how solid it is in a byte, line by line
# from above. `path` is its file, or 0 for one that came with a model, and `model` that of the model, or 0. For one that
# can't be read `pixels` is 0, and `why` says why nobody sees it. When `through` is 1 there are some that aren't quite
# solid. Each time that its number has gone to another picture `version` is one more. `own` is where its pixels are
# when they are the shelf's own.
#
# `short` is 1 when there was only no room for it beside the others, `seen` the round in which an entity has shown it
# last, `kept` 1 for one that the game has fetched itself, which stays, and `gone` 1 for a place that waits for another.
struct KiranShelfPicture {
    path: Str; pixels; width; height; image; through; version; own; why: KiranPictureWhy; model: Str;
    short; seen; kept; gone;
}

# A picture as filters have made it: of which one, by what list of filters, a KiranFilterSaid for each of `many`, its
# number, and in which frame it was asked for last.
struct KiranShelfChanged { of; said; many; id; round; }

# A surface, as a KiranModelSurface is: `pictures` are numbers of the shelf here, or 0. To begin with it is
# kiran_shelf_surface_init's.
struct KiranShelfSurface {
    color: f32[4]; glow: f32[3]; metallic: f32; roughness: f32; bumps: f32; shade: f32; cut: f32;
    through: KiranSeeThrough; both; pictures: i64[KIRAN_PICTURES]; edges: i64[KIRAN_PICTURES];
}

# A model: its file and what came out of it, or 0 when it can't be read, and the first number that its pieces have and
# its `surfaces` surfaces. It takes `bytes`, and the pixels of its pictures `picture_bytes`. `short` is 1 when there was
# no room for all of it beside the others; `seen` and `kept` are as for a picture.
struct KiranShelfModel {
    path: Str; file: *KiranModelFile; mesh; surface; surfaces; bytes; picture_bytes; short; seen; kept;
}

# All of them. To set: how many bytes the pixels of all pictures together can have, `pictures_most`, and all that comes
# out of models, `models_most`. They are KIRAN_SHELF_MOST each at first, and what is there takes `picture_bytes` and
# `model_bytes`. What there is no room for isn't seen.
#
# `meshes`, `pictures` and `models` are vecs of these, and `surfaces` those that stay, behind which there
# are those of a frame: `fixed` says how many stay. `simple` are the simple shapes as models. A resource.
#
# `places` finds the surfaces of a frame by what they are: `place_room` numbers, each with the frame that it is of,
# `round`, in its upper half.
#
# `filter` is a function of the bundle for filters, or 0: for a world, the shelf, an entity and the number of its
# picture it returns the number of the one to show, or 0 with the error (kiran_images_start). `changed` is a vec of
# what came out of that, and `changed_bytes` how much memory that takes, beside `picture_bytes`. `told` is 1 once the
# log has said that there is no room for more of it.
#
# What was let go leaves places for others: `picture_gaps` many among the pictures, and among the surfaces those of
# `gaps`, a vec with the first and how many of each row. `gone` counts what was let go, for whoever has it elsewhere.
# `lacks` is 1 when a picture that is to be seen had no room, 2 when a model had none, or 3, and `again` is 1 when they
# may have it now.
struct KiranShelf {
    pictures_most; models_most; picture_bytes; model_bytes; told; meshes; pictures; models; surfaces; surface_count;
    surface_room; fixed; simple: i64[5]; free;
    places; place_room; round; filter; changed; changed_bytes; poses; picture_gaps; gaps; gone; lacks;
    again;
}

# A surface without any picture: white, no metal, half rough, and solid.
fn kiran_shelf_surface_init(s: *KiranShelfSurface): i64

# How many bytes all pictures of a shelf can have at first, and all of its models: 1 GB. That is as much as 64 pictures
# of 2,048 times 2,048.
const KIRAN_SHELF_MOST = 1073741824;

# An empty one. Returns 1, or 0 without memory.
fn kiran_shelf_init(s: *KiranShelf): i64

# Gives it back, with all that is on it.
fn kiran_shelf_drop(s: *KiranShelf): i64

# The shape with this number, or 0.
fn kiran_shelf_mesh(s: *KiranShelf, id): *KiranShelfMesh

# The picture with this number, or 0, also for one that can't be read.
fn kiran_shelf_pixels(s: *KiranShelf, id): *KiranShelfPicture

# The surface with this number, or 0: then it is white, no metal, and half rough, as a KiranMaterial begins.
fn kiran_shelf_surface(s: *KiranShelf, id): *KiranShelfSurface

# Puts a shape on it, which stays the caller's and has to stay where it is. Returns its number, or 0 without memory.
fn kiran_shelf_add_mesh(s: *KiranShelf, vertices, vertex_count, indices, index_count, low: *f32, high: *f32): i64

# The number of the next pose that somebody takes, for all of their shapes. No two poses have the same.
fn kiran_shelf_pose(s: *KiranShelf): i64

# Puts somebody on it who has shape `of` in a pose of their own, with its number: `joints` are the matrices of their
# bones, which stay the caller's and have to stay where they are. Returns their number, or 0 without memory or for a
# shape that no bone bends.
fn kiran_shelf_add_figure(s: *KiranShelf, of, joints, joint_count, pose, low: *f32, high: *f32): i64

# Takes a shape from it. Its number goes to the next one.
fn kiran_shelf_remove_mesh(s: *KiranShelf, id): i64

# Puts a surface behind the others. Returns its number, or 0 without memory. One that isn't `kept` is gone with the
# next kiran_shelf_begin.
fn kiran_shelf_add_surface(s: *KiranShelf, one: *KiranShelfSurface, kept): i64

# A new frame begins: the surfaces of the last one go.
fn kiran_shelf_begin(s: *KiranShelf): i64

# The number of a surface like this one in this frame, which is put on the shelf if there is none: whoever draws can
# take those of one surface together. Returns 0 without memory.
fn kiran_shelf_surface_like(s: *KiranShelf, one: *KiranShelfSurface): i64

# Puts a picture of the program's own on the shelf, or another one into the place of it, for its number: `pixels`, in
# the memory of `fl_alloc`, which are the shelf's from then on. 0 for a new one. It stays until kiran_shelf_take.
# Returns its number, or 0 without memory, and then they stay the caller's.
fn kiran_shelf_put(s: *KiranShelf, id, pixels, width, height): i64

# Takes such a picture away again. Its number goes to another one.
fn kiran_shelf_take(s: *KiranShelf, id): i64

# The number of the picture in this file, which is read when it is asked for the first time: `Ok` with it. One that
# can't be read has a number as well, of which kiran_shelf_pixels is 0, and the log says why. `Err` without memory.
#
# It stays on the shelf from then on, whether anybody shows it or not, as the game has its number.
fn kiran_shelf_picture(s: *KiranShelf, path: Str, err: *KiranError): Result

# The model in this file, which is read when it is asked for the first time: `Ok` with a *KiranShelfModel. For one
# that can't be read its `file` is 0, and the log says why, once. `Err` without memory.
#
# It stays on the shelf from then on, whether anybody shows it or not, as the game has it.
fn kiran_shelf_model(s: *KiranShelf, path: Str, err: *KiranError): Result

# One of the simple shapes, a KIRAN_SHAPE_*: `Ok` with a *KiranShelfModel, or `Err` for none, or without memory.
fn kiran_shelf_simple(s: *KiranShelf, shape, err: *KiranError): Result
```

## stage

Tells a renderer in each frame what there is to see in a world: from which camera, in which light, the
models, the figures as they move, the pictures, and the lines of a KiranGizmos.

```cyrius
kiran_stage_start(world, &err)?;                      # before levels are spawned
...
kiran_stage_draw(world, renderer, 1280, 720, &err)?;  # once in a frame, when all have moved
```

It needs no graphics card, and works with every KiranRenderer. That for a card is in soorat.cyr.

```cyrius
# How a world is shown. A resource.
#
# To set: `shadows`, whether anything throws any, and `gizmos`, whether there are lines. For `ambient` below 0 the
# light from all sides is what suits the other lights, and for `has_sky` 0 so is the colour behind everything; see
# kiran_stage_sky.
#
# `figures` are those who can be bent, by their entities, `frame` counts what was drawn, and `al` is an arena for what a
# frame needs until it is over. It stays, as each new one would leave 96 bytes behind for good.
#
# `over` is a function of the bundle for menus, or 0: it is called last in each frame, and tells the renderer what is
# over the picture: `over(world, renderer, width, height, err)`, with a *KiranAnyRenderer. Returns 0 or the error.
struct KiranStage { shadows: bool; gizmos: bool; ambient: f32; has_sky; sky: KiranColor; figures; frame; al; over; }

# A renderer, for a function that is called by its address.
struct KiranAnyRenderer { it: dyn KiranRenderer; }

# Somebody who can be bent: of which model, how, and the numbers that their pieces have on the shelf, 0 for one that
# no bone bends. `seen` is the frame in which they were there last.
struct KiranStaged { entity; model: *KiranShelfModel; figure: *KiranFigure; ids; seen; }

# Gives a stage back.
fn kiran_stage_drop(s: *KiranStage): i64

# Lets a world be shown from now on, and the entities of levels look like what the levels say of them. `Ok` with its
# *KiranStage, or `Err` without memory. When only the KiranShelf was taken away it gets a new one, with nothing on it.
fn kiran_stage_start(w: *KiranWorld, err: *KiranError): Result

# The colour that is seen behind everything, from 0 to 1.
fn kiran_stage_sky(s: *KiranStage, red: f32, green: f32, blue: f32): i64

# From which camera a world is seen, on a screen that is so many times as wide as high: from the KiranCamera that the
# game has put into it as a resource, or from the first entity with a KiranView that is on, or from where every camera
# begins. Returns 0 for that, 1 for an entity, and 2 for the game's. kiran_propagate_transforms has to be done.
fn kiran_stage_camera(w: *KiranWorld, aspect: f64, out: *KiranCamera): i64

# Finds a camera that sees all models of a world, from before them, a little from the right and from above, on a
# screen of this size: for a level that has none, or an editor. `Ok` with how many there are, and for none the camera
# is that of the beginning. `Err` without kiran_stage_start, or without memory.
fn kiran_stage_see_all(w: *KiranWorld, width, height, out: *KiranCamera, err: *KiranError): Result

# Lets all models and pictures go that no entity of a world has any more, whether one sees them or not: for a change
# of level, between two frames, when the new one is there, so that what both have isn't read twice. What the game has
# fetched itself stays, by kiran_shelf_model or kiran_shelf_picture. Returns how many bytes that were, and 0 without
# kiran_stage_start.
#
# Without this they stay until there is no more room for others, and then go by themselves, those first that nobody has
# shown for the longest time.
fn kiran_stage_tidy(w: *KiranWorld): i64

# A picture that is to be drawn, and how near it is.
struct KiranStagedPicture { sprite: KiranSprite; z: f32; order; }

# Tells a renderer what there is to see of a world, on a screen of `width` times `height` pixels: one frame, which it
# then shows. Everybody is where they are after kiran_propagate_transforms, which this does itself. `Ok`; `Err`
# without kiran_stage_start, without memory, or with what the renderer says.
#
# A model or a picture that can't be read isn't drawn, and the log says why, once.
fn kiran_stage_draw(w: *KiranWorld, r: dyn KiranRenderer, width, height, err: *KiranError): Result

# The same, but the frame stays open for things of the game's own: whoever calls it adds them with `renderer_submit`,
# and ends the frame with `renderer_end`.
fn kiran_stage_begin(w: *KiranWorld, r: dyn KiranRenderer, width, height, err: *KiranError): Result
```
