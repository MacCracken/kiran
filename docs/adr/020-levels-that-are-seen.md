# 020 — kiran draws all that is visible

**Status**: Accepted (the maintainer decided on what it does, 2026-12-30)
**Date**: 2026-12-30. Changed the same day, when soorat 2.4.0 could do what kiran had done itself: see the end

## Context

1.1.0 has a renderer on soorat that draws nothing. A game hands it meshes and pictures by number, and it keeps them in a list. What the numbers mean, how a file becomes a mesh, where the light comes from and how a figure moves is left to the game, and nothing in kiran says so. An entity has a material and a light with a number, and neither is ever looked at.

soorat is ported, and draws on a graphics card. When this was decided it read `.glb` files as well, but gave only the shapes, and had no pipeline for figures that bones bend.

## Decision

**One call for each frame draws all that is visible in a world** (the maintainer).

```
kiran_stage_start(world, &err)?;                          # before levels are spawned
...
kiran_stage_draw(world, renderer, 1280, 720, &err)?;      # once in a frame
```

- **What is seen is what entities have**: a `KiranModel` (a `.glb` or `.gltf` file, or a box, ball, cylinder or plane of one metre), a `KiranPicture` on the screen, a `KiranLight`, a `KiranView` for a camera, a `KiranMaterial` for a surface of its own, a `KiranAnimState` for how a figure moves; and the lines of a `KiranGizmos`. A game can hide one, let it have no shadow, turn off all shadows, and put a `KiranCamera` of its own into the world.
- **A level says the same in five words**: `model`, `picture`, `light`, `camera` and `film`. `kiran check` knows their mistakes. **Prefabs can have them too**, as defaults, like a `material`: a tree or a street lamp is written once, and an entity that says `model` itself has its own. Whether that comes for sounds, bodies and rooms as well is left open.
- **`light_intensity` is a white lamp where the entity is.** A lamp of 1 makes a white wall one metre away as bright as white gets, and so does a sun of 1. A level without any light has soft daylight from above, so that nobody begins in the dark. One with lamps and no sun is dark but for a faint glow.
- **Figures move.** kiran works out where their bones are, and the graphics card bends them, each corner by up to four.
- **Every `KiranRenderer` can be told**, also the one that draws nothing. What a world looks like is worked out without a graphics card and tested there, on three targets.
- **It goes into a window that a game has made with soorat, or into a picture** that can be saved. `kiran-show` is a small viewer, a program of its own, which does either.

### How it is worked out

- **The shelf** (`KiranShelf`) has each file once, however many entities use it. A model's surfaces, pictures and shapes have numbers there, which a `KiranMesh` and a `KiranSprite` name, as in 1.1.0.
- **Where a piece of a model is** is the product of the places of all that it hangs on, and exact until it is rounded once. soorat does the same for the bones of a figure.
- **What one can see through**: glass is drawn last, the farthest first, and all else the nearest first, so that what is hidden costs little. Leaves and fences are cut out where the file says, and so are their shadows. Glass throws none. What is solid is solid, even if its picture says something else, as the specification has it. What is seen from both sides, or in a mirror, is right from there too.
- **On the card**: eight lights, those that matter most from where the camera is; the first sun throws shadows, over all of a level up to 60 metres across, or over what the camera looks at, from near and from far; edges are smooth, as twice as many points are drawn each way.
- **Light from all sides** comes from above more than from below. For its reflections kiran has a table of its own, 2 KB, made by `scripts/oracle/reflections.py` from the published integral, instead of all of prakash.

## Consequences

