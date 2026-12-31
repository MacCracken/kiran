# 013 — A body from a scene is where its entity is, turned and as large

**Status**: Accepted (the maintainer decided on sizes and layers, 2026-12-29)
**Date**: 2026-12-29

## Context

An entity of a scene is placed as seen from the one that it hangs on (C77), and can be turned and have a size. A body knows none of this: impetus has bodies in the world, each with a place and one angle. 1.1.0 gives a
body the position that stands at its own entity, so a crate at `[0, 1, 0]` on a table at `[5, 0, 0]` is drawn on the table and collides at (0, 1). And its scenes know no turn and no size.

## Decision

**The place, the turn and the size of a body are worked out from the whole way up**, when the scene is spawned and when it changes.

- **It grows along** (the maintainer): a crate that is drawn twice as large collides twice as large, whether the scene says so of it or of its table. A box is as large along each side; a ball stays round and takes the largest of
  the three; a capsule is as long as it is high and as thick as the larger of the others. The scene file keeps the numbers as they were written, and so does a saved one.
- **In 2D a body is turned around z only**, and it is the upright axis that says how far. So a figure that is turned around y to look the other way stands upright and is mirrored, which is how 2D games turn somebody round. Where
  the upright axis points straight out of the picture, the other one says it.
- **In 3D a body has all the turns on the way up**, one after the other. What hangs on something mirrored tips the other way, as it is seen in that mirror. Nobody has to be mirrored to look the other way there.
- **A body that is only elsewhere is moved**, and keeps its speed and all that the game has made of it. That holds also when it is the table that the scene has moved. When its size is another one, or its shape or kind, it is a new
  body.
- **The third number of a place is the game's** in 2D (the maintainer): a layer that it writes there stays. 1.1.0 meant to allow that, and wrote 0 over it with each step (C82).
- **It can say how heavy it is** (the maintainer, 2026-12-30): `mass` in `physics`, in kg. That is what it weighs, however large it is drawn, since whoever writes a number means that number. Without it a body weighs what its size and its material make of it, 1 kg for each m³ at first, and so a crate twice as large is eight times as heavy in 3D.
- Each number is within 1 ulp of the exact one, by the references `physics.scene_body` and `physics3.scene_body`. A quaternion of f32s is never quite of length 1; it counts as the turn that it stands for, so that nobody becomes 0.99999998 times as large on
  a turned table.

## Consequences

- **Positive** — What is drawn and what collides are the same thing in the same place.
- **Positive** — A level can be changed while it runs, tables and all, and its bodies come along.
- **Negative** — A body hangs on nobody. A game that moves a table itself, and not by the scene, moves the bodies on it itself, as in 1.1.0. And where a body has got to is in its `KiranBodyPlace`; to draw it there the game copies that
  into the `KiranTransform`. One place for both is on the [roadmap](../development/roadmap.md).
- **Negative** — A size that differs along two axes, below a turn, would make a slanted box. A body has right angles, so it gets the lengths of the sides and stays a box. In 2D its upright axis is the right one, and in 3D it is turned as if the size were the same all around.
- **Neutral** — Another size throws away what the game has changed at the collider, such as its layers. Another shape always did.

## Alternatives considered

- **As in 1.1.0**: the body stands at the numbers of its own entity. Only right for whoever hangs on nobody.
- **Sizes for what is drawn only**, and a game writes each collider as large as it means. Then two numbers have to agree that nobody compares.
- **The axis to the right for the turn.** Then who looks the other way is turned by half a circle and stands on their head, mirrored. It collides alike, but a game reads the angle.
