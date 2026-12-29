# kiran Rust → Cyrius port plan

> **ACCEPTED, 2026-12-23**: the maintainer took D1 to D14 (§0.2) as proposed. **Brought up to date on 2026-12-28**: 44 of the 45
> dependencies are ported, all on cyrius 6.7.24. Only tarang is missing, and no line of kiran calls it (§1.2). The work
> is cut into phases (§6). **The port began on 2026-12-29** with phase 0.1, after raasta's bridges (D15). Where it stands is in [`state.md`](state.md).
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
| Rust source | kiran **1.1.0**, `0fc4e4e`. 8,550 lines of library code without tests, comments and blanks, in 32 files. The largest: `scene` 996, `world` 754, `net` 636, `physics` 626, `audio` 446 | counted 2026-12-28 |
| Public surface | 577 functions, 139 structs, 30 enums, 3 traits (`System`, `Renderer`, `GameState`), plus several hundred re-exported names of other crates | pattern counts |
| Rust tests | 706 unit tests ran; 25 integration, 5 CLI, 30 doc tests. 8 examples, 4 fuzz targets | 1.1.0's release run |
| Benchmarks | 119 criterion benches in 6 files, recorded in `bench-history.csv` | the same run |
| Number formats | f32 in scene, render, animation, audio, net, fluids and acoustics; f64 in the clock, physics, dynamics and the sciences | `src/` |
| Dependencies | 45 AGNOS crates: hisab and 44 optional ones, behind 17 feature flags and `full`. 44 are ported (§1.3) | `Cargo.toml`, `~/Repos` |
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
| **D8** | **Scripting** | kavach's backend (3.14.10 today): it starts the `wasmtime` program in a sandbox. Linux only; elsewhere, or without `wasmtime`, scripting returns an error. Memory is now limited and output captured, which 1.1.0 could not do. | An interpreter of our own: a project of its own. |
| D9 | Version | 2.0.0, one release with all features | A series of partial releases |
| D10 | Names | `kiran_*`, `Kiran*`, `KIRAN_*`, private `_kiran_*`. goonj already defines 6 functions `kiran_occlusion_*`, `KiranOcclusionEngine` and `KiranResLayout`; kiran uses those and defines none of them | Another prefix |
| D11 | Component types | Rust finds a component by its type. Cyrius has no type identity at run time, so each type is registered once: `kiran_component_register(name, size, drop_fn)` returns its id | Names as keys: slower, and a typo compiles |
| D12 | Order | Wherever 1.1.0's order came from a hash map (physics sync, debug shapes, archetype columns, profiler averages), the order is that of the entity index or of first registration | — |
| D13 | Text and files | Scene TOML, JSON and error messages stay readable by and equal to 1.1.0's, except where a value in §3.3 changes | A new format |
| D14 | Oracle | MPFR and exact fractions, in C++ and Python, sharing no code with the port | — |

### 0.3 When the port starts

| # | Question | Answer | Proposed |
|---|---|---|---|
| **D15** | **May the port start before tarang is ported?** | **Not before raasta's bridges (2.1.0) are done**, by the maintainer's word of 2026-12-28: "we will wait until at least the raasta bridges are done". Whether it then waits for tarang too was to be asked again. On 2026-12-28 they said to begin once tawami 0.1.0 is done, and raasta 2.1.0 came out the same day: **the port began on 2026-12-29, without tarang**. | To start at once. `media.rs` has six re-exports of tarang and no call of it, and re-exports are not carried (D7). What is left, `MediaSource` and `PlaybackState`, needs nothing but the core. |

### 0.4 Pins

**The maintainer moves pins, for all projects together.** The port stays on cyrius 6.7.24. A dependency enters kiran's manifest in the phase that first
needs it, at its newest version on the 6.7 line, and stays there. A repair that exists only on a newer line is worked around, and noted in §9.

---

## 1. Start gate

The maintainer's rule of 2026-12-23: the port does not start until the remaining dependency ports are complete. On 2026-12-28 they added: not before
raasta's bridges are done, at the least.

### 1.1 The conditions

