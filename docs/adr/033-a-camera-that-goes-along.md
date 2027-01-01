# 033 — A camera that goes along

**Status**: Accepted (the maintainer, 2027-01-01)
**Date**: 2027-01-01

## Context

`KiranFollow` moves a `KiranCamera` towards a place beside somebody, in code only. It looks straight at them all the time, so the picture turns with each step they take, it can't get behind them when they turn, it bobs with each jump, falls behind as far as it likes, and looks through walls.

## Decision

A level says `follow` beside `camera`, and the loop of the game does the rest (`follow.cyr`):

```toml
follow = { of = "Player", distance = 6, height = 2.5, lag = 0.15, height_lag = 0.5, turn_lag = 0.3, farthest = 10 }
```

- **Lags are in seconds**: how long it takes to make up half of the way, and 0 is none. What a level doesn't say has none. The height has that of the rest until `height_lag` says another (all three by the maintainer).
- **It trails a middle**, which goes after whom it follows, and always looks at that. So the picture stands still when somebody takes a step, and only the figure moves in it a little.
- **Behind is where their z points**, as cameras and wings look along -z. Only the way round counts: nobody's nodding tips the picture.
- **An `offset` in place of `distance` and `height`** keeps it on one side of the world, for a game seen from above or from the side.
- **Walls stop it** in three dimensions, 20 cm before them, unless a level says `walls = false`. Walls are static and kinematic bodies. What is dynamic is none, and neither is what hangs on the figure, or what the figure stands in or touches. It comes closer at once, and goes back by its `lag`.
- **It moves in the steps**, and is seen on its way between two of them, like bodies ([ADR 030](030-a-body-and-its-entity-in-one-place.md)). A game that lets the player walk where the camera looks goes the same way with any pictures.

Where it is seen and how it is turned is within 1 ulp of the exact numbers after any steps, by the reference `follow.trail`.

`KiranFollow` stays as it is, for cameras in code.

## Consequences

- **Positive** — a level has a camera as third-person games have it, without a line of code.
- **Negative** — a camera like this hangs on nobody, and the game can't push it: it takes the word away, or moves whom it follows. `kiran check` tells of one that hangs on somebody.
- **Neutral** — impetus's rays see balls, boxes and capsules. A camera passes through segments and hulls, as `kiran_physics_raycast` does. A model whose front is its z, as glTF has it, is seen from before; it hangs on the figure, turned by half a circle.

## Alternatives considered

- **In each picture instead of each step.** Less lag by up to a step, but it would be another game on another screen as soon as the camera's direction decides anything, and the figure trembles, as it is seen between two steps and the camera isn't.
- **A lag of its own for the height, three times the other.** Calm jumps without a word. But on a lift the camera falls behind, and nobody can see why (the maintainer chose the word).
- **`turns = false` for a fixed view.** Then the side depends on how the figure stood in the beginning.
- **Dynamic bodies as walls.** The camera would jump at whoever passes by.
