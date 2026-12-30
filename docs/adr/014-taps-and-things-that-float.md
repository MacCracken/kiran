# 014 — Taps pour and things float by themselves

**Status**: Accepted (the maintainer decided on what it does, 2026-12-29)
**Date**: 2026-12-29

## Context

1.1.0 has a `FluidEmitter`, a `FluidBody` and a `FluidSimulation`, and nothing between them. The emitter says how many drops are due, and makes none. The body works out how strongly it would be lifted, from how much of it is under water, which the game has to know; then nothing lifts it. A game with a fountain and a boat has to write both.

The simulation is pravash's solver for drops (SPH). Its settings for water in 2D, which 1.1.0 uses, let a few drops splash. A pool of them boils: drops reach 400 m/s, since a step is too long for how stiff that water is.

## Decision

**The port does both** (the maintainer). `kiran_fluid_flow(world, seconds, err)` lets taps pour and the water flow, and after `kiran_fluid_carry(world, err)` everything with a `KiranFluidBody` and a body in physics is lifted, slowed, and pushes the water. How is worked out simply:

- **A tap** pours where its entity is in the world, and the way that it is turned. A tap that is drawn twice as large pours no faster. Its opening is as wide as its water needs at that speed, so that drops come out as far apart as they lie in a pool. Where each comes out follows from how many came before it (Roberts' sequence), so a game pours the same way every time. At `max_particles` it waits until some of its drops are gone.
- **A pool** (`kiran_fluid_pool`) has settings by which water comes to rest: sound in it is so fast that its own depth presses it together by 3 %, a step is as long as sound takes for 0.4 of the way that drops feel each other, and it is as thick as it takes to stay calm. Drops with air between them push and never pull, or those of a tap pull each other up to 50 m/s.
- **How deep something is** goes by a level: the mean of the highest drops to each of eight sides of it. The body is cut into 4 parts along each axis; each is lifted by what the water weighs that it takes the place of (Archimedes), at its own place. So a crate that has tipped rights itself, and one that is half as heavy as water floats half under it, within 4 % in the tests.
- **It is slowed** part by part, by the square of the speed at which it goes through the water (Rayleigh), with the current taken into account; and at the surface also by its speed times √(g · its size), for what goes away in waves. Never so much that it would go back.
- **It pushes the water** (the maintainer), and `calm` turns that off for one body. Drops that would be inside of it are put to its surface and go along with it, and what they gain in momentum it loses. Water that leans against it all the time is the same thing as the lift, so what has lasted for half a second doesn't count a second time.

## Consequences

- **Positive** — A fountain is an entity with a `KiranFluidEmitter`. A boat is a body with a `KiranFluidBody` that says its volume.
- **Positive** — All of it has the same bits on every target, and for any number of threads.
- **Negative** — **Water is expensive.** 1,000 drops in a pool take 27 ms for a 60th of a second on one core, and 19 on four. A game that shows 60 frames a second can have about 500, or needs larger drops: in flat water, drops that are twice as far apart are a quarter as many, and take half as many steps.
- **Negative** — A pool settles lower than it was filled, by one row of drops when it is wide and two when it is narrow: to pravash a wall is empty space, and drops crowd there.
- **Negative** — Drops this large can't be as thin as water. A pool of 1 m with drops 5 cm apart flows like cold honey (36 Pa·s).
- **Negative** — The walls of a `KiranFluid` hold only the water. What floats needs a floor and walls in physics, or it is washed away over the edge.
- **Neutral** — A push goes through the middle of a body, so water that hits a boat's bow doesn't turn it. A hull floats as the box around it. A boat is as full inside as its shape says: a hollow one gets the volume that its hull encloses.
- **Neutral** — How many drops are due and how strongly a given part is lifted are functions with an exact result, and within 1 ulp ([ADR 006](006-one-error-limit.md)). The rest is a simulation. There is nothing to hold it against but what is known of water, and that is what the tests do.

## Alternatives considered

- **As in 1.1.0**: count and calculate, and leave the rest to the game. Every game would write the same.
- **The lift from the pressure of the drops** around a body, which is what physics says. With few drops across a body that is far too coarse: in a flat pool with 8 of them across a ball that is half as heavy as water, the ball sank to the bottom and trembled there.
- **The solver's second kind of step**, for water that can't be pressed together (`step_pcisph`). It is calm only for thick water, and a step takes eight times as long.
- **Things that float and leave the water alone.** Cheaper to work out, but a stone that falls in makes no splash. It is what `calm` does.
