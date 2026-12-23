# kiran Rust → Cyrius port plan

> **ACCEPTED, 2026-12-23**: the maintainer took D1 to D14 (§0.2) as proposed. **The port waits for the start gate (§1).** Nothing has
> been ported.
>
> **The goal**, in the maintainer's words: "The goal of this library is accuracy. The Rust crate says which features to
> carry over. Where its results and the accurate ones differ, accuracy wins. Truth comes from exact mathematics and cited
> sources, never from an implementation's output. Set one error limit for every function and never raise it. Port models
> documented as simplified as they are, and list better ones for later. Slower is acceptable for now; results must be
> identical on every target. Bring me each conflict with both values."
>
> **Two references, each with its own job:**
> - **Features** come from Rust **1.1.0**, read as text: functions, types, defaults, guards, limits, messages, tests.
> - **Correct values** come from exact arithmetic and cited sources. The Rust crate is run for one purpose only: to print
>   its side of a conflict.

| Thing | Value | Source |
|---|---|---|
| Rust source | kiran **1.1.0**, `0fc4e4e`. 8,870 lines of library code without tests, comments and blanks, in 32 files. The largest: `scene` 996, `world` 754, `asset` 693, `net` 636, `physics` 626 | counted 2026-12-23 |
| Public surface | 577 functions, 139 structs, 30 enums, 3 traits (`System`, `Renderer`, `GameState`), plus several hundred re-exported names of other crates | pattern counts |
| Rust tests | 706 unit tests ran; 25 integration, 5 CLI, 30 doc tests. 8 examples, 4 fuzz targets | 1.1.0's release run |
| Benchmarks | 119 criterion benches in 6 files, recorded in `bench-history.csv` | the same run |
| Number formats | f32 in scene, render, animation, audio, net, fluids and acoustics; f64 in the clock, physics, dynamics and the sciences | `src/` |
| Dependencies | 45 AGNOS crates: hisab and 44 optional ones, behind 17 feature flags and `full` | `Cargo.toml` |
| Dependents | salai (still Rust, uses only the core: `scene`, `world`, `render`), joshua (no local repo) | `~/Repos` |
| Toolchain | cyrius **6.7.24** | the maintainer; `cyrius --version` |
| Target | kiran **2.0.0** in Cyrius | this document |

---

## 0. Decisions

### 0.1 Carried from the sibling ports (already the maintainer's rules)

- **Rust 1.1.0 is the last Rust release.** A defect is fixed in the port, never in Rust.
- **No Rust in the tooling**, and no golden value that is "what Rust printed".
- **Everything ports.** An item leaves the 2.0.0 scope only for a written reason.
- **Three targets at every milestone**, with the same bits: x86_64 ELF, x86_64 PE (wine), aarch64 (qemu).
- **Range edges are swept inside each milestone**, not in an audit afterwards.
- **An upstream gap** gets a local stand-in marked `UPSTREAM(Ln)` and a row in §9.
- **Performance is measured, not gated.**
- **The maintainer does all git.** `VERSION` changes only on their word.

### 0.2 Accepted by the maintainer, 2026-12-23 ("Accept all")

D1 to D8 are particular to kiran. D9 to D14 follow the siblings.

