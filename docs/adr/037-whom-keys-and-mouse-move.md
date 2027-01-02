# 037 — Whom keys and mouse move

**Status**: Accepted (the word and the keys: the maintainer, 2027-01-01; the rest follows from that)
**Date**: 2027-01-01

## Context

A level could say all of a world but who is played. Keys reached code only, so a level could be looked at and not played, and every game wrote the same: which key goes where, how fast, whether there is a floor to jump from.

## Decision

A level says `player` of a figure, and the loop of the game does the rest (`player.cyr`):

```toml
physics = { body_type = "dynamic", collider = { shape = "capsule" } }
player = { speed = 4, run = 7, jump = 1.2, turn = 0.1 }
```

- **W, A, S, D or the arrows walk, shift runs, space jumps, and the mouse turns**, by `turn` degrees for each pixel, while the window holds it (`KiranCursorLocked`). Forward is where the figure looks, and so where a camera behind it does.
- **With a camera that stays on one side** (`follow` with an `offset`) forward is away from that camera, the mouse turns nobody, and the figure turns to where it walks, 720 degrees in a second.
- **With physics it is a body.** Its speed is set in each step and impetus does the rest: walls stop it, crates give way. It doesn't fall over, and no floor and no wall holds it back, whatever the level says of its friction. It gets to its speed within a tenth of a second on the ground, and slower in the air, where it also flies on when nobody presses a key.
- **It jumps as high as the level says**, to within a centimetre: how fast it has to leave is worked out for steps, in which a body rises a little less than by the formula of the schoolbook. It has to stand on something, which five rays find out. A key that comes up to a tenth of a second too early counts.
- **What moves and is kinematic takes it along**, as a raft or a lift.
- **In two dimensions** A and D walk, and W jumps as well. In a world without gravity, seen from above, W and S walk.
- **Without a body it just goes**, over flat ground and through walls.
- **It happens at the beginning of a step**, before the game's systems, so these have the last word. Keys count for steps, so the same keys give the same bits with any pictures.

## Consequences

- **Positive** — a level can be played without a line of code.
- **Negative** — impetus's rays see balls, boxes and capsules. Nobody can jump from a hull or a segment.
- **Negative** — it climbs no stairs: a step that is higher than the round foot of a capsule stops it. The roadmap has that.
- **Negative** — looking up and down isn't there yet; the camera keeps its height.
- **Neutral** — which key does what is fixed. A game that wants it otherwise moves its figure itself, by `KiranActions`.

## Alternatives considered

- **Only for scripts.** Each level would need a compiled module, and each step would start one.
- **A kinematic body** that is moved by hand, as many engines do. It needs a shape cast, which impetus doesn't have, and wouldn't push anything.
