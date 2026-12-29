# 006 — One error limit for every function

**Status**: Accepted (D1, D2)
**Date**: 2026-12-29

## Context

1.1.0 computes most things in f32 and adds up times from frame to frame. After an hour at 60 frames a second its animation clock is 2.8 seconds behind. A blend of a second takes 61 frames. A box that just reaches into the view is culled. None of these is a mistake in a formula; each is rounding that nobody limited.

## Decision

**Every number that a kiran function computes is within 1 ulp of the exact result, in the format it is stored in. The limit is the same for all of them, and it is never raised.**

- *The exact result* is the documented formula in real arithmetic, for exactly the inputs given. A constant is the decimal that its source prints.
- *1 ulp* is the distance between the two neighbouring numbers of that format around the exact result.
- **State counts, too.** A clock, a blend or a fade is within the limit after any number of frames, not only after one ([ADR 008](008-exact-running-sums.md)).
- **A decision is the one that the exact value gives**: how many steps are due, whether a blend has ended, whether a box is in view.
- **Whole numbers and pixels are exact.**
- A function that can't meet the limit is not shipped.

What f32 stores is evaluated in f64 or wider and rounded once. What f64 stores is evaluated in triple-double, as badal does.

**What the limit doesn't cover**: how good a model is, and the steps of a simulation. A simplified model stays as simplified as it was; better ones are listed for later. For a step of impetus or pravash kiran's own part is exact, and the step has the accuracy that they document. The gate for it is the same bits on every target.

**Who wins**: a cited source or exact mathematics against Rust's number; Rust's documentation against its code, if it is mathematically right.

## Consequences

- **Positive** — The claim is checked, not argued: the port's own output against an oracle that shares no code with it (MPFR in C++, exact fractions in Python).
- **Positive** — A result doesn't depend on the frame rate, or on how long the game has run.
- **Negative** — Transforms, culling and cameras are slower than f32. The maintainer accepted that; the times are recorded.
- **Negative** — A dependency's result that misses the limit in the format kiran stores is a request there, or kiran computes it itself.

## Alternatives considered

- **16 ulp plus the inputs' spread**, as pavan and khanij have. Looser, and without a bound near zero.
- **Half an ulp**, as dravya has. It can't be proved for formulas of several inputs.
- **A limit for each function.** Then the limit follows the function, and not the other way round.
