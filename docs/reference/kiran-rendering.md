# kiran-rendering.cyr

dist/kiran-rendering.cyr: the renderer for a graphics card, on Linux. It goes behind soorat-gpu-gltf.cyr and kiran-models.cyr, in a program that scripts/graphics.sh or the like puts together.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## soorat

The renderer for a graphics card, on soorat. It takes what it is told in a frame and draws it: the
models with light and shadow, lines on top, and the pictures.

```cyrius
var r: KiranSooratRenderer;
kiran_soorat_init(&r);
kiran_soorat_open(&r, context, kiran_resource_mut<KiranShelf>(world), 1280, 720, &err)?;
r.renderer_start(&config, &err)?;
...
kiran_stage_draw(world, &r, 1280, 720, &err)?;        # each frame
kiran_soorat_save(&r, "picture.png", &err)?;          # if it is to be kept
```

Without a card, before kiran_soorat_open, it only remembers what it was told, as in 1.1.0. A program that draws is
put together with mabda's C starter, which hands over the card (scripts/graphics.sh, docs/guides/graphics.md).

```cyrius
# What the renderer has on the card of a shape: soorat's SrMesh, of this version.
struct KiranCardMesh { mesh; version; }

# A picture on the card: which one of the shelf and in which version, whether its bytes are plain numbers and no
# colours, what is beyond its edges, soorat's SrTexture, and how many surfaces have it.
struct KiranCardTexture { id; version; plain; edge; texture; used; }

# A surface on the card: what it is, in which versions its pictures are, soorat's SrModelMaterial, its
# KiranCardTextures, and the last frame that it was in.
struct KiranCardPaint {
    surface: KiranShelfSurface; versions: i64[KIRAN_PICTURES]; material; textures: i64[KIRAN_PICTURES]; frame;
}

# All that it has on the card. `target` is the picture that it draws into when there is no window, `size` so many
# times as wide and high as what is shown the models are drawn, 1 or 2, `deep` how far away each point of that is, and
# `flat` the same for the lines.
#
# `meshes` has a KiranCardMesh for each number of the shelf, `paints` and `textures` are vecs of these, and `places`,
# with `place_room` numbers, finds a paint by what it is. `painted` has for each surface of the shelf its paint in
# this frame. `cameras`, `casters` and `draws` are what soorat takes at a time. `poses` says whose bones are in each
# of soorat's places for figures and in which pose, and when that was needed last. `lamps` are the `lamp_count`
# KiranLits of this frame that throw shadows and are no sun, and `which` says the how-many-th of the lights each of them
# is. `atlas` is soorat's picture of their shadows, which is there once somebody has needed it, with places for eight.
# `views` says what the lamp in each place saw when it looked last, as one number, see _kiran_card_view, and `looked`
# how many looked in this frame. `widest` is how many points a picture can have each way, and `gone` how many things had
# been taken from the shelf when the card was last rid of them.
struct KiranCard {
    ctx; widest; shelf: *KiranShelf; width; height; size; format; window; target; frame_buffer; deep; flat; shadow;
    pipe; post; line_pipe; sprite_pipe; pass; images; image_versions; image_room; white; shadow_group;
    around; around_color; around_map; table; lines; order; meshes; paints; textures; places; place_room; painted;
    painted_room; frame; lit; sunlit; cameras; casters; draws; joints; poses: i64[192]; turn;
    atlas; lamps: i64[8]; which: i64[8]; views: i64[8]; lamp_count; looked; gone;
    grading: SrColorGrading;
}

# The renderer. To read: whether it is `ready`, how many `frames` are over, and what the last one was told; see the
# functions below. The rest is its own.
struct KiranSooratRenderer {
    ready; in_frame; frames; config: KiranRenderConfig; clear: KiranColor; has_camera; camera: KiranCamera;
    sprites; meshes; lights; ambient: KiranColor; shapes; card: *KiranCard; shadows: bool;
    grading: KiranColorGrading; blank: SrSprite;
}

# A mesh that is to be drawn, whether it throws no shadow, and the how-many-th it is; and what is worked out for it:
# the box around it in the world, whether the camera sees it, how far it is, whether one sees `through` it as through
# glass, what soorat has of its shape and of its surface, and, for lamps, all of what throws its shadow as one number.
struct KiranQueued { mesh: KiranMesh; bare; order; box: KiranBox; seen; far: f64; through; shape; paint; print; }

# A renderer without a card. Returns 1, or 0 without memory.
fn kiran_soorat_init(r: *KiranSooratRenderer): i64

# Gives it back, and what it has on the card. The window and the card itself stay the program's.
fn kiran_soorat_drop(r: *KiranSooratRenderer): i64

# The same for whoever only reads it.
fn kiran_soorat_config(r: *KiranSooratRenderer): *KiranRenderConfig

# What is behind everything.
fn kiran_soorat_clear_color(r: *KiranSooratRenderer): *KiranColor

# How many pictures there are in this frame, or were in the last one.
fn kiran_soorat_sprite_count(r: *KiranSooratRenderer): i64

# Those as soorat has them, an SrSpriteBatch.
fn kiran_soorat_sprites(r: *KiranSooratRenderer): i64

# How many frames are over.
fn kiran_soorat_frame_count(r: *KiranSooratRenderer): i64

# From where the world is seen, or 0 before anybody has said that. It stays from frame to frame.
fn kiran_soorat_camera(r: *KiranSooratRenderer): *KiranCamera

# How many meshes there are in this frame.
fn kiran_soorat_mesh_count(r: *KiranSooratRenderer): i64

# Mesh i of it, or 0.
fn kiran_soorat_mesh(r: *KiranSooratRenderer, i): *KiranMesh

# A KiranMaterial as soorat has it for the card, in the SrMaterialUniforms at `out`.
fn kiran_material_uniforms(m: *KiranMaterial, out: *SrMaterialUniforms): i64
```