| # | Question | Accepted | Not chosen |
|---|---|---|---|
| **D1** | **The error limit** | **1 ulp of the exact result, in the format the result is stored in**, for every function, with no allowance (§3.1). This is badal's accepted form. | 16 ulp plus the input's spread (pavan, khanij): looser, and unbounded near zero. ½ ulp (dravya): can't be proved for formulas of several inputs. |
| **D2** | **Functions that call a dependency** | kiran adds no error of its own. A dependency's result that misses the limit in kiran's stored format is an upstream request, or kiran computes it itself. **Whole simulations** (a physics or fluid step) have no closed-form result to measure against: they are ported as the dependency documents them, with the same bits everywhere (§3.2). | Claim the limit for a solver's trajectory: nobody could check it. |
| **D3** | **Follow camera** (C1) | The exact exponential `1 − e^(−smoothing·dt)`. The result then no longer depends on the frame rate. Games tuned to 1.1.0 catch up slightly slower. | Keep `smoothing·dt`. The crate does not document it as simplified. |
| **D4** | **Fixed steps** (C2) | Exact on the f64s given. Beside it, a constructor that takes the rate as whole numbers, `kiran_clock_with_rate(steps, seconds)`, because no f64 is exactly 1/10 or 1/60. | Only the f64 form: `0.1` then gives 9 steps in 1 s, which is exact but surprises. |
| **D5** | **Scene positions of physics bodies** (C5) | Read the decimal straight into the body's f64. | Go through f32, as 1.1.0 does. |
| **D6** | **`full`** | Dropped. All bundles together do not compile in one program on 6.7.24 or 6.8.0 (§2.2). CI builds every feature bundle alone, and the combinations that fit. | Wait for higher compiler limits. They are to be requested upstream (L4), not waited for. |
| **D7** | **Re-exports** | Not carried. Cyrius has one namespace: a program that lists prakash's bundle has prakash's names. The migration guide maps each old path to the new name. | Forwarding functions for several hundred names. |
| **D8** | **Scripting** | kavach 3.14.9's backend: it starts the `wasmtime` program in a sandbox. Linux only; elsewhere, or without `wasmtime`, scripting returns an error. Memory is now limited and output captured, which 1.1.0 could not do. | An interpreter of our own: a project of its own. |
| D9 | Version | 2.0.0, one release with all features | A series of partial releases |
| D10 | Names | `kiran_*`, `Kiran*`, `KIRAN_*`, private `_kiran_*`. goonj already defines 6 functions `kiran_occlusion_*`, `KiranOcclusionEngine` and `KiranResLayout`; kiran uses those and defines none of them | Another prefix |
| D11 | Component types | Rust finds a component by its type. Cyrius has no type identity at run time, so each type is registered once: `kiran_component_register(name, size, drop_fn)` returns its id | Names as keys: slower, and a typo compiles |
| D12 | Order | Wherever 1.1.0's order came from a hash map (physics sync, debug shapes, archetype columns, profiler averages), the order is that of the entity index or of first registration | — |
| D13 | Text and files | Scene TOML, JSON and error messages stay readable by and equal to 1.1.0's, except where a value in §3.3 changes | A new format |
| D14 | Oracle | MPFR and exact fractions, in C++ and Python, sharing no code with the port | — |

---

## 1. Start gate

The maintainer's rule: the port does not start until the remaining dependency ports are complete. **43 of the 45 are ported.**
All of the following must hold first:

| # | Condition | On 2026-12-23 |
|---|---|---|
| G1 | **raasta** 2.0.0 tagged, with a bundle. Needed by `navigation` | In progress: M0 part 4c; no library code yet |
| G2 | **tarang** ported, tagged, with a bundle. Needed by `media` | **Not started.** Rust 1.0.0 with an abandoned Cyrius 3.4.3 tree; no port plan |
| G3 | The work under way in dravya, hoosh and vanaspati is tagged | dravya is at 2.0.1 with tag 2.0.0, hoosh at 2.15.3 with tag 2.15.2; all three have uncommitted files |
| G4 | One hisab version for all bundles | Pinned tags are 3.4.1, 3.5.0 and 3.6.0. Proposed: 3.6.0 for the program, checked by each dependency's own tests |

**Versions that need cyrius 6.8.0 can't be used**: mabda 4.5.5 and vani 1.3.3. The port takes mabda 4.5.4 and vani 1.3.2, the ones
that 6.7.24 ships in its standard library.

When the gate opens, §1, §2.2 and §9 are checked again before any other work: the dependencies move weekly.

---

## 2. What is different in Cyrius

### 2.1 Language

