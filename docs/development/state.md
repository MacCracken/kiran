# kiran — Current State

> Refreshed with every phase. CLAUDE.md is preferences, process and procedures (durable); this file is **state** (volatile).

**Last updated**: 2026-12-29

## Version

**1.1.0** in `VERSION`, which stays there until the port's release milestone (M11) sets 2.0.0. The Rust crate 1.1.0 (tag `1.1.0`, 2026-12-23) is the last Rust release, and what is ported.

## Questions for the maintainer

On 2026-12-29 the maintainer stopped the work, because formats and wording had been chosen without asking them. **Ask before choosing a format or a wording, one question at a time, in plain words, with what each answer changes. And before writing anything, look whether a library here has it.**

| # | Question | Answer |
|---|---|---|
| 1 | How are scenes written? | 2026-12-29: in CYML as a list of entries, like cyrius-yeomans-descent's zone files, and in TOML as in 1.1.0. Both work ([ADR 010](../adr/010-scenes-in-cyml-and-toml.md)) |
| 2 | Which format do network messages and component data have? 1.1.0 sent JSON. The compiler's `#derive(Serialize)` writes and reads JSON, with the same bytes on three targets, so nothing has to be written by hand, as the plan's §2.1 has it | open; the rest of phase 1.3 waits for it |
| 3 | How are errors, log lines and the `kiran` command worded? Those in `src/error.cyr` and `src/log.cyr` are copied from 1.1.0; `entity Entity(3v1) does not exist` has Rust's debug form in it. And is an error a record with its text, or a code with one fixed sentence, as in katachi, hada and tawami ([ADR 009](../adr/009-errors-with-their-text-inside.md), only proposed)? | open |
| 4 | May `KiranBuf` (`src/memory.cyr`) go? The stdlib's `vec`, `str_builder` and arenas do its work; scenes use them already. Only the tests use it | open |

## Port progress

The plan of record is [`kiran-port-plan.md`](kiran-port-plan.md): 44 phases in 12 milestones.

| Phase | Status |
|---|---|
| **0.1 Freeze and scaffold** | done 2026-12-29 |
| **0.2 The probes P1 to P7** | done 2026-12-29 |
| **0.3 The oracle** | done 2026-12-29 |
| **0.4 The conflict sweep of the core** | done 2026-12-29 |
| **0.5 The conflict sweep of the rest** | done 2026-12-29 |
| **0.6 The ledger and the gates** | done 2026-12-29 |
| **1.1 Errors, memory, logging** | done 2026-12-29 |
| **1.2 Exact sums and wide arithmetic** | done 2026-12-29 |
| 1.3 JSON, CYML and TOML | scene files done 2026-12-29; JSON waits for question 2 |
| M2 to M11 | — |

### Phase 1.3, scene files, 2026-12-29

- **`table.cyr` and `scene.cyr`**: a scene from CYML or TOML into one record, and back as either. 1.1.0's TOML scenes load as they are. bayan parses both; kiran takes the values, checks them, and says the line of a mistake.
- **Memory**: a scene lies in one arena of the stdlib's, and goes with it. `KiranBuf` is not used.
- **Numbers**: 1,500 decimals for each of the three references of scene files, none wrong, and the same bits by both formats (C5, C25).
- **Tests**: 142 checks, among them 13 of the Rust tests; a fuzzer that breaks files at random and holds what loads against itself after it was written; every single allocation refused once.
- **Mistakes on purpose**: 65. The first run on a green suite missed 19, which showed gaps in the tests, now closed. Six are left: two are leaks, which `tests/consumer.cyr` sees and a suite can't, and four change nothing that could be seen.
- **Found by the fuzzer**: a number in the middle between two f32s was written with digits that give the other one, and a line inside of a text was taken for a header. Both are repaired.
- **Known difference**: TOML scenes go 62 levels deep and not 77 (plan §4.2).
- **Not here yet**: files by their path, `validate_scene`, and everything with a world. They stay in 4.2 and 4.3.

### Phase 1.2, 2026-12-29

- **`sum.cyr`**: sums that make no error, of f32s (48 bytes), of products of two f32s (80) and of f64s, each times a count if need be (280). What is read is the nearest number. A million frames of 1/60 s are exact, and so are a million uneven ones, looked at a thousand times.
- **`wide.cyr`**: triple-doubles, about 159 bits: +, −, ×, ÷ and √ to 2^-147, and one rounding to an f64 or an f32 at the end. The steps are ganita's (L17).
- **The truth gate is open**: `tests/answers.cyr` answers the oracle. **95,046 calls, none wrong**, and in the gate the same answers on x86_64, aarch64 and Windows, to the last character.
- **References**: 78 now. Twelve are for the port's own arithmetic, with a kind of result of their own for triple-doubles.
- **Mistakes on purpose**: 48 in the new modules. The first run missed 10. Four showed gaps in the tests, now closed: subtraction had never been held against the oracle, sums below 0 with empty low words, the normal form, ties below 0. Three showed conditions that did nothing, which are gone. Three change nothing that could be seen.
- **Speed** (load of 9): a frame of an entity 0.11 µs with f32s and 0.17 with f64s, as in the probe; a wide product and sum 0.21, a quotient and its root 0.56.

