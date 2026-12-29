# Contributing to Kiran

Kiran is being ported from Rust to Cyrius ([port plan](docs/development/kiran-port-plan.md)). The Rust crate 1.1.0 is frozen in `rust-old/`: it says which features there are, and is never edited.

## Setup

```sh
git clone https://github.com/MacCracken/kiran
cd kiran
cyrius deps                                # vendors the pinned stdlib and hisab into lib/
cyrius build src/main.cyr build/kiran
cyrius test
```

You need the Cyrius toolchain at the version pinned in `cyrius.cyml`. The runs for the other targets need `qemu-aarch64` and `wine`. The [oracle](docs/guides/oracle.md) needs Python 3, GMP, MPFR and a C++ compiler. No Rust.

## Development process

1. One phase at a time, in the plan's order (§6)
2. The oracle first: where the right value comes from is written down before the function
3. The function, its tests and its benchmark
4. The cleanliness check below, on three targets
5. A review of what was written: correctness, memory, hostile input, speed
6. Documents: CHANGELOG, [`state.md`](docs/development/state.md), the conflict register, an ADR if something was decided

### Cleanliness check

```sh
cyrius fmt --check <files>
cyrius lint <files>                        # exits 0 with warnings: read its output
cyrius doc --check <files>                 # every function has a comment
cyrius vet src/main.cyr
cyrius deps --verify
cyrius test                                # must be free of warnings, not just pass
cyrius test --bounds
cyrius test --aarch64
cyrius test --win                          # wine can lose output and still exit 0: read the summary lines
python3 scripts/oracle/cross.py            # if you touched the oracle; also exact_check.py and faults.py
```

## Tests

- An expected value comes from exact mathematics, a cited source or the oracle, never from what the code or the Rust crate printed
- A repair needs a test that fails without it
- A test that ports Rust tests names them in its comment

## Pull requests

1. Fork, and branch from `main`
2. One logical change for each commit
3. Tests, and a CHANGELOG entry if behaviour changes
4. The cleanliness check passes

By contributing, you agree that your contributions are licensed under GPL-3.0-only.