## card

The part of the renderer in soorat.cyr that is on the graphics card: what it has there, and a frame.

A frame goes like this. Each shape and each surface that is new or has become another one goes to the card, and so
do the bones of each figure. Then the sun looks at all that throws a shadow, and notes how far each point is, and so
do the lamps that throw shadows. Then the camera looks: first at what is solid, the nearest first, so that what is
hidden costs little, and then at what one can see through, the farthest first. All that is light so far, as bright as
it comes, and soorat's last step makes colours of it that a screen can show, as the grading says. On top of these go
lines and pictures.

```cyrius
# Lets the renderer draw on a card from now on, into a picture of its own of `width` times `height` pixels. `ctx` is
# the program's GpuContext of mabda, and stays its, and `shelf` has what the numbers of meshes and pictures mean.
# `Err` with KIRAN_ERR_RENDER when the card refuses something, with why.
fn kiran_soorat_open(r: *KiranSooratRenderer, ctx, shelf: *KiranShelf, width, height, err: *KiranError): Result

# The same into a window: an SrWindow that the program has made with soorat, which stays its. Each frame is shown in
# it when it is over.
fn kiran_soorat_open_window(r: *KiranSooratRenderer, ctx, shelf: *KiranShelf, window, err: *KiranError): Result

# Lets the picture be of another size from the next frame on; a window with it. `Err` as kiran_soorat_open.
fn kiran_soorat_resize(r: *KiranSooratRenderer, width, height, err: *KiranError): Result

# Draws the models twice as wide and high as they are shown when `on` is 1, which it is at first: then edges are
# smooth, and there is four times as much for the card to do. `Err` as kiran_soorat_open.
fn kiran_soorat_smooth(r: *KiranSooratRenderer, on, err: *KiranError): Result

# Gives back all that is on the card. The renderer only remembers from then on.
fn kiran_soorat_close(r: *KiranSooratRenderer): i64

# Copies the picture of the last frame into the memory at `out`: 4 bytes for each pixel, red, green, blue and how
# solid, line by line from above; so many times as wide and high as the renderer was opened. Such a picture is what
# kiran_pixels_of (tones.cyr) takes. `Err` without a card, or for a renderer that draws into a window.
fn kiran_soorat_pixels(r: *KiranSooratRenderer, out, err: *KiranError): Result

# Writes the picture of the last frame into a PNG file. `Err` without a card, for a renderer that draws into a window,
# when the file can't be written, or without memory.
fn kiran_soorat_save(r: *KiranSooratRenderer, path: cstring, err: *KiranError): Result
```