| Rust 1.1.0 | Cyrius 2.0.0 |
|---|---|
| `World` with `TypeId` and `Box<dyn Any>`; `query2::<A, B>()` | registered ids (D11); a component is a block of its registered size; queries take ids and walk entity indices |
| Systems and commands as closures; `System`, `Renderer`, `GameState` traits | `cb(ctx, …)` through `callptr`; traits through `dyn` |
| `Result<T, KiranError>` with 7 variants | `Result` with a kiran error code; the same message text from `kiran_error_text` |
| `JobPool` catches a panicking job | Cyrius has no panics to catch. A job returns an error code, and a crash ends the program |
| serde derives on 79 types | hand-written JSON on bayan |
| `toml` crate for scenes | bayan 1.11's `bayan_toml_v_parse`: strict TOML 1.0, correctly rounded floats, nesting up to 128. It only reads; the writer for `save_scene` is kiran's own |
| `tracing` | sakshi, under `-D KIRAN_LOGGING` |
| `reqwest` and `tokio` for `ai` | hoosh's client bundle on sandhi; blocking calls with timeouts |
| `wasmtime` in the process | D8 |
| `winit` windows | soorat 2.0.1: the application owns a Wayland window. The GPU part of `rendering` is therefore Linux only |
| `clap` | `kiran run` and `kiran check` parsed by hand, with the text that `tests/cli.rs` checks |

### 2.2 How much fits in one program

Measured on 6.7.24 with an empty `main` and each feature's dependency bundles (43 of them; raasta and tarang have none yet):

| Bundles of | Result |
|---|---|
| `rendering`; `audio`; `behavior`; `astronomy`, each alone | compile (3.7 to 5.4 MB, unused code not removed) |
| `rendering audio physics ai scripting multiplayer` | compiles, 9.1 MB |
| the same with `voice fluids dynamics` | refused: more than 24 MB of source |
| `behavior biology chemistry astronomy world` | refused: more than 16,384 different float literals |
| everything | refused: more than 24 MB of source; with the comments removed, more than 4,194,304 tokens. It would also exceed the 1,024 struct limit: the bundles define 1,490 |

All four limits are unchanged in cyrius 6.8.0. So a game lists the features it uses, and kiran's own bundles must stay small.

A scan of the 43 bundles found 7 names defined twice: `decay_constant` and `q_value` (kimiya, tanmatra), `f64_approx_eq` and
`EPSILON_F64` (hisab, sankhya), `fit_polynomial` (kimiya, naad), `ERR_NONE` (goonj, majra, shravan), `logging_init`
(goonj, pravash). Probe P2 finds out what each does when both bundles are present.

---

## 3. Accuracy

### 3.1 The one limit

**Every number a kiran function computes is within 1 ulp of the exact result, in the format it is stored in. It is never raised.**

- *The exact result* is the documented formula in real arithmetic, at exactly the inputs given. A constant is the decimal its
  source prints: the smoothing factor of `ClockSync` is 1/10, not the f64 nearest to it.
- *1 ulp* is the distance between the two neighbouring f32s or f64s around the exact result. So a result is one of those two,
  and is the exact result itself where the format holds it.
- **State counts too.** A clock, a blend or a fade is within 1 ulp after any number of ticks, not only after one.
- **A decision is the one the exact value gives**: how many steps are due, whether a blend has ended, whether a box is visible.
- **Whole numbers and pixels are exact.** A pixel is the exact value of its documented step, rounded once.
- The same bits come out on every target.
- A function that can't meet the limit is not shipped.

f64 results hold the limit where the exact result and every step towards it lie between 1e-270 and 1e270, or are 0. Outside
that range a result is the IEEE one, never a wrong number of ordinary size. f32 results hold it for every finite input.

**How it is reached.** f32 functions evaluate in f64 or wider and round once. f64 functions evaluate in triple-double, as badal
does. Running sums are kept in an exact fixed-point accumulator, so that adding and comparing make no error at all.

### 3.2 What the limit does not say

- **How good a model is.** A simplified model is computed to 1 ulp and stays as simplified as it was (§3.5).
- **Physics and fluid steps.** kiran's part (which bodies, which forces, in which order, what is copied back) is exact. The step
  itself is impetus's or pravash's, with their documented accuracy. The gate for it is: the same bits on every target.

A dependency's f64 result that kiran stores as f32 has room to spare. Example: goonj's `atmospheric_absorption` is up to 26 ulp of
f64 from the exact value in 12 samples. As an f32 it is within the limit.

### 3.3 Conflicts found so far

Each row was run on Rust 1.1.0 and worked out exactly from the same inputs. "Exact" is rounded to the stored format. The full
sweep over every function is part of M0; it will find more.

**A. The answer itself changes.** C1, C2 and C5 were accepted with D3, D4 and D5. The others follow the maintainer's rule
that accuracy wins.