| # | Condition | On 2026-12-23 | On 2026-12-28 |
|---|---|---|---|
| G1 | raasta 2.0.0 tagged, with a bundle. Needed by `navigation` | in progress | **met**: 2.0.0 is out, and every type and function that `nav.rs` uses is in it. The audit for 2.0.1 is under way; it changes answers, not calls |
| G2 | tarang ported, tagged, with a bundle. Needed by `media` | not started | **not waited for** (D15) |
| G3 | The work under way in dravya, hoosh and vanaspati is tagged | uncommitted | **met**: 2.2.0, 3.0.4 and 2.2.0, nothing uncommitted |
| G4 | One hisab version for all bundles | 3.4.1, 3.5.0 and 3.6.0 | **met**: all 20 that pin hisab have 3.6.0 |
| G5 | raasta's bridges (2.1.0) are done | — | **met**: tagged on 2026-12-28 |

### 1.2 What is still being worked on, and what it holds up

The maintainer's order: raasta's audit (2.0.1), its bridges (2.1.0), then tarang. drishti, the video decoders that tarang needs, is in progress (0.9.8).

| Work | What kiran needs of it | Holds up |
|---|---|---|
| raasta 2.0.1 | navigation takes the version that is tagged by then | phase 6.4, if anything |
| raasta 2.1.0, bridges to impetus, jantu and pavan | nothing: `nav.rs` doesn't use them | the start (G5) |
| drishti | nothing directly; tarang does | — |
| tarang | nothing: see D15 | perhaps the start (G2) |

**Playing media is not part of the port.** 1.1.0 has the component that says what is to be played, and no system that plays it. Once tarang is ported,
that is a new feature, after 2.0.0 (§11).

### 1.3 The dependencies on 2026-12-28

The newest tag of each; all have cyrius 6.7.24 in their manifest.

| Feature | Versions |
|---|---|
| core | hisab 3.6.0 |
| `rendering` | soorat 2.1.1, prakash 2.16.0, ranga 2.5.0 (with mabda 4.5.4, which cyrius 6.7.24 ships) |
| `audio` | abaco 2.11.0, sankoch 2.10.2, dhvani 2.12.4, naad 2.3.7, shravan 2.12.7, goonj 2.4.0, garjan 2.9.0, ghurni 2.8.1 (with vani 1.3.2, shipped as well) |
| `voice` | svara 3.15.0, shabda 3.3.0, prani 2.4.0 (with naad, goonj, varna 2.7.0, shabdakosh 3.3.0) |
| `physics`, `fluids`, `navigation` | impetus 2.1.0, pravash 2.2.0, raasta 2.1.0 |
| `ai`, `scripting`, `multiplayer` | hoosh 3.0.4 (its client bundle), kavach 3.14.10, majra 2.13.1 |
| `dynamics` | bijli 2.1.0, dravya 2.2.0, ushma 2.1.0, pavan 2.1.1 |
| `behavior` | bhava 3.2.0, bodh 2.1.0, mastishk 2.1.0, jantu 2.2.0 |
| `biology` | sharira 2.2.0, jivanu 2.1.0, rasayan 2.1.0, vanaspati 2.2.0 |
| `chemistry` | kimiya 2.1.0, khanij 2.1.0, tanmatra 2.2.0, kana 2.1.1 |
| `astronomy` | falak 2.1.1, jyotish 2.1.0, tara 2.2.0, brahmanda 2.1.0, badal 2.2.0 |
| `world` | itihas 2.7.1, avatara 2.17.1 (for sankhya), sankhya 3.5.0, varna 2.7.0, pramana 2.0.3 |

