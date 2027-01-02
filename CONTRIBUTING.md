# Contributing to Kiran

Kiran was ported from Rust to Cyrius ([port plan](docs/development/kiran-port-plan.md)). The Rust crate 1.1.0 is frozen in `rust-old/`: it says which features there have to be, and is never edited.

## Setup

```sh
git clone https://github.com/MacCracken/kiran
cd kiran
cyrius deps --features physics,physics-3d,fluids,navigation,audio,voice,models,images,rendering,multiplayer,scripting,ai,dynamics,behavior,biology,chemistry,astronomy,world,window,menus  # vendors the pinned stdlib and all libraries into lib/
cyrius build src/main.cyr build/kiran
cyrius test
```

You need the Cyrius toolchain at the version pinned in `cyrius.cyml`. The runs for the other targets need `qemu-aarch64` and `wine`, and the suites for scripts [`wasmtime`](https://wasmtime.dev). The [oracle](docs/guides/oracle.md) needs Python 3, NumPy, GMP, MPFR and a C++ compiler. What draws needs a graphics card, gcc, and mabda with its library beside this folder ([how](docs/guides/graphics.md)); without them that check is skipped. No Rust.

## Development process

1. One phase at a time, in the plan's order (§6)
2. The oracle first: where the right value comes from is written down before the function
3. The function, its tests and its benchmark
4. The cleanliness check below, on three targets
5. A review of what was written: correctness, memory, hostile input, speed
6. Documents: `scripts/reference.py` and `scripts/ledger.py` write two of them, then CHANGELOG, [`state.md`](docs/development/state.md), the conflict register, an ADR if something was decided

### Cleanliness check

```sh
bash scripts/gates.sh                      # everything, in seven minutes or more; CI runs the same script
bash scripts/gates.sh hygiene ledger elf   # some parts; the script lists them
python3 scripts/gates_faults.py            # if you touched the gates: plants faults and sees whether they are caught
```

It checks the lock, format, line length and comments, the documents (links, names of calls, levels, the [reference](docs/reference/README.md)), the [ledger](docs/development/ledger.md), the [oracle](docs/guides/oracle.md), and every suite on four targets, whose output has to be equal. A part whose tool is missing is skipped by name.

## Tests

- An expected value comes from exact mathematics, a cited source or the oracle, never from what the code or the Rust crate printed
- A repair needs a test that fails without it
- A test that ports Rust tests names them in its comment, `# rust src/world.rs: clock_tick, clock_zero_dt`. So does a function in `src/` that ports a public item, `# rust src/world.rs: GameClock::tick`. `scripts/ledger.py --open 2.4` lists what a phase still has to port, and `scripts/ledger.py` writes the ledger
- A fuzzer ends with `assert_summary()` or `poison_sweep()`: without one a write past its last block goes unseen
- `cyrius fuzz` always begins with the same number. `scripts/fuzz_more.py 5` lets every fuzzer begin with five others, and `scripts/fuzz_more.py 5 strangers` only one; a failure names its number, and `--from` begins with that again

## Pull requests

1. Fork, and branch from `main`
2. One logical change for each commit
3. Tests, and a CHANGELOG entry if behaviour changes
4. The cleanliness check passes

By contributing, you agree that your contributions are licensed under GPL-3.0-only.
