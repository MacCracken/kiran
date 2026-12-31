# 025 — Heat that flows, things that break and wings that carry

**Status**: Accepted (the maintainer decided on what it does, 2026-12-30)
**Date**: 2026-12-30

## Context

1.1.0 has four components in its `dynamics`: a field, a material, something warm and a wing. They are numbers with a name. Nothing cools, breaks or flies because of them, and a game that wants that builds the rest from bijli, dravya, ushma and pavan.

## Decision

**Three of the four act by themselves** (the maintainer): heat flows, things wear and break, and wings carry. Fields stay numbers.

- **Heat** (`kiran-heat`): what is hot cools down in the air and glows, and warms up what it touches. Ice melts, water boils and freezes, and events tell of it. Bodies that touch do so by themselves with `kiran-heat-bodies`.
- **Blows** (`kiran-wear`): bodies that hit each other take damage by how fast, how heavy, how large and how stiff they are. Small blows add up. Who breaks is told by an event; what that looks like is the game's.
- **Wings** (`kiran-wings`): the air pushes each wing where it is, by its angle, its speed and the wind, and that is what lifts and turns a plane. In 3D only.
- **A level has a word for each** (the maintainer): `heat`, `breaks` and `wing`. It says degrees Celsius, degrees and MPa. The components have SI units, as the libraries do.
- **They go by the game's own seconds**, and not by the world's calendar (the maintainer).

Each is a bundle of its own, behind `kiran-dynamics` with the components, and its library: ushma, dravya or pavan. bijli isn't used, as nothing in kiran asks it anything.

### Heat

- **One temperature for all of a thing.** That is right for what is small or conducts well. Heat between two goes through half of each, by one of six sides.
- **Each exchange is exact in time**: e^-x of a difference is left, and where something begins to melt, or is done with it, the time is divided there. So a minute at once gives what 3,600 frames give, as long as nothing glows, and nothing gets hotter than what warms it. A game may let heat flow once in a second.
- **Melting takes heat at one temperature**, and `share` says how much has melted by then. The heats of melting and boiling are ushma's, since 2.1.1 from the NIST-JANAF tables. Until then kiran had them from the CRC Handbook, which differ by up to 3 %.
- **Air has a temperature and no other properties.** 10 W/(m²·K) for still air, 0.9 for how strongly things glow, both to be changed.

### Blows

- **Hertz's theory**, as dravya has it: everything counts as a ball of its size where it is hit. What counts for breaking is the stress in the middle, by Boussinesq's formula. A first version went by the stress wave in a bar, which doesn't know of sizes: a glass marble then broke the floor that it fell on.
- **In kiran's own triple precision.** dravya's functions work with numbers of any length, and take 100 µs each. The suite holds both against each other.
- **A thing is as heavy as its material and its size make it**, for a blow. Physics goes on with the mass that the body has.
- **A blow presses**, so what breaks a thing is what it holds under pressure, by dravya: 30 MPa for concrete, 51 for oak along its grain, 960 for cast iron, and for all else its tensile strength.
- **Damage by Basquin and Miner**: half the strength does 1/1,024 of what breaks it. The slope is a whole number, 10 by default, as in standards for steel and stone. Less than a tenth of the strength does nothing.
- **The speed is the one right before the step**, where the two touch and straight across the surface there, as impetus knows both. So the head of a swung hammer counts, and what slides along a wall doesn't break it.

### Wings

- **Up to the stall** the lifting line for wings with ends (Helmbold), with the drag that carrying costs. **Beyond it** Viterna and Corrigan's formulas for a plate, without a jump between the two.
- **The force is the one for the end of the step.** With that of its beginning a paper plane shakes itself to pieces. All wings of a body, its weight and what else pushes it are one set of six equations. Lift only ever turns the way that something goes, and drag slows it down: still air never makes anything faster, which a fuzzer checks with bodies from a gram to ten tonnes.
- **What flies steadily is pushed as if there were no steps.**
- **The air gets thinner with height**, by pavan's standard atmosphere. The height of the level's 0 is the sea.

### What goes along with a step

Blows and wings need the moment right before the bodies move, and the one right behind it. `kiran_physics_along(world, before, after, err)` is new in both bundles for physics, for games as well.

## Consequences

- **Positive** — Three lines in a level make ice that melts in a hot pan, a glass that breaks on the floor, and a glider that finds its way down.
- **Positive** — The numbers of each exchange, each blow and each wing are within 1 ulp of the formulas, and the same on every target.
- **Positive** — A game pays for what it has: a thing that cools takes 4 µs, two that touch 7, a blow 6, a wing 9.
- **Negative** — A thousand hot things take 4 ms in each frame. They can take their turn once in a second.
- **Negative** — A plane needs a tail, a fin, and a sensible weight, or it tumbles, as real ones do.
- **Negative** — Everything is simplified: no heat inside a thing, no bending, no air that one wing leaves for the next.
- **Negative** — A level can't say how heavy a body is. That is open.

## Alternatives considered

- **Heat by many small steps**, as is usual. A step that is too long for something small makes it swing between too hot and too cold.
- **Breaking by the impulse of the physics engine.** It depends on the length of the step and says nothing about the material.
- **Smaller steps for wings.** Up to 32 for a light thing kept it calm, and took forty times as long.
