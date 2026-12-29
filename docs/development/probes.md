# The probes of phase 0.2

> Seven questions that had to be answered before the port writes its first module ([plan](kiran-port-plan.md), §5). Asked and answered on 2026-12-29, on cyrius 6.7.24 with the newest tag of every
> dependency. The programs are in `scripts/probes/`, and `scripts/port-fit.py` measures what fits.

| Probe | Answer |
|---|---|
| **P1** Do the versions go together, and how large do programs get? | Yes, but for one outdated check in badal. A program is 0.05 to 0.16 MB on x86_64, and 3 to 7 MB on the other two |
| **P2** What do the doubled names do? | Three of the twelve matter. Two of them keep features apart that go together in Rust |
| **P3** Do callbacks, `dyn` and closures do the same on three targets? | Yes, with up to three parameters for a closure. It is a suite now, `tests/callbacks.tcyr` |
| **P4** What do exact sums cost? | About 0.2 µs for an entity and frame. They are exact, on three targets |
| **P5** Do 3D bodies turn freely? | Yes, about every axis, with the same bits |
| **P6** Does kavach take what `ScriptEngine` passes? | Yes, but the time limit has to be passed in another way |
| **P7** Which dependencies differ between targets? | None of those that kiran calls |

## What changes in the plan

1. **`audio` needs abaco, sankoch and vani as well, and `world` needs avatara.** dhvani and shravan call the first three, sankhya the last. An empty program compiles without them and only warns, so the first measurement missed it.
2. **Four pairs of 105 don't compile together**: `chemistry` with `audio` and with `voice`, `world` with `audio` and with `astronomy`. All four work in Rust. The repairs belong to the libraries (§9 of the plan, L5 and L9). Since naad 2.3.7, released the same day, both pairs with `chemistry` compile.
3. **The game with every engine feature is too large**: 26.9 MB of source where cyrius takes 25.2 (24 MiB). 7.1 of the 18.1 MB of its bundles are comments (L4).
4. **A script's limit is a budget of steps, as 1.1.0 documents it**, and the process gets a time limit of its own (P6).
5. **Six features compute nothing with their libraries** in 1.1.0: `voice`, `dynamics`, `biology`, `chemistry`, `astronomy` and `world` have components of their own and pass names on, which are not carried (D7). Their milestones are smaller than their lists of libraries look.

## P1 — Versions and sizes

**Seven libraries were tested with an older version of another one.** Their own suites were run in copies, once as tagged and once with the newest versions:

| Library | Newer | Checks | As tagged | With the newer |
|---|---|---|---|---|
| dravya 2.2.0 | ushma 2.1.0 | 2,384 | pass | pass |
| pavan 2.1.1 | pravash 2.1.0, impetus 2.1.0 | 9,851 | pass | pass |
| falak 2.1.1 | tara 2.2.0, impetus 2.1.0 | 6,921 | pass | pass |
| khanij 2.1.0 | kimiya 2.1.0, pravash 2.1.0, badal 2.2.0 | 11,669 | pass | pass |
| vanaspati 2.2.0 | badal 2.2.0, ushma 2.1.0, pravash 2.1.0 | 60,940 | pass | pass |
| brahmanda 2.1.0 | tara 2.2.0 | 1,965 | pass | pass |
| badal 2.2.0 | ushma 2.1.0, pravash 2.2.0 | 2,393 | pass | **one fails** |

badal's failing check says that water on ground steeper than 1 in 2 is slowed as a breaking wave. pravash repaired just that in 2.1.0. So the new answer is the right one, and badal's test and the comment of `badal_flood_ground` describe the old one. They can only change together with badal's pin, which
is the maintainer's.

**Sizes**, an empty program around each feature's bundles, without what it never calls (`port-fit.py --sizes`), in MB:

