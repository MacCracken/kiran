# How to draw a world

What is behind it is in [ADR 020](../adr/020-levels-that-are-seen.md).

## Look at a level

```sh
cyrius deps --features models,rendering
bash scripts/graphics.sh --own programs/show.cyr build/kiran-show
build/kiran-show docs/examples/evening.cyml                          # in a window, on a Wayland desktop
build/kiran-show docs/examples/evening.cyml --picture evening.png    # into a file, without a screen
build/kiran-show models/guard.glb --picture guard.png --time 0.5     # a model, half a second into its first movement
```

`scripts/graphics.sh` needs gcc, objcopy, git and python3, and mabda beside this folder (or where `$MABDA` says) with its graphics library, which mabda's `deps/fetch-wgpu.sh` gets. A program that draws has no `main`: mabda's starter, which is written in C, finds the graphics card and calls `mabda_main(table, card)`.

## Play a level

```sh
cyrius deps --features physics-3d,audio,models,images,rendering,window,menus
bash scripts/graphics.sh --play programs/kiran_play.cyr build/kiran-play
build/kiran-play docs/examples/yard.toml                                          # in a window, on a Wayland desktop
build/kiran-play docs/examples/yard.toml --steps 90 --picture yard.png --silent   # without one: what it looks like then
```

W, A, S, D or the arrows walk, shift runs, space jumps, and the mouse turns whoever has the word `player` ([levels](levels.md#who-is-played-the-core-in-kirans-loop)). When the level has a menu that Escape opens, that comes, and the mouse is free as long as it is there ([levels](levels.md#texts-and-menus-kiran-menus)). Else escape gives the mouse back, a click takes it again, and F11 fills the screen. Another window in front pauses the game. When nothing is heard it says why. What `kiran-play` does is in [`programs/kiran_play.cyr`](../../programs/kiran_play.cyr), to be taken over by a game of one's own, and why in [ADR 038](../adr/038-a-level-that-is-played-in-a-window.md).

## What a level can say

```toml
[[entities]]
name = "Guard"
position = [2, 0, -3]
model = { source = "models/guard.glb" }            # or shape = "box", "ball", "cylinder", "plane"; visible, shadow
material = { color = [0.8, 0.2, 0.2, 1] }          # instead of what the file says

[[entities]]
name = "Sun"
turn = [1, 0, 0, -50]                              # it shines along -z, as a camera looks
light = { of = "sun", intensity = 1, color = [1, 0.95, 0.9] }

[[entities]]
name = "Lamp"
position = [0, 2, 0]
light = { of = "lamp", intensity = 2, max_distance = 10, shadow = true }    # light_intensity = 2 is one in white, without an end or shadows

[[entities]]
name = "Coin"
position = [20, 20, 0]                             # pixels from the upper left corner; z says what lies on what
picture = { source = "coin.png", size = [32, 32] }

[[entities]]
name = "Eye"
position = [0, 2, 6]
camera = { fov = 60, near = 0.1, far = 500 }
grading = { exposure = -0.5, saturation = 0.8 }    # half a stop darker, and paler; also contrast, brightness, vignette, vibrance, hue_shift

[[entities]]
name = "Old map"
position = [60, 20, 0]
filters = ["grayscale", { blur = 2 }, { brightness = 0.1 }]    # in this order, and before what is a table
picture = { source = "map.png" }

[[entities]]
name = "Screen"
position = [0, 2, -8]
film = { source = "intro.mp4", looping = true }    # heard, and not seen yet
```

A model is shown with all that its file says of a surface: colour, metal and roughness, bumps, shade and glow, each as numbers and as a picture, and whether one sees through it. A `material` of the entity goes before all of that.

All of these can be in a prefab as well, for every entity that names it: `docs/examples/evening.cyml` has a tree. An entity's own word goes before its prefab's.

`light = { of = "spot", angle = 40 }` is a cone. A lamp and a spotlight throw shadows with `shadow = true`, and a sun always does. Give such a lamp a `max_distance`: it looks again only when something within it moves. A level without any light has daylight, and one without a camera is seen from where every camera begins, 10 metres in front of the middle.

## In a game

A game lists `lib/soorat-gpu-gltf.cyr`, `kiran-models.cyr` and `kiran-rendering.cyr` behind the core, and for filters `lib/ranga.cyr` and `kiran-images.cyr` between the two. [`tests/graphics/consumer.cyr`](../../tests/graphics/consumer.cyr) is a whole program.

```
kiran_stage_start(world, &err)?;                                   # before levels are spawned
kiran_soorat_init(&r);
kiran_soorat_open(&r, ctx, kiran_resource_mut<KiranShelf>(world), 1280, 720, &err)?;
r.renderer_start(&config, &err)?;
...
kiran_stage_draw(world, &r, 1280, 720, &err)?;                     # each frame
kiran_soorat_save(&r, "picture.png", &err)?;
```

- **Into a window**: `kiran_soorat_open_window` takes an `SrWindow` of soorat's, and `kiran_soorat_resize` tells it of another size. `programs/show.cyr` shows how one is made.
- **Shadows** of one entity: `shadow = false` in its `KiranModel`. Of all: `r.shadows = false`, or `stage.shadows = false` for whatever draws. Those of a lamp: `shadow` in its `KiranLight`, which is false at first.
- **Smooth edges** cost four times as many points: `kiran_soorat_smooth(&r, 0, &err)` does without.
- **The sky and the light from all sides**: `kiran_stage_sky(stage, red, green, blue)`, and `stage.ambient`.
- **A name over a head, or a click**: `kiran_sight_set` with the camera that `kiran_stage_camera` gives, and the size of the picture. Then `kiran_sight_point` says where a place is on it, and `kiran_sight_ray` which way a pixel looks, for `kiran_physics_raycast` ([ADR 036](../adr/036-what-is-under-a-pixel.md)).
- **A camera that goes along behind somebody**: `follow` beside `camera` ([levels](levels.md#whom-a-camera-goes-along-with-the-core-in-kirans-loop)).
- **A camera of the game's**: a `KiranCamera` as a resource goes before those of entities. `kiran_stage_see_all` finds one that sees everything.
- **How the picture looks**: a `KiranColorGrading` on the camera's entity, or as a resource for all cameras.
- **Filters**: `kiran_images_start` in the place of `kiran_stage_start`. The filters are `brightness`, `contrast`, `saturation`, `hue_shift`, `grayscale`, `invert`, `blur`, `sharpen` (with a `radius`), `vignette` and `vibrance`. A picture is filtered when it is first shown, which can take a moment: show it once while the game loads.
- **How bright a frame is**: `kiran_soorat_pixels`, `kiran_pixels_of`, `kiran_histogram_of` and `kiran_histogram_average` ([`tones.cyr`](../../src/tones.cyr) shows how).
- **A change of level**: `kiran_stage_tidy(world)`, once the new level is there and the old one is gone, lets all models and pictures go that no entity has any more, also from the graphics card. Without it they stay, so that whatever comes back needn't be read again, until there is no more room: then those go by themselves that nobody has shown for the longest time. What a game has fetched itself with `kiran_shelf_picture` or `kiran_shelf_model` stays, as the game has its number.
- **How much there can be**: the pixels of all pictures have 1 GB together, which is 64 of 2,048 × 2,048, and all models as much. A large level sets more, before it is spawned: `kiran_resource_mut<KiranShelf>(world).pictures_most` and `.models_most`, in bytes. Of what is to be seen at the same time, that for which there is no room isn't, and the log says so. A picture that is wider than the graphics card takes isn't seen either.
- **Things of the game's own**: `kiran_stage_begin` in the place of `kiran_stage_draw` leaves the frame open. Add what you like with `r.renderer_submit(KiranDrawMesh(m), &err)`, and end it with `r.renderer_end(&err)`. What the numbers in a `KiranMesh` or a `KiranSprite` mean is on the shelf: `kiran_shelf_add_mesh`, `kiran_shelf_surface_like`, `kiran_shelf_picture`.
- **Who can't be shown** is in the log, once for each file, when it is compiled with `-D KIRAN_LOGGING`.

Without a graphics card `dist/kiran-models.cyr` is enough. It stands on `lib/soorat-gltf.cyr`, sankoch-zlib and chitra, and tells a `KiranNullRenderer` or a renderer of your own the same.