| # | Call | Rust 1.1.0 | Exact | Cause |
|---|---|---|---|---|
| **C1** | `FollowController::follow`, smoothing 5, target 1 m away, after 1 s | 0.9957873 at 30 fps<br>0.9945964 at 60 fps<br>0.9938351 at 144 fps | 0.993262 at any rate | `smoothing·dt` in place of `1 − e^(−smoothing·dt)` (D3) |
| | the same, one frame of 0.25 s | 1.0 | 0.7134952 | |
| **C2** | `GameClock`, step 1/60 s, `tick(1.0)`: steps consumed | 59 (`pending_fixed_steps` says 60) | 60 | repeated subtraction (D4) |
| | step 0.1 s, `tick(0.7)` | 7 (pending says 6) | 6 | the f64 0.1 is a little more than 1/10 |
| | step 0.1 s, `tick(1.0)` | 10 | 9 | the same; 10 with D4's rate form |
| **C3** | `RoomAcoustics::from_room`, a 10 × 8 × 3 m concrete room turned by 45° | volume 486.00003 m³<br>RT60 14.598136 s | volume 240 m³<br>RT60 7.208955 s | the volume of the bounding box is used for every room. Exact: the volume the walls enclose |
| **C4** | `AABB::is_visible`, default camera, box from (2.9780054, 3.7024512, 7.4049025) to x = 3.5405025 | culled | visible | f32 rounding at the frustum's edge. 2,207 of 600,000 boxes placed on that edge were culled wrongly. The documentation promises "a visible box is never culled" |
| **C5** | scene file, physics body at `[0.1, 9.81]` | 0.10000000149011612, 9.8100004196167 | 0.1, 9.81 | the f64 position is read through f32 (D5) |
| **C6** | `AnimState`, 1 s blend at 60 fps: the tick on which it ends | 61 | 60 | f32 running sum |
| **C7** | `AnimState`, 0.25 s blend at 0.1 s per tick: time in the new clip when the blend ends | 0.1 | 0.050000004 | the whole tick is counted, not the part after the blend's end |
| **C8** | `SoundSource::step_fade`, fade-out at 60 fps: ticks until it stops | 61 for 1 s, 121 for 2 s | 60, 120 | f32 running sum |
| **C9** | `NetInterpolation::advance`, 60 × 1/60 | 0.9999997, not complete | 1, complete | the same |
| **C10** | `FluidEmitter`, 1 particle/s, 60 ticks of 1/60 s | 0 | 1 | the same. 140 of 756 rate, tick and length combinations gave a wrong count |
| | 3 particles/s, 36,000 ticks of 0.02 s | 2160 | 2159 | |
| **C11** | `InterestArea::contains`, radius 1, point (0.6, 0.8, 0) | inside | outside (distance 1.00000002) | f32 squares |
| | radius 1.9e19, point 2e19 away | inside | outside | the squares overflow |
| **C12** | `MaterialBody::aluminum`, Young's modulus | 69 GPa | 68.9 GPa | no source in 1.1.0. 68.9 is the Aluminum Association's value for 6061-T6, as cited by dravya 2.0.1. The other three numbers agree, and so do all four of steel |

**B. The same answer with fewer wrong digits.**

| # | Call | Rust 1.1.0 | Exact | ulp |
|---|---|---|---|---|
| C13 | `AnimState::time` after 1 h at 60 fps | 3597.2068 | 3600.0002 | 11,442 |
| | after 4 h | 14355.02 | 14400.001 | 46,061 |
| | 60 ticks from 524,288 s (6 days) | 524288.0: it stands still | 524289.0 | 16 |
| C14 | `GameClock::elapsed`, 1 h at 144 fps | 3599.999999964119 | 3600.0 | 78,903 |
| C15 | `FlyController::fly`, 6,000 ticks, x | 593.3808 | 593.36383 | 278 |
| C16 | `OrbitController::apply`, distance 50, yaw 2, pitch −1.4, target (−7, 49, 3.5), y | −0.27248764 | −0.2724863 | 45 |
| C17 | `propagate_transforms`, 64 levels, worst matrix element | 0.017579243 | 0.017578648 | 319 |
| | its x position | 10.088749 | 10.088756 | 7 |
| C18 | `Camera::view_matrix`, from (3, 7, −2) to (0.1, 0.2, 0.3), worst element | −0.19053471 | −0.19053467 | 2.9 |
| C19 | `ClockSync`, offset at timestamps near 1.7e12 ms | 479.900146484375 | 479.9000244140625 | — |
| C20 | `AudioEngine::spatial_gain(99.9, 100)` | 0.0009999871 | 0.0009999848 | 20 |
| C21 | `NetInterpolation::current`, 16777216 → 1 at 0.3 | 11744052 | 11744051 | 1 |
| C22 | `ThermalBody::apply_heat`, 1,000 × 0.7 J | 293.70741360091586 | 293.7074136008918 | 423 |
| C23 | `AcousticsEngine::atmospheric_absorption_at`, 1 kHz, 50 %, 20 °C | 0.0046647293 | 0.0046647317 | 5 |
| C24 | `SimdVec::sum` of 1e8, 1, −1e8, 1 | 1 | 2 | — |
| C25 | scene file, scale `1.0000000596046447753906250000001` | 1.0 | 1.0000001 | rounded twice |