### Phase 1.1, 2026-12-29

The first code of the port, 346 lines in four modules.

- **`error.cyr`**: `KiranError` with 1.1.0's seven variants and texts, letter for letter, and two codes of the port's own. The text lies in the record ([ADR 009](../adr/009-errors-with-their-text-inside.md)).
- **`text.cyr`**: texts of a limited length that need no memory and never split a character, for errors and log lines.
- **`memory.cyr`**: `KiranBuf`, which grows and is given back. A refused allocation leaves it as it was.
- **`log.cyr`**: 1.1.0's events in tracing's form, on sakshi. Without `-D KIRAN_LOGGING` nothing of it is compiled.
- **The bundle** `dist/kiran.cyr` needs `freelist` and `float_text` from the stdlib. A program in a project of its own uses it on all three targets, with logging and without.
- **Tests**: 36 small mistakes were put into the modules, one at a time. The first run of the suites missed 6. Four of them got a check; the other two change nothing that could be seen.
- **The gates** check the bundle, coverage and benchmarks as well, and go into folders. 39 planted faults are all refused.
- **Wine in CI**: on Ubuntu its server lies outside of the PATH, which ayatsuri's CI ran into. The script finds it now.
- **Speed** (one core, quiet): a failure 7 ns without its text and 208 ns with it; adding a record of 64 bytes 58 ns.

### Phase 0.6, 2026-12-29

M0 is complete: every function of 1.1.0 that calculates has a source for its right values, and every gate has refused a fault planted for it.

- **The [ledger](ledger.md)**: 768 tests, 911 public items, 119 benches, 8 examples and 4 fuzz targets, each with the phase that ports it. A comment `# rust <file>: <name>` in the Cyrius source says what is ported. Once the plan ticks a phase, `scripts/ledger.py --check` refuses
  whatever is still missing from it. 16 tests are not carried: 15 only test another library's re-export (D7), one guards against a peculiarity of tokio.
- **A count put right**: 1.1.0 has 768 tests, not 766. Two only run when a feature is off, so the release run with all features did not show them.
- **The gates**: `scripts/gates.sh` runs everything in under a minute, and CI runs the same script. Two of its parts wait for something to look at: `truth` for the port's first functions (1.2) and `fuzz` for the first fuzzer (2.3). Coverage, benchmarks and the bit digest join
  with the first module.
- **Planted faults**: 30, all refused by the part that is there for them. The first round showed three gaps, now closed: a program that answers nothing passed for right, a skipped part was called ok, and a write past the last block of a fuzzer went unseen.
- **CI** failed on it at first (1d1a638): the job that plants faults also took the two that need qemu and Wine, which it does not have. Every other job passed. Repaired in 1.1.

### Phase 0.5, 2026-12-29

Physics, sound, acoustics, network, navigation, fluids, colour, personality and the sciences are held against the oracle. The [register](conflicts.md) now covers all of 1.1.0.

- **23 new rows**, C53 to C75: 6 change an answer, 15 only digits, 2 are lost to overflow.
- **C53 to C58** change an answer. The maintainer accepted all six on 2026-12-29.
- **References**: 66 now, by both methods. `cross.py` confirms 87 known conflicts. Of the values of 1.1.0 in them, all that the crate can be asked for were read off it again.
- **The libraries that the port calls**: goonj 2.4.0 is right in 4,520 calls out of 4,520 and raasta 2.1.0 in 3,004 out of 3,004. bhava 3.2.0 keeps a mood in f32, which drifts (L15).
- **A mistake of the oracle's own**, found by the sweep: a frame that is white to 80 % counted as overexposed. Both methods had it, because both were written from the same wrong reading. The frame is among the edges now.
- **Released since**: majra 2.13.2 and dhvani 2.12.5. With their small bundles `audio` and `multiplayer` compile on all three targets, and nothing is missing from them (L7, L11). New on the list: sound files on Windows, in shravan (L16).

### Phase 0.4, 2026-12-29

The core of 1.1.0, `world` to `profiler`, is held against the oracle. Every conflict is in the [register](conflicts.md), which has taken over the plan's table.

