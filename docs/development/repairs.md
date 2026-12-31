# What is to be repaired elsewhere

What kiran's port has found in other libraries and filed there, for whoever repairs it: one task for each repository. kiran works with all of it as it is today. Nothing here holds up the port.

**State**: 2026-12-31, with phase 10.3. Repairs are being made since then, each a patch version of its repository: what is done says so below. The longer story of each is in the [plan](kiran-port-plan.md), §9, by its number.

## How to take one on

- **The issue is a file** in that repository, `docs/development/issues/<name>.md`, with what was measured, how to see it again and what would do. Read that first, and the repository's own CLAUDE.md, whose rules count there.
- **"new"** in the tables is a file that is written and not committed yet: `git status` there shows it. Commit it with the repair, or let the maintainer do it.
- **No pins are moved** there: neither cyrius nor its stdlib nor any dependency. That is the maintainer's.
- **Done** has what is released, and what kiran does with it.
- **kiran takes a repair by a release.** Its dependencies may be updated, as a change of its own with every gate run ([CLAUDE.md](../../CLAUDE.md)). Then the stand-in goes that is marked `UPSTREAM(Ln)` in `src/`: `grep -rn "UPSTREAM(L43)" src`. And the row here and in the plan is set to done.

## First of all

What one hears or sees, or what stops a game, most worth it first:

1. **kavach**: scripts on Windows, and a `wasmtime` that comes with the game (L60).

## By repository

### svara

What is left of `2026-12-30-a-stream-that-returns-after-each-sound` (L42): it speaks 376 words a minute, and hisses are 20 dB too loud. Both are a matter of taste for all who speak with svara, so they wait for the maintainer. kiran puts the sounds together itself: `_kiran_speech_step`.

### shravan

`2026-12-30-vorbis` (L37): most `.ogg` files of games have Vorbis in them, and only Opus is read. shravan says so since 2.12.8, and kiran hands it on. A decoder is a large piece of work, so it waits for the maintainer.

### kavach

| Issue | What is wrong | What kiran does until then | |
|---|---|---|---|
| `2026-12-30-modules-on-windows` (L60) | there is no bundle for modules there | no script runs on Windows; `kiran_wasm_available` is 0 | new |
| `2026-12-30-a-wasmtime-of-the-programs-own` (L60) | `wasmtime` is looked for in three folders, so a game can't bring its own | nothing: the player has to install it | new |
| `2026-12-30-memory-that-stays-for-each-call` (L60) | 1.4 kB for each call | nothing: 50 MB in an hour of ten calls a second | new |
| `2026-12-30-modules-that-stay-compiled` (L14) | each call takes 6 ms, or 20 to 30 on a busy machine | asks beside the game: `src/script_run.cyr` | new |

### dhvani

| Issue | What is wrong | What kiran does until then | |
|---|---|---|---|
| `2026-12-30-constructors-that-take-an-allocator` (L33) | memory that is never given back | leads it into an arena: `_kiran_heap_open` in `src/mix.cyr` | |
| `2026-12-30-the-streaming-resampler-works-out-its-weights-for-each-frame` (L48) | 1.7 ms of a block of 21 instead of 0.28 | nothing | |

### One each

| Repository, issue | What is wrong | What kiran does until then | |
|---|---|---|---|

### Done

| Repository | What is repaired | kiran |
|---|---|---|
| sankhya 3.5.1, itihas 2.7.2 | names that abaco and hisab have as well (L9, L67) | takes them with phase 10.4 |
| goonj 2.4.1 | the volume of a room of any shape (L6), and an answer where it ended the program (L39) | asks it whether a room has a hole, and lets it make the echo |
| prani 2.4.1 | a throat that goes on, voices of one level, and a stream of the whole call (L41, L43) | takes that stream: 365 lines fewer |
| svara 3.15.1 | a vibrato that moves (L45), glides in less than 1 ms (L46), and sound after sound, with an answer when there is no memory (L40) | the vibrato is on; a step takes no memory |
| majra 2.13.5 | `relay_free` (L59) | gives its relay back |
| raasta 2.1.1 | `raasta_buf_append` (L32) | calls it |
| hoosh 3.0.7 | two errors that named another reason (L61) | has an arm for each |
| impetus 2.1.1 | without memory nothing is done by half (L28), colliders and masses can be read (L27), and bodies turn by the exact rotation (L13) | reads no private record any more but for wings |
| ranga 2.5.1 | grey stays grey, and blurs are ten times as fast (L57) | nothing to change |
| shravan 2.12.9 | sound on Windows (L16), no silence (L36), films packet by packet (L47), and memory of the caller's for all that reads (L33) | half of `film_sound.cyr` is gone |
| ghurni 2.8.2 | memory of the caller's for all that it makes (L33) | builds machines in memory of their own, also beside threads |
| garjan 2.9.1, naad 2.3.8 | the same bits on every target (L35) | holds all sounds to one number |
| vanaspati 2.2.1 | an oak's height by its age, from forestry's tables (L68) | its oak and its bamboo grow by them |
| dravya 2.2.1 | what a material holds under pressure, and blows in 3 µs (L65) | takes the strengths |
| ushma 2.1.1 | heats of melting and boiling, ice and steam (L64) | takes the heats |
| bodh 2.1.1 | three laws within 1 ulp (L66) | keeps its own, as it needs nothing else of bodh |

### On their own roadmaps, without an issue of kiran's

pravash: a step for water with air above it (L30), and walls that count (L31). pavan: lift beyond the stall (L63). hisab: a small bundle for vectors (L8). kimiya and tanmatra: `q_value` has another unit in each (L10). goonj and pravash: both have a `logging_init` (L38).

## What waits for the pin

What concerns cyrius, its tools and its stdlib isn't filed. It is noted in the plan, §9, until the maintainer moves the pin, and is then theirs to decide (2026-12-30): **no tasks for these**.

L4 limits of the compiler · L17 public names below ganita's rounded functions · L18 bayan's digits of a number · L19 exact sums, filed in ganita's own repository at the maintainer's word · L20 `map_free_a` · L21 0 for a `*T` through a `dyn` · L22 an order by who waits for whom · L23 how many cores there are · L24 where an open file really is · L25 `cyrius test --win` and wine's server · L26 a long `#derive` · L29 `cyrius distlib` for bundles that stand on another · L33 arenas once there are threads · L34 `dce` with dhvani · L44 the warning about large static data · L58 UDP on Windows, and JSON's memory · L62 sandhi's memory and requests.

## Files there that aren't kiran's

These lie uncommitted beside them, from other work: three of 2026-12-24 in falak, one in sit, one in tarang, and a changed one in chitra. The copy of ganita beside kiran is old, and nobody writes there: its files belong to a copy on another machine of the maintainer's.