- **Positive** — A level can be looked at without a line of code: `kiran-show levels/one.cyml`.
- **Positive** — The picture is checked. `scripts/oracle/picture.py` works one out by itself, ray by ray, from the published formulas, and holds it against what the card has drawn: at most 1 of 255 off on sky and ground, and 2 on a ball that is made of triangles.
- **Positive** — A thousand things of two shapes take 5.5 ms of the processor in a frame at 1280 × 720, of which 1 ms is kiran telling the renderer. Twenty figures with 10,000 corners each who all move take 1.7 (`tests/graphics/speed.cyr`).
- **Negative** — Drawing is for Linux, as soorat takes a Wayland window. The rest works everywhere.
- **Negative** — A program that draws can't be built by `cyrius build` alone: mabda's graphics library is written in Rust and is linked by a C compiler. `scripts/graphics.sh` does it.
- **Negative** — Of a skeleton with more than 128 bones the others stand still, as soorat's shader has that many.

## What soorat 2.4.0 changed

At first soorat's reader gave only the shapes of a file, and its pipelines knew neither bones nor more than one surface nor any picture but that of the colour. kiran took the rest from what the reader had left, by private names, bent each corner of a figure itself, and had up to 32 pipelines beside soorat's. All of that was filed in soorat (plan §9, L49 to L56), and since kiran stands on 2.4.0 it is gone, with 280 lines:

- **A file is read as a whole model** by `sr_load_gltf_model`, and all is drawn by `SrModelPipeline`, which takes up to 64 things and 64 figures at a time. For more kiran goes on where the last lot ended.
- **All pictures of a surface are used**: colour, metal and roughness, bumps, shade and glow. A file that says of itself that it is metal is metal.
- **Each surface is on the card once**, also when many entities have one like it, and goes when nobody has shown it for 300 frames.
- **One thing stays kiran's**: what is looked up in the sun's shadows is taken to be nearer to the sun by two points of the shadow's picture, at most 6 cm. Without it the flat sides of a ball throw shadows on each other.

| a frame at 1280 × 720 | processor before | now | until the picture is there, before | now |
|---|---|---|---|---|
| one thing | 0.25 ms | 0.25 ms | 1.5 ms | 1.5 ms |
| a hundred things, as many surfaces | 1.3 | 0.8 | 2.4 | 2.0 |
| a thousand things of two shapes | 6.7 | 5.5 | 12.4 | 7.0 |
| one figure of 10,000 corners | 2.1 | 1.2 | 5.9 | 2.5 |
| twenty of them | 35.8 | 1.7 | 39.7 | 3.3 |

## Shadows of lamps

Added on 2026-12-30, at the maintainer's yes (state.md, row 59), with what soorat 2.4.0 brought for it.

- **A lamp or a spotlight throws shadows when it is told to**: `shadow = true` in its `light`. At first it is off, since it costs time and since a level that is there already should look as it did. A sun always throws one, and `kiran check` says so to whoever writes it there.
- **All of them share one picture** of 4096 points each way, in squares of 512: six for each of the eight lights that a frame has, one for each side of a lamp. A spotlight needs only the first. The picture takes 64 MB on the card, and is made when the first such lamp is seen.
- **A lamp looks only when it has to.** What it is, where it is, and all that throws a shadow within its `max_distance` make up one number; while that is the same, its squares stay as they are. The camera doesn't count, nor what is farther away. So a lamp with an end is cheap in a level where something always moves elsewhere.
- **A lamp may sit in its own bulb**: from inside, a closed shape throws no shadow. One whose surface has two sides does, and needs `shadow = false` in its `model`.
- **Nothing nearer than 5 cm** to a lamp throws a shadow, and a spotlight wider than 170° has none at its edge.
- **It is checked by plane geometry**: for each pixel of a floor, whether one of nine boxes stands between it and the lamp, on all six sides and in a cone. The little distance that the sun's shadows need changes nothing here, so there is none, and shadows begin right where things stand.

| a frame at 1280 × 720, of the processor | without lamps | one | seven | one that moves | seven that move |
|---|---|---|---|---|---|
| a hundred things | 0.79 ms | 0.81 | 0.89 | 1.3 | 4.1 |
| a thousand things of two shapes | 5.7 | 6.2 | 6.8 | 8.2 | 24 |
