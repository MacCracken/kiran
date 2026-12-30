# 020 — kiran draws all that is visible

**Status**: Accepted (the maintainer decided on what it does, 2026-12-30)
**Date**: 2026-12-30

## Context

1.1.0 has a renderer on soorat that draws nothing. A game hands it meshes and pictures by number, and it keeps them in a list. What the numbers mean, how a file becomes a mesh, where the light comes from and how a figure moves is left to the game, and nothing in kiran says so. An entity has a material and a light with a number, and neither is ever looked at.

soorat is ported, and draws on a graphics card. It reads `.glb` files as well, but gives only the shapes, and has no pipeline for figures that bones bend.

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
- **Figures move.** kiran bends them itself, each corner by up to four bones, until soorat can.
- **Every `KiranRenderer` can be told**, also the one that draws nothing. What a world looks like is worked out without a graphics card and tested there, on three targets.
- **It goes into a window that a game has made with soorat, or into a picture** that can be saved. `kiran-show` is a small viewer, a program of its own, which does either.

### How it is worked out

- **The shelf** (`KiranShelf`) has each file once, however many entities use it. A model's surfaces, pictures and shapes have numbers there, which a `KiranMesh` and a `KiranSprite` name, as in 1.1.0.
- **Where a piece of a model is** is the product of the places of all that it hangs on, worked out as exactly as a chain of entities is; and so is each corner of a figure: within 1 ulp, by two methods in the oracle.
- **What one can see through**: glass is drawn last, the farthest first. Leaves and fences are cut out where the file says. What is solid is solid, even if its picture says something else, as the specification has it. What is seen from both sides, or in a mirror, is right from there too.
- **On the card**: eight lights, those that matter most from where the camera is; the first sun throws shadows, over all of a level up to 60 metres across, or over what the camera looks at, from near and from far; edges are smooth, as twice as many points are drawn each way.
- **Light from all sides** comes from above more than from below. For its reflections kiran has a table of its own, 2 KB, made by `scripts/oracle/reflections.py` from the published integral, instead of all of prakash.

## Consequences

- **Positive** — A level can be looked at without a line of code: `kiran-show levels/one.cyml`.
- **Positive** — The picture is checked. `scripts/oracle/picture.py` works one out by itself, ray by ray, from the published formulas, and holds it against what the card has drawn: at most 1 of 255 off on sky and ground, and 2 on a ball that is made of triangles.
- **Positive** — A thousand things of two shapes take 8 ms of the processor in a frame at 1280 × 720, of which 1 ms is kiran telling the renderer.
- **Negative** — A figure takes 0.24 µs for each corner in each frame: 2.4 ms for one with 10,000. A crowd needs soorat's own way (L51).
- **Negative** — Drawing is for Linux, as soorat takes a Wayland window. The rest works everywhere.
- **Negative** — A program that draws can't be built by `cyrius build` alone: mabda's graphics library is written in Rust and is linked by a C compiler. `scripts/graphics.sh` does it.
- **Negative** — Of a surface only colour, metalness and roughness as numbers and the picture for the colour are used. The pictures for metalness, bumps and glow wait for soorat (L50).
- **Negative** — kiran uses private names of soorat's for all of this. Each version of soorat has to be looked at for them ([plan](../development/kiran-port-plan.md), §9, L49 to L54).