| Feature | x86_64 | aarch64 | Windows |
|---|---|---|---|
| the core (hisab) | 0.05 | 3.21 | 3.23 |
| `physics-3d`, `fluids` | 0.05 | 3.67 | 3.72 |
| `navigation`, `biology`, `chemistry`, `astronomy` | 0.05 | 4.06 | 4.10 to 4.26 |
| `behavior`, `rendering`, `ai`, `dynamics` | 0.05 to 0.13 | 4.37 to 4.85 | 4.47 to 4.99 |
| `scripting`, `voice` | 0.06, 0.09 | 5.05, 5.11 | refused, 5.26 |
| `audio` | 0.16 | 7.21 | 7.25 |

cyrius drops unused code only from x86_64 programs so far.

**What fits in one program**, with the libraries complete:

| Bundles of | Source, MB | Result |
|---|---|---|
| `rendering audio physics-3d navigation` | 19.2 | compiles |
| the same with `voice` | 21.8 | compiles |
| `rendering audio physics-3d fluids navigation behavior` | 22.8 | compiles |
| `rendering audio physics-3d navigation ai scripting multiplayer` | 24.4 | compiles, with 0.8 MB left |
| the same with `voice` | 26.9 | **refused**: too much source |
| `biology chemistry astronomy` | 17.3 | compiles |
| `astronomy world` | 16.5 | **refused**: more than 16,384 different float literals. avatara brings most of them |

## P2 — Names that two libraries define

Cyrius has one namespace. With the same number of arguments the last definition wins, with a warning; with different numbers the compiler refuses.

| Name | In | What happens |
|---|---|---|
| **`fit_polynomial`** | naad (3 arguments), kimiya (7) | refused: `chemistry` with `audio` or `voice` |
| **`mod_inverse`** | abaco (2), sankhya (3) | refused: `world` with `audio` |
| **`q_value`** | kimiya (masses in u), tanmatra (masses in MeV) | **silently the other one's answer**, 931.494 times off. Both are in `chemistry`. kiran calls neither, a game might |
| `decay_constant` | kimiya, tanmatra | the same formula. For an infinite half-life the one answers 0 and the other with an error, and the error codes differ |
| `f64_approx_eq` | hisab, sankhya | the same but for two equal infinities, which only hisab calls equal |
| `str_lower`, `str_upper` | abaco, itihas | not compared; both are used inside their libraries |
| `f64_round_half_away`, `xalloc`, `logging_init` | abaco, sankhya; itihas, avatara; goonj, pravash | helpers of the same meaning. goonj and pravash call their own by other names |
| `EPSILON_F64`, `ERR_NONE` | hisab, sankhya; goonj, shravan, majra, avatara | the same value everywhere |

kiran itself calls none of the twelve.

## P3 — Callbacks

`tests/callbacks.tcyr`, 19 checks, passes on x86_64, with checked bounds, on aarch64 and on Windows. What the port can rely on:

- **`callptr(cb, ctx, …)`** with nine arguments, with f64s and f32s among whole numbers and as results, ten thousand calls deep, and from a list that grows while it is gone through. This is what systems, commands and jobs become.
- **`dyn` objects in a list on the heap**, with defaults for calls that a type leaves out. This is what `Renderer`, `GameState` and systems with an order of their own become.
- **Closures keep values, not variables**, and take three parameters on Windows and five elsewhere. So kiran never asks for more than three. `FnSystem` becomes a function with a context, because a closure can't change what it keeps for its caller.

## P4 — Exact running sums

`scripts/probes/p4_sums.cyr` adds up in four ways; `p4_check.py` works 400 sums of random numbers out again in exact fractions. Half of them are finite numbers of any size and sign, half are times with now and then the opposite of the one before. **None is wrong, on three targets**, each rounded once as f32 and as f64.

10,000 entities, each with a time and what is left until its end, 600 frames, on a machine with a load of 20 (a quiet one is faster):