**C. Lost to overflow or underflow, although the result fits.**

| # | Call | Rust 1.1.0 | Exact |
|---|---|---|---|
| C26 | `AABB::center` of 3e38 and 3.2e38 | ∞ | 3.1e38 |
| C27 | `NetInterpolation::current`, −3e38 → 3e38 at 0.5 | ∞ | 0 |
| C28 | `PredictionBuffer::check_prediction`, (3e19, 4e19, 0) apart | ∞ | 5e19 |
| | (3e-23, 4e-23, 0) apart | 5.293956e-23 | 5e-23 |
| C29 | `FluidBody::compute_buoyancy`, 1e30 m³, 1e10 kg/m³, 1e-5 m/s² | NaN, ∞, NaN | 0, 1e35, 0 |

**D. Read in the code, not run**, because the profiler takes its times from the system clock.

| # | Call | Rust 1.1.0 | Exact |
|---|---|---|---|
| C30 | `FrameProfiler::average_fps`, frames of 16,666,666 and 16,666,667 ns | 60.0000024 | 60.0000006 |
| C31 | its default limit, documented as "60fps threshold" | 16.67 ms | 16.6666… ms (1000/60) |

**Checked, no conflict:** the exposure table of `ColorGrading` (all 256,256 combinations of −5 to 5 stops and 256 levels), the 0.2 and 0.8
luminance limits on flat frames, `doppler` on three samples, and the standard atmosphere's 288.15 K and 101,325 Pa.

**Not swept yet:** `physics.rs`, `gizmos.rs`, the portal, directivity and reverberation wrappers, input axes, frame histograms, and everything in
`dynamics`, `personality`, `biology`, `chemistry`, `astronomy` and `lore` that is not named above.

### 3.4 Who wins

1. A cited source or exact mathematics against Rust's number: accuracy.
2. Rust's documentation against its code: the documentation, if it is mathematically right.
3. A change of behaviour rather than digits: a row in the register, shown to the maintainer with both values before it is built.

The register is `docs/development/conflicts.md`: call, 1.1.0, exact, ulp, cause.

### 3.5 Simplified models: ported as they are, better ones for later

| Model in 1.1.0 | Better, after 2.0.0 |
|---|---|
| Speed of sound `331.3 + 0.606·T` (documented by goonj): 343.42 m/s at 20 °C, 307.06 at −40 °C | the ideal gas law `√(γRT/M)`: 343.23 and 306.10 |
| Sabine's reverberation time for every room | Eyring or Fitzroy for absorbent or uneven rooms; both are in goonj |
| `doppler` at a fixed 20 °C | use the room's temperature; `doppler_at_temp` exists |
| Linear distance gain `1 − d/max` | the inverse distance law |
| `PlantState::mature`: leaf, stem and root mass as 0.1, 0.5 and 0.3 × height | a cited allometric law (mass over height or diameter) |
| `MetabolicProfile`: low energy below 0.2, low oxygen below 0.1 | thresholds from cited physiology, through sharira and rasayan |
| Buoyancy from a submersion fraction the caller supplies | the submerged volume from the collider's shape |
| Colour grading on encoded pixel values, with rounding to 8 bits after every step | linear light, one rounding at the end |
| Round-trip time split in half by `ClockSync` | a filter that prefers the fastest round trips (NTP, RFC 5905) |

