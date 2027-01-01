# 030 — A body and its entity in one place

**Status**: Accepted (the maintainer, 2027-01-01)
**Date**: 2027-01-01

## Context

An entity with a body says twice where it is. `KiranBodyPlace` is the body's place in the world, in f64s, which impetus moves. `KiranTransform` is what is drawn, heard, saved and hung on, in f32s, seen from the entity that it hangs on. 1.1.0 left it to each game to copy one to the other. Whoever forgot saw a crate that lies on the floor hang in the air, and whoever moved an entity moved only its picture. What hangs on something that moves, a wall on a ship, was the same question.

## Decision

**In kiran's loop the two are one place** (the maintainer: "kiran keeps both alike"). `kiran_bodies_step` and `kiran_bodies_show` do it, and a game with a loop of its own may call them.

- **After a step** each `KiranTransform` says where its body is.
- **Between two steps** a picture shows what a step has moved a part of the way from where it was to where it is. What the game has moved is there at once: a figure that is put somewhere else isn't seen on its way there.
- **When the game writes a `KiranTransform`**, the body goes there, number by number. What it has written into the `KiranBodyPlace` counts before that.
- **What hangs on an entity that moves** goes along when it is static or kinematic, and keeps its own place when it is dynamic. A kinematic one goes by its speed in each step in which it has one.
- **Pictures change nothing.** Before a step every entity is brought back to where its body is, so the same steps give the same bits with any number of pictures.
- **Who a scene has put somewhere stays there bit by bit** until something moves it, so a level that nobody has touched is saved in its own words. What is saved between two steps is where the body is, and not where it is seen.
- **When `kiran_scene_update` has nothing new to say of a body**, its entity stays where it is as well. It was put back to where the scene has it, apart from its body.

Each number that is shown is within 1 ulp of the exact one ([ADR 006](006-one-error-limit.md)), by the references `physics.shown` and `physics3.shown`.

## Consequences

- **Positive** — a game has one place to write and one to read, and moves smoothly at 144 pictures a second with 60 steps. Ships with walls and doors work.
- **Negative** — about half a kilobyte for each body, and 1 to 3 µs for each that moves, in a frame.
- **Neutral** — a game that calls `kiran_physics_step` itself keeps its two places, and nothing changes for it. Who only wants to move a picture hangs it on the entity with the body.

## Alternatives considered

- **Only one of the two components.** The body needs f64s in the world for its bits, and the picture f32s seen from its parent; and a game without bodies has no use for the first one.
- **The place of the last step, without anything in between.** Simpler, and everything trembles on a screen that isn't as fast as the steps.
- **Pictures ahead of the last step, by the speed.** No lag of a step, but bodies sink into a floor and jump back.
- **A dynamic body that goes along with its table.** A crate would stick to it, in the middle of a step that works out that it slides.