| Way | Bytes | For an entity and frame |
|---|---|---|
| f32 sum, as 1.1.0 | 4 | 7 ns |
| fixed point, 6 words: every f32 | 96 for two | 0.21 µs |
| fixed point, 35 words: every f64 | 560 for two | 0.41 µs |
| expansion (Shewchuk 1997), up to 8 parts | 144 for two | 0.15 µs |

**Fixed point it is, with 6 words where the inputs are f32 and 35 where they are f64.** It has a fixed size and holds every input. An expansion is quicker, but the number of its parts has no limit that is known in advance. 10,000 animated entities then take about 2 ms of a frame; most of it is reading the time as an f32, which can be saved where nobody asks.

One thing to know: 1/60 as an f32 is a little more than 1/60, and as an f64 a little less. So with exact sums a blend of 10 s ends on frame 600 with f32 frames and on frame 601 with f64 ones. Both are right for the numbers given. It is the reason for the clock's rate in whole numbers (D4).

## P5 — Bodies in three dimensions

`scripts/probes/p5_turn.cyr`, on impetus-3d 2.1.0:

- An impulse beside the middle of a box turns it about x, y or z at the speed that its inertia gives, to 1e-13.
- After 10 s its direction is off the formula by 6e-6, 1e-5 and 1e-4 (turned by 3.8, 5 and 10 radians). That is impetus's step, which adds up small turns.
- A direction set through `set_body_state` comes back as it went in, for 8 boxes with random ones.
- Eight boxes that tumble onto a floor have the same bits on three targets, for 10 s.

`ImBodyDesc` and `ImTorque` have only the turn about z. kiran sets directions and speeds about other axes through the state, and turns bodies by forces at a point.

## P6 — Scripts

`scripts/probes/p6_script.cyr` runs five small modules through kavach 3.14.10 and wasmtime 52, on x86_64 and aarch64:

| Module | What comes back |
|---|---|
| prints and ends with code 7 | the text and the 7. 1.1.0 lost both |
| answers its input | the input, unchanged. 1.1.0 could not give a script any |
| never ends | stopped when its fuel is used up, with the reason |
| wants 62 MB with a limit of 16 | stopped, with the reason. 1.1.0 had no limit |
| looks for an open folder | finds none |
| isn't there; has a command behind its path | an error, and nothing runs |
| any, without `wasmtime` installed | no sandbox: `wasm_available` is 0 |

**The time limit can't be passed on as it is.** 1.1.0's `timeout_ms`, 16 by default, was a budget of steps inside the engine, a million for each millisecond, and "not the clock". kavach counts the clock from the start of the `wasmtime` process, which takes 15 to 30 ms by itself. With 16 ms every script would be stopped. So kiran passes
`timeout_ms` as fuel, which is what 1.1.0 documents, and gives the process a limit of its own that is far longer.

**A call takes 20 to 30 ms**, more than a frame at 60 a second. Scripts that run often have to run beside the frame, in the job pool. A process that stays, or a way to keep compiled modules, would be a new feature of kavach's, for after 2.0.0.

## P7 — The same bits

What kiran 1.1.0 calls of each library, over the values that a game has. Each line of output is a sum over every bit of the results; x86_64, aarch64 and Windows print the same.

| Library | What was run |
|---|---|
| goonj | absorption of air, speed of sound, Doppler, Sabine, distance, portals, directivity, a second of the reverberation network, occlusion |
| ranga | nine picture filters and the histogram, on random pictures |
| impetus | P5's boxes |
| pravash | 400 particles of water, 120 steps |
| raasta | 200 ways over a grid with walls and costs, 2,000 steps of seek and arrive |
| bhava, bodh | 5,000 changes of a mood; Fitts, Hick and Ebbinghaus |
| dhvani | its clock at three rates |

Of jantu, mastishk and majra kiran only makes objects or sends text; hoosh and kavach talk to other programs. hisab's f32 matrices weren't measured, because kiran computes its own to stay within the limit ([ADR 006](../adr/006-one-error-limit.md)).