---

## 4. Scope

### 4.1 Bundles

| Bundle | Rust feature | Needs |
|---|---|---|
| `dist/kiran.cyr` | the core: `world`, `archetype`, `pool`, `job`, `state`, `scene`, `reload`, `asset`, `input`, `render`, `animation`, `gizmos`, `profiler` | hisab |
| `kiran-physics`, `kiran-physics-3d` | `physics`, `physics-3d` | impetus, or impetus-3d |
| `kiran-fluids` | `fluids` | pravash |
| `kiran-navigation` | `navigation` | **raasta** |
| `kiran-audio` (with acoustics) | `audio` | dhvani, naad, shravan, goonj, garjan, ghurni |
| `kiran-voice` | `voice` | svara, shabda, prani |
| `kiran-media` | `media` | **tarang** |
| `kiran-rendering` | `rendering` | soorat, prakash, ranga; mabda 4.5.4 |
| `kiran-net` | `multiplayer` | majra |
| `kiran-script` | `scripting` | kavach |
| `kiran-ai` | `ai` | hoosh's client bundle |
| `kiran-behavior` | `behavior` | bhava, bodh, mastishk, jantu |
| `kiran-dynamics` | `dynamics` | bijli, dravya, ushma, pavan |
| `kiran-biology`, `kiran-chemistry`, `kiran-astronomy`, `kiran-world` | the same names | their 4, 4, 5 and 4 crates |

The scene loader calls physics and audio when they are present. In the core it does so through registered handlers, so that the core bundle
needs neither.

### 4.2 Kept as they are

- Every safety limit: 10 MB scene files, 77 levels in `save_scene`, 256 MB assets, 4,096 queued messages and 64 MB, 16,384 remembered
  sequence numbers, 10,000 entities per snapshot, 1 MB input, 256-byte node ids, 1,024 script messages.
- The known limits in the [roadmap](roadmap.md). They are design questions, not accuracy, and stay on the roadmap for after 2.0.0. The
  two on scripting go away with D8.
- `AssetPipeline::process`, documented as a pass-through.

### 4.3 Changed on purpose

- 2.0.0 has 3D body orientation if impetus-3d gives it (probe P5). 1.1.0 had one angle.
- A panicking job (§2.1), re-exports (D7), `full` (D6).

---

## 5. M0, the preparation

1. Check the start gate and this plan again. Freeze the Rust source with `cyrius port` into `rust-old/`.
2. Scaffold: `cyrius.cyml` on 6.7.24, bundles, CI for three targets, `docs/development/state.md`.
3. ADRs 005 (the port, supersedes 003 on the sandbox), 006 (the one limit), 007 (component ids and order), 008 (exact running sums).
4. The oracle: MPFR in C++ for functions, exact fractions in Python for state and decisions.
5. The conflict sweep over every function of kiran. New rows of group A go to the maintainer before M1.
6. The test ledger: each of the 766 Rust tests gets a Cyrius counterpart or a written reason.
7. `scripts/gates.sh`, and faults planted on purpose to prove that each gate can fail.