- **21 new rows**, C32 to C52: 5 change an answer, 12 only digits, 4 are lost to overflow or underflow. 46,000 calls were made for them, with inputs as games have them, on edges, and with f32s of any size.
- **C32 to C36** change an answer: the documentation says one thing and the code does another. The maintainer accepted all five on 2026-12-29.
- **References**: 57 now, 6 more than in 0.3, by both methods. `cross.py` confirms 66 known conflicts.
- **The tool**: `scripts/oracle/sweep.py` takes any program that answers calls. A program that answers exactly passed all of 1,782 calls, and one that is a step off was caught in all of them. From M1 on it judges the port.
- **1.1.0's side** was read off the crate, built outside `rust-old/`. Its 42 values in the core were run a second time and are as printed.

### Phase 0.3, 2026-12-29

The [oracle](../guides/oracle.md) is in `scripts/oracle/`: 51 references, each worked out in exact fractions in Python and once more with GMP and MPFR in C++.

- **Agreement**: with 120 random inputs for each function, the edges and the rows of the plan, 20,631 numbers and 2,002 decisions agree, and none differs. CI runs 30 for each, which takes 13 s on an idle machine.
- **The plan's conflicts**: all rows that the plan had come out as printed there: 45 results by both methods, and C13 after 4 h by the formula alone, as 864,000 ticks take too long one by one. C12 is a citation, so there is nothing to work out. The plan now gives the inputs of C15, C17, C19 and C22, which it had left out.
- **Within the limit after all**: 1.1.0's values for C21 and C25 are neighbours of the exact ones, so the limit alone would let them pass. They stay in the table: a port that rounds once gives the nearest value.
- **Planted faults**: 12, all caught. The first round missed one, a point exactly on an edge, because no input lay there. There are now 69 inputs on edges.

### Phase 0.2, 2026-12-29

All seven probes are answered, in [`probes.md`](probes.md), and none changes a decision. `scripts/probes/run.py` runs a probe on three targets and compares; `scripts/port-fit.py` got `--sizes`, `--pairs` and `--missing`. P3 stays as a suite.

- **Found missing**: abaco, sankoch and vani for `audio`, avatara for `world`.
- **Gaps in parity that lie elsewhere**: two pairs of features and the largest game don't compile (plan §2.2). The repairs that this needs in other projects are in the plan's §9 (L5, L7, L9 and L11). All but L9 are released.
- **For the maintainer**: what concerns the language and its tools (L4) is collected, and not filed.

### Phase 0.1, 2026-12-29

- **The start gate**: raasta's bridges are out (2.1.0, tagged). tarang isn't ported, and nothing in 1.1.0 calls it. The maintainer said on 2026-12-28 to begin after tawami's 0.1.0.
- **The freeze**: `cyrius port .` moved the crate to `rust-old/`. Its scripts, guides, README, contributing guide, overview and list of dependencies were put there by hand. All 89 files of the tag `1.1.0` are present, and 85 are
  byte for byte the tag's. The other four live on at the top: `.gitignore`, `CHANGELOG.md`, `LICENSE` (its notice was corrected after the tag) and the roadmap.
- **The scaffold**: `cyrius.cyml` on 6.7.24 with hisab 3.6.0, locked; a program that says where the port stands; one suite that holds hisab and ganita to values worked out apart from them.
- **The documents**: ADRs 005 to 008, `CLAUDE.md` and `CONTRIBUTING.md` for Cyrius, this file.
- **CI**: the suite on x86_64, with checked bounds, on aarch64 and on Windows; build, format, line length and comments.
- **Checks**: the suite passes on all four, without a warning. Three planted faults were caught: a wrong sign, an edited file in `lib/`, and an f64 compared with a whole number.

## Toolchain

- **Cyrius pin**: `6.7.24` (in `cyrius.cyml [package].cyrius`)

## Source

- **Rust 1.1.0**: 23,994 lines at `rust-old/`, 8,550 of them library code without tests, comments and blanks. Frozen.
- **Cyrius**: `text`, `error`, `memory`, `sum`, `wide`, `table`, `scene` and `log`. `VERSION` says 1.1.0 until the release (M11), and so does the head of `dist/kiran.cyr`.

## Tests

Eight suites with 286 checks, the answers to the oracle, three fuzzers and two benchmarks. Of the 768 Rust tests 13 are ported: 752 are to be, and 16 are not carried, each with its reason in the [ledger](ledger.md).

## Dependencies

- **hisab** 3.6.0, the whole bundle
- stdlib: see `cyrius.cyml`; for tests, assert and bench, and sakshi for those with logging

The others join in the phase that first needs them. Their versions on 2026-12-28 are in the plan's §1.3.

## Consumers

salai (Rust, uses the core: `scene`, `world`, `render`) and joshua, both on crates.io's 1.x. Nobody uses the Cyrius port yet.
