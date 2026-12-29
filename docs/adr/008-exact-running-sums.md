# 008 — Running sums are exact

**Status**: Accepted (D4, and §3.1 of the plan); its cost was measured by probe P4 on 2026-12-29
**Date**: 2026-12-29

## Context

A game adds a small time to a large one, thousands of times a minute. In f32 each addition loses digits, and always in the same direction. 1.1.0's `AnimState` stands still after six days, its clock consumes 59 steps where 60 are due, and an emitter of one particle a second emits none in the first. [ADR 006](006-one-error-limit.md) allows 1 ulp after any number of frames.

## Decision

**What is added up from frame to frame is kept in an exact fixed-point accumulator**: whole numbers wide enough for every bit of every input. Adding and comparing make no error at all. A value is rounded once, where somebody reads it.

It has 6 words where the inputs are f32s, and 35 where they are f64s: room for any finite input, and for more frames than a game will ever have. Where products of two f32s are added, such as a frame's length times a speed, it has 10 (since phase 1.2): a product has twice the digits and twice the range. What is read is the nearest number, not only one of the two neighbours.

It holds for clocks, blends, fades, interpolation and emitters. "Is a step due" and "has the blend ended" compare exact values.

**A rate can be given in whole numbers**: `kiran_clock_set_rate(clock, 60, 1, err)`. No f64 is exactly 1/10 or 1/60, so a step of 0.1 gives 9 steps in a second and not 10. That is exact for the number that was given, and not what anybody means. The old form stays beside it (D4), and a new clock has it, with 1.0 / 60.0 as in 1.1.0: a game that adds frames of 1.0 / 60.0 gets one step in each. With a rate it would not, because that f64 is a little less than 1/60.

## Consequences

- **Positive** — A clock is right after an hour and after a year, at any frame rate.
- **Positive** — Whatever ends, ends on the frame it should.
- **Negative** — A sum takes 48 or 280 bytes in place of 4 or 8. A frame of 10,000 animated entities takes about 2 ms for their times, where f32 took 0.07 ([probes](../development/probes.md#p4--exact-running-sums)). The maintainer accepted that speed comes later.
- **Negative** — Some counts differ from 1.1.0's by one (C2, C6 to C10 in the plan).

## Alternatives considered

- **f64 sums.** The same loss, only later: a clock at 144 frames a second is off by 78,903 ulp after an hour.
- **Compensated sums** (Kahan, Neumaier). Good for a value, but a comparison at the edge can still go wrong, and that is where a step is due or isn't.
- **Expansions** (Shewchuk 1997): a list of f64s whose exact sum is the value. Exact as well, and a third quicker, but nobody can say beforehand how long the list gets. ganita has the one step of it that adds a number (`_gn_grow`, private, for `hypot`): its list gets longer with every number, and there is nothing that shortens it or rounds it to the nearest f32 or f64. This was not said when the decision was made. The maintainer wants such sums in ganita, where they are asked for since 2026-12-29 (L19 of the plan); until it has them, kiran keeps its own.
- **Counting frames instead of time.** Frames have different lengths.