Seven were tested with an older version of another (pravash 2.0.1 or ushma 2.0.1, for example): dravya, pavan, falak, badal, khanij, vanaspati and
brahmanda. A program has one version of each, and the bundles compile together. Their own tests pass with the newer ones, but for one check in badal that
describes an error pravash has repaired since ([probes](probes.md#p1--versions-and-sizes)).

**hoosh went from 2.15 to 3.0** since this plan was accepted. The client bundle is there, and kiran only sends requests; what 3.0 changed is
in the gateway. A server that other machines reach now wants a token, which 1.1.0's `DaimonConfig` has no field for. That is looked at in phase 9.3.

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
| `winit` windows | soorat: the application owns a Wayland window. The GPU part of `rendering` is therefore Linux only |
| `clap` | `kiran run` and `kiran check` parsed by hand, with the text that `tests/cli.rs` checks |

### 2.2 How much fits in one program

Measured on 2026-12-29 on 6.7.24, with an empty `main` around each feature's bundles and all that they call (`scripts/port-fit.py`). "Source" is the
bundles and the stdlib modules together; cyrius takes 25.2 MB (24 MiB) of it. The first measurement, a day before, lacked abaco, sankoch, vani and
avatara ([probes](probes.md)).

| Bundles of | Source | Result |
|---|---|---|
| each of the 16 features alone | 8.8 to 15.1 MB | compile |
| `rendering audio physics-3d navigation` | 19.2 MB | compiles, 8.8 MB |
| the same with `voice` | 21.8 MB | compiles, 10.8 MB |
| `rendering audio physics-3d fluids navigation behavior` | 22.8 MB | compiles, 10.7 MB |
| `rendering audio physics-3d navigation ai scripting multiplayer` | 24.4 MB | compiles, 10.8 MB, with **0.8 MB left** for kiran and the game |
| the same with `voice` | 26.9 MB | **refused: too much source** |
| `biology chemistry astronomy` | 17.3 MB | compiles, 6.5 MB |
| `astronomy world`; `behavior biology chemistry world` | 16.5, 19.5 MB | **refused**: more than 16,384 different float literals |

So an ordinary game fits, and one with every engine feature doesn't. In Rust it does, so this is a gap in parity. 18.1 MB of the 26.9 are bundles, and 7.1 MB of
those are comments. Without them the game would fit, with 5 MB to spare; see L4. The largest bundles are hisab (4.4 MB), shravan (2.2), dhvani (1.4), raasta
(1.3) and prakash (1.2).

**Of 105 pairs of features two are refused**: `world` with `audio` (`mod_inverse`) and with `astronomy` (float literals). See L9. `chemistry` with `audio` and with
`voice` was refused as well, until naad 2.3.7 gave its `fit_polynomial` another name (L5).

**On aarch64 all 16 compile. On Windows 14 do.** `scripting` doesn't, as D8 expects. `multiplayer` doesn't either: majra has no Windows target. Its relay, the
only part kiran calls, works there when it is taken by itself (L7).

Twelve names are defined twice; what each does is in the [probes](probes.md#p2--names-that-two-libraries-define). kiran calls none of them.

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
| C15 | `FlyController::fly`, speed 10, yaw 0.7, pitch 0.4, 6,000 ticks of 1/60 s forward, x | 593.3808 | 593.36383 | 278 |
| C16 | `OrbitController::apply`, distance 50, yaw 2, pitch −1.4, target (−7, 49, 3.5), y | −0.27248764 | −0.2724863 | 45 |
| C17 | `propagate_transforms`, 64 levels, each turned by (0.1, 0.2, 0.3, 0.92736185) and moved by (0.1, 1.7, −0.3), worst matrix element | 0.017579243 | 0.017578648 | 319 |
| | its x position | 10.088749 | 10.088756 | 7 |
| C18 | `Camera::view_matrix`, from (3, 7, −2) to (0.1, 0.2, 0.3), worst element | −0.19053471 | −0.19053467 | 2.9 |
| C19 | `ClockSync`, offset after one sample: sent 0.1, server 500.3, received 40.7 ms after 1.7e12 | 479.900146484375 | 479.9000244140625 | — |
| C20 | `AudioEngine::spatial_gain(99.9, 100)` | 0.0009999871 | 0.0009999848 | 20 |
| C21 | `NetInterpolation::current`, 16777216 → 1 at 0.3 | 11744052 | 11744051 | 1 |
| C22 | `ThermalBody::apply_heat`, 1,000 × 0.7 J on 0.3 kg with 4186 J/(kg·K) at 293.15 K | 293.70741360091586 | 293.7074136008918 | 423 |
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
| `kiran-physics`, `kiran-physics-3d` | `physics`, `physics-3d` | impetus, or its bundle impetus-3d |
| `kiran-fluids` | `fluids` | pravash |
| `kiran-navigation` | `navigation` | raasta |
| `kiran-audio` (with acoustics) | `audio` | dhvani, naad, shravan, goonj, garjan, ghurni; for these abaco and sankoch |
| `kiran-voice` | `voice` | svara, shabda, prani; for these naad, goonj, varna, shabdakosh |
| `kiran-media` | `media` | nothing (D15) |
| `kiran-rendering` | `rendering` | soorat, prakash, ranga; mabda 4.5.4 |
| `kiran-net` | `multiplayer` | majra. On Windows without the relay, unless majra has a bundle for it by then (L7) |
| `kiran-script` | `scripting` | kavach |
| `kiran-ai` | `ai` | hoosh's client bundle |
| `kiran-behavior` | `behavior` | bhava, bodh, mastishk, jantu |
| `kiran-dynamics` | `dynamics` | bijli, dravya, ushma, pavan |
| `kiran-biology`, `kiran-chemistry`, `kiran-astronomy`, `kiran-world` | the same names | nothing: they have components of their own and call none of their 4, 4, 5 and 4 crates. A game lists those that it uses. The same holds for `kiran-voice` and `kiran-dynamics` |

The scene loader calls physics and audio when they are present. In the core it does so through registered handlers, so that the core bundle
needs neither.

### 4.2 Kept as they are

- Every safety limit: 10 MB scene files, 77 levels in `save_scene`, 256 MB assets, 4,096 queued messages and 64 MB, 16,384 remembered
  sequence numbers, 10,000 entities per snapshot, 1 MB input, 256-byte node ids, 1,024 script messages.
- The known limits in the [roadmap](roadmap.md). They are design questions, not accuracy, and stay on the roadmap for after 2.0.0. The
  two on scripting go away with D8.
- `AssetPipeline::process`, documented as a pass-through.

### 4.3 Changed on purpose

- 2.0.0 has 3D body orientation. 1.1.0 had one angle; impetus-3d 2.1.0 keeps a quaternion for each body. P5 checks it through kiran's calls.
- A panicking job (§2.1), re-exports (D7), `full` (D6).

---

## 5. M0, the preparation

Its phases are in §6. Four things in them need more words:

- **Freezing** the Rust source: `cyrius port` moves it into `rust-old/`, where it stays readable and is never built.
- **ADRs**: 005 (the port; supersedes 003 on the sandbox), 006 (the one limit), 007 (component ids and order), 008 (exact running sums).
- **The oracle**: MPFR in C++ for functions, exact fractions in Python for state and decisions.
- **The test ledger**: each of the 766 Rust tests gets a Cyrius counterpart or a written reason.

**The probes** are answered, in [`probes.md`](probes.md). In short: the versions go together; callbacks, `dyn` and closures of up to three parameters do the same
on three targets; exact sums cost 0.2 µs for an entity and frame; 3D bodies turn freely; none of the libraries that kiran calls differs between targets; and a script's limit
is passed as fuel, because kavach counts the start of the process as well.

---|---|
| P1 | Mostly answered in §2.2. Left: the sizes with unused code removed (raasta measured that aarch64 and PE keep hisab's unused 2 MB), and whether the tests of the seven named in §1.3 pass with the newer versions |
| P2 | What do the 7 doubled names do? |
| P3 | Do callbacks, `dyn` and capturing closures behave the same on three targets? Closures take 3 parameters on Windows |
| P4 | What does the exact accumulator cost per tick, for 10,000 animated entities? |
| P5 | Do bodies of impetus-3d turn freely through kiran's calls, with the same bits on three targets? |
| P6 | Does kavach accept what `ScriptEngine` passes, and what happens without `wasmtime`? |
| P7 | Which dependencies give different bits on different targets? Cyrius's own `exp` and `ln` only promise 1 ulp, "NOT bit-identical". goonj's 18 sampled results were identical |

---

## 6. Milestones and phases

Each phase is one step: it ends with its tests, documents and a CHANGELOG entry, and the gates of its part pass. Every milestone ends with the full gate
run: build and tests on three targets, the truth gate, the bit digest, `fmt`, `lint`, `vet`, `audit`, coverage of at least 80 %, the fuzzers, the
benchmarks, the CHANGELOG and `state.md`. The numbers are lines of Rust code and unit tests.

**Order:** M0 → M1 → M2 → M3 → M4 → M5. M6 to M10 need only M5 and can come in any order. The 12 rows of group A (§3.3) are settled; what M0 adds to them
is shown to the maintainer before the milestone that builds it.

### M0 — Preparation

*Done when* every function of 1.1.0 has a source for its right values, and every gate has been seen to fail on a fault planted for it.

- [x] **0.1 Freeze and scaffold** (2026-12-29). `rust-old/`, `cyrius.cyml` on 6.7.24 with hisab, CI for three targets, `state.md`, `CLAUDE.md` for Cyrius, ADRs 005 to 008.
- [x] **0.2 The probes** P1 to P7 (2026-12-29), answered in [`probes.md`](probes.md). No decision changes. Two pairs of features and the largest game don't compile, for reasons that lie in other projects (L4, L9).
- [x] **0.3 The oracle** (2026-12-29), described in [its guide](../guides/oracle.md). 51 references, each checked by a second method. They confirm every row of §3.3 that can be worked out.
- [ ] **0.4 The conflict sweep of the core**: `world` to `profiler`. New rows of group A go to the maintainer.
- [ ] **0.5 The conflict sweep of the rest**: physics, sound, network, sciences, and what §3.3 lists as not swept.
- [ ] **0.6 The ledgers and gates**: the test ledger, `scripts/gates.sh`, the planted faults.

### M1 — Foundation

*Done when* a clock's sum over 1,000,000 ticks is exact on three targets, and every scene file of 1.1.0's tests is read and written back.

- [ ] **1.1 Errors, memory, logging**: the 7 errors with 1.1.0's texts, sakshi under `-D KIRAN_LOGGING`.
- [ ] **1.2 Exact sums and wide arithmetic**: the accumulator and triple-double, with their cost from P4.
- [ ] **1.3 JSON and TOML**: bayan reads both, the writers are kiran's. *C25*

### M2 — World (1,031 lines, 108 tests)

*Done when* a game loop with entities, systems and events runs, and gives the same order whatever order things were made in.

- [ ] **2.1 Entities and components**: registered ids, queries, change tracking.
- [ ] **2.2 Commands, bundles, resources, events.**
- [ ] **2.3 Systems, states, archetypes**: scheduler, state machine, columns.
- [ ] **2.4 The clock**, with the rate as whole numbers. *C2, C14*

### M3 — Pools and jobs (452 lines, 42 tests)

*Done when* every pool's result is the same for any number of threads.

- [ ] **3.1 Pools, frame arena, `SimdVec`, field-by-field types.** *C24*
- [ ] **3.2 The job pool.**

### M4 — Scene (1,189 lines, 99 tests)

*Done when* every scene that 1.1.0 wrote loads, saves and loads again as the same scene, and a changed file shows up while the program runs.

- [ ] **4.1 Transforms and hierarchy.** *C17*
- [ ] **4.2 Reading scenes**: prefabs, materials, limits, handlers for physics and sound. *C5*
- [ ] **4.3 Writing scenes, hot reload, the watcher**, and the scene fuzzer.

### M5 — Core complete (1,648 lines, 134 tests)

*Done when* `kiran check` and `kiran run` work on 1.1.0's scenes with its texts, and salai's three modules (`scene`, `world`, `render`) exist.

- [ ] **5.1 Input.**
- [ ] **5.2 Cameras and what they see.** *C1, C4, C15, C16, C18, C26*
- [ ] **5.3 Animation and gizmos.** *C6, C7, C13*
- [ ] **5.4 Profiler and assets.** The two steps for textures write a line into the log, as in 1.1.0; hada takes them over in its release 0.6.0. *C30, C31*
- [ ] **5.5 The `kiran` program.**

### M6 — Physics (878 lines, 81 tests)

*Done when* a scene with bodies, water and a walking agent gives the same bits on three targets.

- [ ] **6.1 Physics in 2D.**
- [ ] **6.2 Physics in 3D**, with free orientation.
- [ ] **6.3 Fluids.** *C10, C29*
- [ ] **6.4 Navigation**, on the raasta that is tagged by then.

### M7 — Sound (924 lines, 72 tests)

*Done when* a room of any shape has the reverberation of the volume it encloses, and a sound source and a voice play in it.

- [ ] **7.1 Audio.** *C8, C20*
- [ ] **7.2 Acoustics.** *C3, C23*
- [ ] **7.3 Voice.**
- [ ] **7.4 Media**: `MediaSource` and `PlaybackState`, without tarang (D15). It needs only M5.

### M8 — Rendering (334 lines, 17 tests)

*Done when* a scene is drawn in a window on Linux, and its picture agrees with one worked out by the oracle.

- [ ] **8.1 The renderer on soorat**, with materials.
- [ ] **8.2 Colour grading and the frame histogram**, on every target.

### M9 — Network, scripts, AI (1,032 lines, 101 tests)

*Done when* two programs keep one world in step over a lossy line, and a script can't get past its limits.

- [ ] **9.1 Multiplayer.** *C9, C11, C19, C21, C27, C28*
- [ ] **9.2 Scripts**, in kavach's sandbox (D8).
- [ ] **9.3 Requests to a language model**, through hoosh's client.

### M10 — Worlds (1,012 lines, 51 tests)

*Done when* each science's functions agree with its library to the bit, or with the oracle where kiran computes.

- [ ] **10.1 Dynamics.** *C12, C22*
- [ ] **10.2 Behavior.**
- [ ] **10.3 Biology and chemistry.**
- [ ] **10.4 Astronomy and world.**

### M11 — Release 2.0.0

*Done when* a game in a fresh project takes kiran by its tag, and the register of conflicts is closed.

- [ ] **11.1 Examples and benchmarks**: 8 examples, twins of the 119 benches.
- [ ] **11.2 Documents**: the migration guide with every changed value, the usage guide, every public function.
- [ ] **11.3 The hardening pass** (P(-1)) and a security audit in `docs/audit/`.
- [ ] **11.4 Release 2.0.0**: `VERSION` on the maintainer's word; they push and tag it.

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

| # | Where | Request | Needed by | State |
|---|---|---|---|---|
| L1 | raasta | Its port to 2.0.0, with what `nav.rs` calls | 6.4 | done 2026-12-27 |
| L2 | tarang | Its port. An open issue there: `F64_255` collides with mabda's constant | nothing in 2.0.0 (D15) | after raasta's bridges, with drishti |
| L3 | hisab's users | One hisab tag for all bundles (G4) | start gate | done: 3.6.0 |
| L4 | cyrius | Higher limits for source size, tokens, structs and float literals; or bundles without comments, which are 7.1 of the 18.1 MB of the largest game. That game doesn't compile today (§2.2) | the combinations of §2.2 | not filed: the maintainer wants to discuss what concerns the language first |
| L5 | naad | Another name for its `fit_polynomial`, which kept `chemistry` from `audio` and `voice` | M7, M10 | done 2026-12-29: 2.3.7, and both pairs compile |
| L9 | sankhya | Another name for `mod_inverse` (abaco has one, too), which keeps `world` from `audio`; and a bundle without avatara, whose many numbers keep it from `astronomy` | M10 | listed; the maintainer decides when |
| L10 | kimiya, tanmatra | `q_value` has another unit in each, and one silently replaces the other. Both plan prefixes at their 3.0.0 | games with `chemistry` | known there |
| L11 | dhvani | A bundle without the bridges to svara, prani, shabda and nidhi, which `audio` doesn't have: 11 warnings | 7.1 | listed; the maintainer decides when |
| L12 | badal | Its test and comment on steep ground describe what pravash repaired in 2.1.0 | nothing | goes with badal's pin, which is the maintainer's |
| L13 | impetus | Turning by the exact rotation of a step instead of adding a small one: a direction is off by up to 1e-4 after 10 s | after 2.0.0 | not filed |
| L14 | kavach | A `wasmtime` that stays between calls, or compiled modules that are kept: each script takes 20 to 30 ms | after 2.0.0 | not filed |
| L6 | goonj | The enclosed volume of any closed room (C3), so that kiran need not compute it | 7.2 | not filed |
| L7 | majra | **The relay on Windows**, best as a bundle without the three modules that need a futex | 9.1 | filed 2026-12-28 in majra's `docs/development/issues/`; the maintainer decides when. Without it, `kiran_net_relay` and `kiran_net_broadcast_via_relay` answer with an error on Windows |
| L8 | hisab | A small bundle for vectors and matrices. All of hisab is 4.4 MB, a sixth of what a program may have, and every feature brings it | after 2.0.0 | hisab has an issue on the f32 vectors, written but not committed |

Each row that is not filed is checked against the target's issues and CHANGELOG first.

---

## 10. Risks

| Risk | Handling |
|---|---|
| The dependencies change while the port goes on | each enters the manifest when its phase begins and then stays (§0.4); §1.3 is checked again at the start |
| A game needs more features than fit in one program | §2.2 has the combinations that fit, and `scripts/port-fit.py` tells of any other; L4, L8 |
| A repaired value breaks a game's tuning (C1 above all) | the migration guide lists each with both values |
| Exact sums cost too much for many entities | P4 measures it before M1; the accumulator can be smaller for f32 inputs |
| A dependency gives different bits on another target | P7 finds it; the function is requested upstream or computed in kiran |
| The oracle and the port share a mistake | the oracle is written from definitions and sources, by another method, without the port's code |

---

## 11. After 2.0.0

Playing media, once tarang is ported (§1.2); the better models of §3.5; the known limits of the roadmap; speed; salai and joshua on the bundles; the zugot recipe.
