# The oracle

It says what a function of kiran has to give: the exact result, and which f32 or f64 is nearest to it. The port's tests take their expected values from here, and its accuracy is measured against it
([ADR 006](../adr/006-one-error-limit.md)). It shares no code with the port, and nothing in it comes from what Rust printed.

You need Python 3, and for the second method g++, GMP and MPFR (`libgmp-dev` and `libmpfr-dev` on Debian).

## Ask for a value

```sh
python3 scripts/oracle/refs.py                                         # lists the references
python3 scripts/oracle/refs.py camera.projection_matrix 1 1.5 0.1 100  # the results as they are stored: bits and decimal
```

## How it is checked

| File in `scripts/oracle/` | What it is |
|---|---|
| `exact.py` | Exact fractions, and real numbers (√, e^x, ln, sin, cos, tan, π) as bounds that are proven and can be made as narrow as one likes. A result is rounded only when both bounds round to the same number |
| `exact_check.py` | Holds `exact.py` against Python's own rounding, known digits and identities |
| `refs.py` | **The first method**: one reference for each function, written from its documentation or a cited source |
| `second.cpp` | **The second method**, with GMP and MPFR: the same results derived in another way |
| `cross.py` | Holds the two against each other, on random input, on edges, and on the [known conflicts](../development/conflicts.md) with 1.1.0 |
| `faults.py` | Plants faults in the first method and sees whether `cross.py` notices each |
| `sweep.py` | Holds a program's own output against the first method: 1.1.0's for the register of conflicts, and from M1 on the port's |

```sh
python3 scripts/oracle/exact_check.py
python3 scripts/oracle/cross.py            # 30 random cases for each function; another number as its argument
python3 scripts/oracle/faults.py
```

Two methods agree when their results are the same to 2^-400 of their size and round to the same number. Whole numbers and decisions have to be equal.

What "another way" means:

| Function | First method | Second method |
|---|---|---|
| Fixed steps, blends, fades, emitters | tick by tick, as documented | a formula for the sum of all ticks |
| Running averages | one sample after the other | the weight of each sample |
| View matrix | cross products | Gram and Schmidt |
| Quaternion to matrix | the usual nine formulas | Rodrigues: 1 + 2w[v] + 2[v]² |
| Orbit and fly | products of sines and cosines | sums of angles |
| Following | frame by frame | how much each frame counts in the end |
| Visible boxes | all eight corners | the corner farthest along each plane |
| Volume and area of a room | tetrahedra and cross products | projected areas and Heron |

Where a function is a single formula there is little to derive in another way: the speed of sound, Sabine's time, ISO 9613-1. There the second method catches slips, but not a wrong source. The source is then what has to be right, and it is
named in `refs.py`.

## Hold a program against it

The port answers through `tests/answers.cyr`, and about physics in three dimensions through `tests/answers_3d.cyr`, as no program has both kinds; `tests/answers_dynamics.cyr` does it for heat, blows and wings, and `tests/answers_behavior.cyr` for feelings and drives. A new function gets its lines there, and the gate `truth` then holds it to its reference, on x86_64 by the oracle and on aarch64 and Windows by the same calls, whose answers have to be the same to the last character.

```sh
cyrius build tests/answers.cyr build/answers
python3 scripts/oracle/sweep.py build/answers            # 200 random calls for each function, the edges, and f32s of any size
python3 scripts/oracle/sweep.py build/answers 500 camera # more of them, only for what begins with "camera"
```

The program reads calls from its standard input, `aabb.center f:3f800000 …`, and prints the bits of the results. `sweep.py` describes the format. Per function it prints how many calls are wrong, the worst error in ulps, and the inputs that led to it. A result is wrong
when it is not one of the two numbers that the exact one lies between. Sums are held to more: they have to be the nearest number, bit by bit.

## Add a reference

1. Write down in `refs.py` where the right value comes from, and then the function: arguments, results, the exact calculation
2. Write it again in `second.cpp`, from the source and not from `refs.py`
3. Give it random input in `CASES` of `cross.py`, and its edges in `EDGES`: where `<` and `<=` part, zero, nothing to divide by
4. Run the three programs. If the function decides something, plant a fault in `faults.py` as well

`cross.py` stops if a reference has no input.

## What needs no reference

- **Comparisons and single operations**: `AABB::contains_point` and `intersects`, `is_yielded`, the dead zone of an axis, `scale` and `add_assign` of the vectors. IEEE 754 rounds one operation right
- **Constants from a source**, such as the metals of `MaterialBody` (C12): the citation is the reference

## What is left to the libraries

The steps of impetus and pravash, ranga's filters, the samples of goonj's reverberation and what hoosh and kavach do have no reference here. kiran only passes them on, so the library decides, and the check is that both give the same bits.
