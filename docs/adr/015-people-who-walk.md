# 015 — People walk along their paths by themselves, and step aside

**Status**: Accepted (the maintainer decided on what it does, 2026-12-29)
**Date**: 2026-12-29

## Context

1.1.0 has a `NavAgent` with a path, and `step`, which says how fast to go and which way. Nothing moves anybody: a game asks everybody in every frame, moves them, and sees to it that they don't walk through each other.

raasta 2.1.0 has what is needed for that. It finds ways over grids and meshes, and lets a group keep clear of each other (ORCA: van den Berg and others, 2011). It also lets bodies of impetus's walk, in three dimensions.

## Decision

**People walk by themselves** (the maintainer). `kiran_nav_walk(world, seconds, err)` moves everybody who has a `KiranNavAgent` and somewhere to go, and `kiran_nav_go_over_grid` and `kiran_nav_go_over_mesh` send an entity to a place from where it is.

- **Who has a body walks as one**, after `kiran_nav_carry`: they are pushed along as quickly as their `grip` allows, stop at walls, push crates, and come back to their path when something has knocked them away. **Who has none** has their `KiranTransform` moved. Their place is added up without any error ([ADR 008](008-exact-running-sums.md)). When the game puts them somewhere else, they go on from there.
- **The game says which numbers are the ground**: x and y, seen from above, or x and z where y is up. Bodies in two dimensions have only x and y.
- **They step aside for each other** (the maintainer), each by half, if they have a `radius`. With 0, as at first, nobody does. Two who come exactly head on would stop face to face by the method, so everybody who has others around leans to their right by a thousandth. Who meets nobody goes as straight as before, to the last bit.
- **Who has arrived makes way as well**, and goes back afterwards.
- **Of several who are sent to the same place one gets there**, and the others stop around them: whoever touches somebody who stands there, or who has arrived there before them, has arrived, and so has who tries for half a second and can't get nearer. When the place is free again, one of those who wait goes there. In the tests 47 people come to rest around one point.
- **A path is in the numbers of the `KiranTransform`.** For somebody on a ship these are places on the ship, and they step aside only for those who are on it.
- Whether a point is reached is decided by the exact distance (C58), and how fast to go is within 1 ulp (C68, C75).

## Consequences

- **Positive** — A guard is an entity with a `KiranNavAgent` and one call that sends them.
- **Positive** — It is cheap: a hundred people take 0.1 ms in a frame when they meet nobody, and 0.5 ms close together.
- **Negative** — **Stepping aside knows of people and not of walls.** In a narrow place somebody can be asked to step into one. A body is stopped by it; who has none is inside the wall then, and `kiran_nav_go_over_grid` begins at the nearest open cell.
- **Negative** — Over a grid people go from cell to cell in eight directions, since that keeps half a cell from every wall. Over a mesh they go straight.
- **Negative** — A crate that is pushed into the way isn't seen. Who can't go on stays there and pushes; the game notices that they don't arrive, and sends them anew.
- **Neutral** — Nobody is turned to where they go. `velocity` says which way that is, and what a figure looks like while it walks is the game's.
- **Neutral** — Bodies walk by a few lines of kiran's own and not by raasta's `raasta_physics_walk`, which is the same for three dimensions only.

## Alternatives considered

- **As in 1.1.0**: only the direction, and each game moves its people. Every game would write the same.
- **Straight along the path**, without stepping aside. Bodies get stuck on each other, and those without one walk through each other. It is what a `radius` of 0 gives.
- **Smooth ways over grids** (Theta\*), which raasta has. On 150 grids with random walls they came as near to a corner as 6 % of a cell, where somebody with a width is caught. The way from cell to cell never came nearer than half a cell.
