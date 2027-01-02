# 036 — What is under a pixel, and where a place is on the picture

**Status**: Accepted (that kiran has it, with 2.1.0: the maintainer, 2027-01-01)
**Date**: 2027-01-01

## Context

A game with a mouse wants to know who is meant by a click, and one that writes names over heads where a head is on the picture. 1.1.0 has neither. salai, the editor, had both, and its port to Cyrius worked them out from kiran's private numbers (its K3). By the matrix of a camera, whose elements are f32s, a place a million away from the middle of the world is two pixels off.

## Decision

**kiran has them, in `sight.cyr`, taken over from salai.** A `KiranSight` is a camera and the size of its picture, set once for each picture. It goes by the camera itself and not by its matrix.

- **`kiran_sight_point`** says where a place is, in pixels from the upper left corner, and how deep. Nothing outside of the two planes is seen; what is beside the picture has a spot there.
- **`kiran_sight_line`** does so for a line, cut off where it goes behind the camera.
- **`kiran_sight_sees`** says whether any of a ball may be seen.
- **`kiran_sight_ray`** gives the way in the world through a pixel, 1 long. That is for everything that has a shape: `kiran_physics_raycast` says what it hits. It is new; salai didn't need it.
- **`kiran_sight_hit`** says who of some entities is hit first, each a ball around its place, and **`kiran_sight_nearest`** whose place on the picture is the nearest to a pixel: for what has no shape, such as a lamp.
- **Every number is the f32 nearest to the exact one, and every decision the exact one.** f64s with a bound settle nearly all, and numbers without an error the rest. The references `sight.point`, `sight.line`, `sight.ray`, `sight.hit` and `sight.sees` hold them to that.

## Consequences

- **Positive** — a click far away from the middle of the world means who is there, and salai can do without 20 private names of kiran's.
- **Negative** — a ball is a rough shape for who is clicked. With physics the ray is the better question.
- **Neutral** — whoever stands around the camera isn't hit, as every pixel would mean them.

## Alternatives considered

- **Leaving it in salai.** Each game with a mouse would write it anew, and kiran couldn't change what salai uses without asking first.
- **By the inverse of the camera's matrix**, as usual. It is short, and two pixels off a million metres away.