| Probe | Question |
|---|---|
| P1 | Which feature combinations compile, with all 45 bundles present? How large are they with unused code removed, on aarch64 and PE too? (raasta measured that aarch64 and PE keep hisab's unused 2 MB) |
| P2 | What do the 7 doubled names do? |
| P3 | Do callbacks, `dyn` and capturing closures behave the same on three targets? Closures take 3 parameters on Windows |
| P4 | What does the exact accumulator cost per tick, for 10,000 animated entities? |
| P5 | Does impetus-3d give a full orientation, and the same bits on three targets through kiran's calls? |
| P6 | Does kavach accept what `ScriptEngine` passes, and what happens without `wasmtime`? |
| P7 | Which dependencies give different bits on different targets? Cyrius's own `exp` and `ln` only promise 1 ulp, "NOT bit-identical". goonj's 18 sampled results were identical |

---

## 6. Milestones

Every milestone ends with the full gate run: build and tests on three targets, the truth gate, the bit digest, `fmt`, `lint`, `vet`, `audit`,
coverage of at least 80 %, the fuzzers, the benchmarks, the CHANGELOG and `state.md`.

| Milestone | Work | Conflicts |
|---|---|---|
| **M0** | §5 | all |
| **M1 Foundation** | errors, memory, exact accumulator, wide arithmetic, JSON, TOML reader and writer, logging | C25 |
| **M2 World** | entities, component ids, queries, commands, bundles, resources, events, scheduler, state machine, change tracker, archetypes, **clock** | C2, C14 |
| **M3 Pools and jobs** | pools, frame arena, `SimdVec`, SoA types, job pool | C24 |
| **M4 Scene** | transforms, hierarchy, prefabs, materials, load, save, hot reload, watcher; the scene fuzzer | C5, C17 |
| **M5 Core complete** | input, cameras, culling, animation, gizmos, profiler, assets, the `kiran` program. From here salai's three modules exist | C1, C4, C6, C7, C13, C15, C16, C18, C26, C30, C31 |
| **M6 Physics** | physics in 2D and 3D, fluids, navigation | C10, C29 |
| **M7 Sound** | audio, acoustics, voice, media | C3, C8, C20, C23 |
| **M8 Rendering** | the soorat renderer, colour grading, frame histogram | — |
| **M9 Net, scripts, AI** | multiplayer, scripting, LLM requests | C9, C11, C19, C21, C27, C28 |
| **M10 Worlds** | dynamics, behavior, biology, chemistry, astronomy, world | C12, C22 |
| **M11 Release 2.0.0** | every bundle, 8 examples, 119 benchmark twins, migration guide, documents; `VERSION` on the maintainer's word | register closed |

**Order:** M0 → M1 → M2 → M3 → M4 → M5. M6 to M10 need only M5 and can come in any order.

---

## 7. Testing

- **Truth**: the port's own output against the oracle, on the inputs of games and on range edges. Fails at the first result past 1 ulp.
- **State**: clocks, blends, fades, interpolation and emitters over at least 1,000,000 ticks, with constant and with random frame times.
- **Decisions**: inputs on the boundary and one ulp to each side.
- **Bits**: one digest per module, equal on three targets and for any number of worker threads.
- **Order**: the same world built in different insertion orders gives the same physics.
- **Files**: every scene and message that 1.1.0 wrote is read back.
- **Hostile input**: the four fuzz targets, and one for network messages.

---

## 8. Performance

Expected to be slower in the transform, culling and camera paths, since they evaluate wider than f32. Accepted by the maintainer. The benchmark twins
record both columns, and the roadmap gets the list of what to make faster after 2.0.0.

---

## 9. Upstream ledger

| # | Where | Request | Needed by |
|---|---|---|---|
| L1 | raasta | Its port to 2.0.0, with what `nav.rs` calls: grid, navmesh, path following | start gate |
| L2 | tarang | Its port. It has no plan yet, and an open issue: `F64_255` collides with mabda's constant | start gate |
| L3 | hisab's users | One hisab tag for all bundles (G4) | start gate |
| L4 | cyrius | Higher limits for source size, tokens, structs and float literals. Affects every program that combines many bundles | after 2.0.0 |
| L5 | kimiya, tanmatra, sankhya, naad, goonj, majra, shravan, pravash | A prefix for the 7 doubled names, depending on P2 | M6 to M10 |
| L6 | goonj | The enclosed volume of any closed room (C3), so that kiran need not compute it | M7 |

Nothing has been filed. Each row is checked against the target's issues and CHANGELOG first.

---

## 10. Risks

| Risk | Handling |
|---|---|
| The gate takes long, and the dependencies change meanwhile | §1 is checked again at the start; no kiran code depends on today's names |
| A game needs more features than fit in one program | P1 publishes the combinations that fit; L4 |
| A repaired value breaks a game's tuning (C1 above all) | the migration guide lists each with both values |
| Exact sums cost too much for many entities | P4 measures it before M1; the accumulator can be smaller for f32 inputs |
| A dependency gives different bits on another target | P7 finds it; the function is requested upstream or computed in kiran |
| The oracle and the port share a mistake | the oracle is written from definitions and sources, by another method, without the port's code |

---

## 11. After 2.0.0

The better models of §3.5; the known limits of the roadmap; speed; salai and joshua on the bundles; the zugot recipe.
