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
| Rust tests | 768: 708 unit tests, of which 706 ran with all features and 2 only run without one; 25 integration, 5 CLI, 30 doc tests. 8 examples, 4 fuzz targets | 1.1.0's release run |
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
| **D4** | **Fixed steps** (C2) | Exact on the f64s given. Beside it, a call that takes the rate as whole numbers, `kiran_clock_set_rate(clock, steps, seconds, err)`, because no f64 is exactly 1/10 or 1/60. | Only the f64 form: `0.1` then gives 9 steps in 1 s, which is exact but surprises. |
| **D5** | **Scene positions of physics bodies** (C5) | Read the decimal straight into the body's f64. | Go through f32, as 1.1.0 does. |
| **D6** | **`full`** | Dropped. All bundles together do not compile in one program on 6.7.24 or 6.8.0 (§2.2). CI builds every feature bundle alone, and the combinations that fit. | Wait for higher compiler limits. They are to be requested upstream (L4), not waited for. |
| **D7** | **Re-exports** | Not carried. Cyrius has one namespace: a program that lists prakash's bundle has prakash's names. The migration guide maps each old path to the new name. | Forwarding functions for several hundred names. |
| **D8** | **Scripting** | kavach's backend (3.14.11 today, its bundle for modules): it starts the `wasmtime` program in a sandbox, on Linux and Windows. Without `wasmtime`, scripting returns an error. Memory is now limited and output captured, which 1.1.0 could not do. What a script is told and may answer is in [ADR 023](../adr/023-scripts-that-answer.md). | An interpreter of our own: a project of its own. |
| D9 | Version | 2.0.0, one release with all features | A series of partial releases |
| D10 | Names | `kiran_*`, `Kiran*`, `KIRAN_*`, private `_kiran_*`. goonj already defines 6 functions `kiran_occlusion_*`, `KiranOcclusionEngine` and `KiranResLayout`; kiran uses those and defines none of them | Another prefix |
| D11 | Component types | A type says its name in a trait and is found by that: `kiran_get<Health>(world, crate)` ([ADR 007](../adr/007-component-ids-and-order.md); the maintainer, 2026-12-29, in place of a registered number for each type) | Registered numbers: a wrong one gives another type's bytes |
| D12 | Order | Wherever 1.1.0's order came from a hash map (physics sync, debug shapes, archetype columns, profiler averages), the order is that of the entity index or of first registration | — |
| D13 | Text and files | Scenes are CYML or TOML, both read by bayan as it is and both saved (the maintainer, 2026-12-29; [ADR 010](../adr/010-scenes-in-cyml-and-toml.md)). Errors, log lines and the `kiran` command have a wording of their own, which names what is wrong ([ADR 009](../adr/009-errors-with-their-text-inside.md)) | TOML alone: the plan until then |
| D14 | Oracle | MPFR and exact fractions, in C++ and Python, sharing no code with the port | — |

### 0.3 When the port starts

| # | Question | Answer | Proposed |
|---|---|---|---|
| **D15** | **May the port start before tarang is ported?** | **Not before raasta's bridges (2.1.0) are done**, by the maintainer's word of 2026-12-28: "we will wait until at least the raasta bridges are done". Whether it then waits for tarang too was to be asked again. On 2026-12-28 they said to begin once tawami 0.1.0 is done, and raasta 2.1.0 came out the same day: **the port began on 2026-12-29, without tarang**. | To start at once. `media.rs` has six re-exports of tarang and no call of it, and re-exports are not carried (D7). What is left, `MediaSource` and `PlaybackState`, needs nothing but the core. |

### 0.4 Pins

**The maintainer moves the pin of cyrius, for all projects together**; the port stays on 6.7.24, with its stdlib. Since 2026-12-30 kiran may update its dependencies, to releases on the same cyrius, as a change of its own. A dependency enters kiran's manifest in the phase that first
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

**Showing films is not part of the port.** 1.1.0 has the component that says what is to be played, and no system that plays it. Since phase 7.4 a film's time
goes on and its sound is heard. Its pictures are a new feature, after 2.0.0, once tarang is ported (§11).

### 1.3 The dependencies on 2026-12-28

The newest tag of each that has cyrius 6.7.24 in its manifest; eight were updated on 2026-12-30, and twenty-one on 2026-12-31, whose repairs kiran had asked for.

| Feature | Versions |
|---|---|
| core | hisab 3.6.2 |
| `rendering` | soorat 2.4.2, prakash 2.16.0, ranga 2.5.1 (with mabda 4.5.4, which cyrius 6.7.24 ships) |
| `audio` | abaco 2.11.0, sankoch 2.10.2, dhvani 2.12.9 (its core bundle), naad 2.3.9, shravan 2.12.10, goonj 2.4.1, garjan 2.9.2, ghurni 2.8.2 (with vani 1.3.2, shipped as well) |
| `voice` | svara 3.15.2, shabda 3.6.1, prani 2.4.2 (with naad, goonj, varna 2.7.0, shabdakosh 3.5.0) |
| `physics`, `fluids`, `navigation` | impetus 2.1.1, pravash 2.2.0, raasta 2.1.1 |
| `ai`, `scripting`, `multiplayer` | hoosh 3.0.7 (its client bundle), kavach 3.14.11 (its bundle for modules), majra 2.13.5 (its relay bundle) |
| `dynamics` | dravya 2.2.1, ushma 2.1.1, pavan 2.1.1; bijli 2.1.0 is not used |
| `behavior` | bhava 3.2.0 (its bundle in f64), mastishk 2.1.0, jantu 2.2.0; bodh 2.1.1 is not used |
| `biology` | vanaspati 2.2.1; sharira 2.2.0, jivanu 2.1.0 and rasayan 2.1.0 are not used |
| `chemistry` | tanmatra 2.2.0; kimiya 2.1.0, khanij 2.1.0 and kana 2.1.1 are not used |
| `astronomy` | falak 2.1.1, jyotish 2.1.0, tara 2.2.0, brahmanda 2.1.0, badal 2.2.0 |
| `world` | itihas 2.7.2, avatara 2.17.1 (for sankhya), sankhya 3.5.1, varna 2.7.0, pramana 2.0.3 |

Seven were tested with an older version of another (pravash 2.0.1 or ushma 2.0.1, for example): dravya, pavan, falak, badal, khanij, vanaspati and
brahmanda. A program has one version of each, and the bundles compile together. Their own tests pass with the newer ones, but for one check in badal that
describes an error pravash has repaired since ([probes](probes.md#p1--versions-and-sizes)).

**hoosh went from 2.15 to 3.0** since this plan was accepted. The client bundle is there, and kiran only sends requests; what 3.0 changed is
in the gateway. A server that other machines reach now wants a token, which 1.1.0's `DaimonConfig` has no field for. Phase 9.3 has given it one (`kiran_daimon_token`).

---

## 2. What is different in Cyrius

### 2.1 Language

| Rust 1.1.0 | Cyrius 2.0.0 |
|---|---|
| `World` with `TypeId` and `Box<dyn Any>`; `query2::<A, B>()` | a type says its name in a trait and is its own key (D11); `kiran_query<A>` and `kiran_query_with<B>` walk entity indices |
| Systems and commands as closures; `System`, `Renderer`, `GameState` traits | `cb(ctx, …)` through `callptr`; traits through `dyn` |
| `Result<T, KiranError>` with 7 variants | `Result` with a kiran error code; a text that names what is wrong from `kiran_error_text` ([ADR 009](../adr/009-errors-with-their-text-inside.md)) |
| `JobPool` catches a panicking job | Cyrius has no panics to catch. A job returns an error code, which is told like a panic was: after the others are done. A crash ends the program |
| serde derives on 79 types | `#derive(Serialize)`, which generates JSON ([ADR 011](../adr/011-json-by-the-compiler.md)) |
| `toml` crate for scenes | CYML and TOML through bayan ([ADR 010](../adr/010-scenes-in-cyml-and-toml.md)). bayan only reads, so the writers for `save_scene` are kiran's own |
| `tracing` | sakshi, under `-D KIRAN_LOGGING` |
| `reqwest` and `tokio` for `ai` | hoosh's client bundle on sandhi; blocking calls with timeouts |
| `wasmtime` in the process | D8 |
| `winit` windows | soorat: the application owns a Wayland window. The GPU part of `rendering` is therefore Linux only |
| `clap` | `kiran run` and `kiran check`; what `tests/cli.rs` checks of them, in the wording of ADR 009. Whether a library here reads arguments already is looked at first |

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
| `astronomy world`; `behavior biology chemistry world` | 16.5, 19.5 MB | **refused**: more than 16,384 float literals |

So an ordinary game fits, and one with every engine feature doesn't. In Rust it does, so this is a gap in parity. 18.1 MB of the 26.9 are bundles, and 7.1 MB of
those are comments. Without them the game would fit, with 5 MB to spare; see L4. The largest bundles are hisab (4.4 MB), shravan (2.2), dhvani (1.4), raasta
(1.3) and prakash (1.2).

**Of 105 pairs of features two are refused**: `world` with `audio` (`mod_inverse`) and with `astronomy` (float literals). See L9. `chemistry` with `audio` and with
`voice` was refused as well, until naad 2.3.7 gave its `fit_polynomial` another name (L5).

**On aarch64 all 16 compile. On Windows 15 do**, all but `scripting`, as D8 expects. `multiplayer` does since majra 2.13.2 has a bundle with just the relay, the
only part that kiran calls (L7). An empty program says nothing about what is reached from it: sound compiles on Windows, but no codec works there yet (L16).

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

### 3.3 The conflicts

They are in the [register](conflicts.md), with both values for each: C1 to C31 from the time of this plan, and what the sweeps of phases 0.4 and 0.5 add. Its groups:

- **A.** The answer itself changes. The maintainer decides before it is built. C1, C2 and C5 were accepted with D3, D4 and D5, the other nine with the rule that accuracy wins
- **B.** The same answer with fewer wrong digits
- **C.** Lost to overflow or underflow, although the result fits
- **D.** Read in the code, not run

### 3.4 Who wins

1. A cited source or exact mathematics against Rust's number: accuracy.
2. Rust's documentation against its code: the documentation, if it is mathematically right.
3. A change of behaviour rather than digits: a row in the register, shown to the maintainer with both values before it is built.

The register is [`conflicts.md`](conflicts.md): call, 1.1.0, exact, ulp, cause.

### 3.5 Simplified models: ported as they are, better ones for later

| Model in 1.1.0 | Better, after 2.0.0 |
|---|---|
| Speed of sound `331.3 + 0.606·T` (documented by goonj): 343.42 m/s at 20 °C, 307.06 at −40 °C | the ideal gas law `√(γRT/M)`: 343.23 and 306.10 |
| Sabine's reverberation time for every room | Eyring or Fitzroy for absorbent or uneven rooms; both are in goonj |
| `doppler` at a fixed 20 °C | use the room's temperature; `doppler_at_temp` exists |
| Linear distance gain `1 − d/max` | the inverse distance law |
| `PlantState::mature`: leaf, stem and root mass as 0.1, 0.5 and 0.3 × height | a cited allometric law (mass over height or diameter) |
| `MetabolicProfile`: low energy below 0.2, low oxygen below 0.1 | thresholds from cited physiology, through sharira and rasayan |
| Buoyancy from a submersion fraction the caller supplies | done for bodies in phase 6.3, by 16 or 64 parts of the collider's shape. The exact volume under a level is left |
| Colour grading on encoded pixel values, with rounding to 8 bits after every step | linear light, one rounding at the end |
| Round-trip time split in half by `ClockSync` | a filter that prefers the fastest round trips (NTP, RFC 5905) |

---

## 4. Scope

### 4.1 Bundles

| Bundle | Rust feature | Needs |
|---|---|---|
| `dist/kiran.cyr` | the core: `world`, `archetype`, `pool`, `job`, `state`, `scene`, `reload`, `asset`, `input`, `render`, `animation`, `gizmos`, `profiler` | hisab |
| `kiran-physics`, `kiran-physics-3d` | `physics`, `physics-3d` | the core, and impetus, or its bundle impetus-3d |
| `kiran-fluids` | `fluids` | the core, and pravash |
| `kiran-fluid-bodies` | new: things that float | `kiran-fluids`, and `kiran-physics` or `kiran-physics-3d` |
| `kiran-navigation` | `navigation` | the core, and raasta |
| `kiran-navigation-bodies` | new: people who walk as bodies | `kiran-navigation`, and `kiran-physics` or `kiran-physics-3d` |
| `kiran-audio` | `audio` | the core, abaco and dhvani-core |
| `kiran-audio-files` | `audio` | `kiran-audio`, sankoch-zlib and shravan |
| `kiran-audio-made` | `audio` | `kiran-audio`, goonj, naad, garjan and ghurni |
| `kiran-acoustics` | `audio` | `kiran-audio`, and goonj |
| `kiran-audio-bodies` | `audio` | `kiran-audio`, and `kiran-physics` or `kiran-physics-3d` |
| `kiran-voice` | `voice` | `kiran-audio`, goonj, naad, svara, varna, shabdakosh, shabda and prani |
| `kiran-media` | `media` | `kiran-audio-files`; its pictures wait for tarang (D15) |
| `kiran-models` | `rendering` | the core, soorat's bundle `soorat-gltf`, sankoch-zlib and chitra; it needs no graphics card, and runs on every target |
| `kiran-images` | `rendering` | `kiran-models`, and ranga; no graphics card, on every target |
| `kiran-rendering` | `rendering` | `kiran-models`, behind soorat's bundle `soorat-gpu-gltf` in the place of the other, and mabda 4.5.4; on Linux, in a program that `scripts/graphics.sh` puts together |
| `kiran-net` | `multiplayer` | the core, and majra's relay bundle; on every target |
| `kiran-script` | `scripting` | the core, and kavach |
| `kiran-script-audio`, `kiran-script-voice` | with it | `kiran-script`, and `kiran-audio` or `kiran-voice` |
| `kiran-ai` | `ai` | the core, and hoosh's client bundle; on every target |
| `kiran-ai-voice` | with it | `kiran-ai` and `kiran-voice` |
| `kiran-behavior` | `behavior` | bhava, bodh, mastishk, jantu |
| `kiran-dynamics` | `dynamics` | the core; components and nothing else. bijli isn't used |
| `kiran-heat`, `kiran-heat-bodies` | with it | `kiran-dynamics` and ushma; the second one also a bundle for physics |
| `kiran-wear` | with it | a bundle for physics, `kiran-dynamics` and dravya |
| `kiran-wings` | with it | `kiran-physics-3d`, `kiran-dynamics` and pavan |
| `kiran-biology`, `kiran-chemistry`, `kiran-astronomy`, `kiran-lore` | the same names, and `lore` for `world` | nothing: they have components of their own and call none of their 4, 4, 5 and 4 crates. A game lists those that it uses. What acts is behind them since 10.3 and 10.4, in bundles of its own on vanaspati, tanmatra, falak, badal and pramana |

The scene loader calls physics and audio when they are present. In the core it does so through registered handlers, so that the core bundle
needs neither.

### 4.2 Kept as they are

- Every safety limit: 10 MB scene files, 256 MB assets, 4,096 queued messages and 64 MB, 16,384 remembered
  sequence numbers, 10,000 entities per snapshot, 1 MB input, 256-byte node ids, 1,024 script messages.
- How deep a scene may be saved is another limit now: 62 levels in TOML, where 1.1.0 had 77, because bayan reads 128 tables and lists inside of each other. CYML has no limit.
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
- **The [ledger](ledger.md)**: each of the 768 Rust tests and of the 911 public items gets a Cyrius counterpart or a written reason. A phase that is ticked here is held to it.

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
- [x] **0.4 The conflict sweep of the core** (2026-12-29): `world` to `profiler`, 21 new rows in the [register](conflicts.md). C32 to C36 change an answer; the maintainer accepted them.
- [x] **0.5 The conflict sweep of the rest** (2026-12-29): physics, sound, network, colour and sciences, 23 new rows. C53 to C58 change an answer; the maintainer accepted them. goonj 2.4.0 and raasta 2.1.0 get everything right that kiran asks of them.
- [x] **0.6 The ledger and the gates** (2026-12-29): the [ledger](ledger.md) of 768 tests, 911 public items, 119 benches, 8 examples and 4 fuzz targets, `scripts/gates.sh`, which CI runs, and 30 planted faults, all caught.

### M1 — Foundation

*Done when* a clock's sum over 1,000,000 ticks is exact on three targets, and a scene with everything it can hold is read and written back, in CYML and in TOML.

- [x] **1.1 Errors, memory, logging** (2026-12-29): the 7 errors of 1.1.0 and two of the port's own ([ADR 009](../adr/009-errors-with-their-text-inside.md)), and log lines on sakshi under `-D KIRAN_LOGGING`. The texts were reworded the same day, and memory that grows, `KiranBuf`, was taken out again: the stdlib has it. The first `dist/kiran.cyr`.
- [x] **1.2 Exact sums and wide arithmetic** (2026-12-29): sums of f32s, of their products and of f64s, without any error; triple-doubles with +, −, ×, ÷ and √ to 2^-147; and `tests/answers.cyr`, the port's answers to the oracle, which opens the truth gate. The cost is P4's.
- [x] **1.3 JSON, CYML and TOML** (2026-12-29): scenes are loaded from CYML and TOML into one record, and saved as either ([ADR 010](../adr/010-scenes-in-cyml-and-toml.md)); JSON is what the compiler generates ([ADR 011](../adr/011-json-by-the-compiler.md)). *C5, C25*

### M2 — World (1,031 lines, 108 tests)

*Done when* a game loop with entities, systems and events runs, and gives the same order whatever order things were made in.

- [x] **2.1 Entities and components** (2026-12-29): entities, components by their type, queries, change tracking ([ADR 007](../adr/007-component-ids-and-order.md)). *C32*
- [x] **2.2 Commands, bundles, resources, events** (2026-12-29): each found by its type, on the storage of 2.1. A bundle is given whole or not at all.
- [x] **2.3 Systems, states, archetypes** (2026-12-29): systems in an order that only their rules change, states, and tables of entities with the same types, whose columns are the blocks of 2.1. *C34*
- [x] **2.4 The clock** (2026-12-29), with the rate as whole numbers, and a small game that is put together in eight ways and goes the same way each time. *C2, C14*

### M3 — Pools and jobs (452 lines, 42 tests)

*Done when* every pool's result is the same for any number of threads.

- [x] **3.1 Pools, lists of f32s, points by their axes** (2026-12-29). Memory for one frame is the stdlib's arena, and kiran has none of its own (the maintainer). *C24, C51*
- [x] **3.2 The job pool** (2026-12-29), on the stdlib's threads and channels. The same bits for any number of threads, on real ARM and Windows machines as well as under the emulators.

### M4 — Scene (1,189 lines, 99 tests)

*Done when* every scene of 1.1.0's tests loads, saves and loads again as the same scene, in TOML and in CYML, and a changed file shows up while the program runs.

- [x] **4.1 Transforms and hierarchy** (2026-12-29). Each element of a matrix is the f32 nearest to the exact one, at the end of any chain. *C17, C33, C42, C52*
- [x] **4.2 Reading scenes** (2026-12-29): a scene from its file into a world, with prefabs, and whole or not at all; a list of its mistakes; handlers for physics and sound; paths that may not leave the working directory. An entity's place is a `KiranTransform`, seen from whom it hangs on, and there is no `Position` (the maintainer). *C5, C76, C77*
- [x] **4.3 Writing scenes, hot reload, the watcher** (2026-12-29), and a fuzzer that holds each updated world against one in which the new scene is spawned. Scenes can say how somebody is turned and how large (the maintainer).

### M5 — Core complete (1,648 lines, 134 tests)

*Done when* `kiran check` and `kiran run` work on CYML and TOML scenes, and salai's three modules (`scene`, `world`, `render`) exist.

- [x] **5.1 Input** (2026-12-29): keys by the numbers that windows send, the mouse, a gamepad, touches and text; actions, with their keys as JSON. *C36, C40, C41*
- [x] **5.2 Cameras and what they see** (2026-12-29), what moves them, and what is to be drawn, for whatever it is that draws. A box is asked about by the camera itself, and by a matrix. *C1, C4, C15, C16, C18, C26, C37 to C39, C43 to C45, C49, C50, C52*
- [x] **5.3 Animation and gizmos** (2026-12-29): which animation plays and how one goes over into the next, shapes that show what a game knows. One that plays once ends, and the next one begins with its blend (the maintainer, [ADR 012](../adr/012-animations-that-end-and-begin.md)). *C6, C7, C13, C78, C79*
- [x] **5.4 Profiler and assets** (2026-12-29): how long frames take and the systems in them; a game's files with their kinds, sizes and changes, read a few in each frame; and the steps that prepare them. The two steps for textures write a line into the log, as in 1.1.0; hada takes them over in its release 0.6.0. *C30, C31, C35, C46 to C48*
- [x] **5.5 The `kiran` program** (2026-12-29): `kiran run` and `kiran check` for CYML and TOML, on the stdlib's `args` and `flags`; and 1.1.0's tests that use the core's parts together. *C80*

### M6 — Physics (878 lines, 81 tests)

*Done when* a scene with bodies, water and a walking agent gives the same bits on three targets.

- [x] **6.1 Physics in 2D** (2026-12-29): bodies, what they collide with, a step that takes over what the game writes and tells who has met and parted, rays, and outlines for an editor. A body from a scene is where its entity is in the world, turned and as large ([ADR 013](../adr/013-bodies-from-a-scene.md)). The second bundle, `dist/kiran-physics.cyr`. *C5, C53, C54, C73, C81, C82*
- [x] **6.2 Physics in 3D** (2026-12-29), where bodies turn freely: `dist/kiran-physics-3d.cyr`, on impetus's other bundle. What differs between two dimensions and three is in `motion_2d.cyr` and `motion_3d.cyr`, and `body_spot_2d.cyr` and `body_spot_3d.cyr`; all else is shared, and so are the suites. *C83*
- [x] **6.3 Fluids** (2026-12-29): `dist/kiran-fluids.cyr`, water, and taps that pour into it; and `dist/kiran-fluid-bodies.cyr`, by which bodies float in it, for either kind of physics ([ADR 014](../adr/014-taps-and-things-that-float.md)). *C10, C29, C71, C84, C85*
- [x] **6.4 Navigation** (2026-12-29), on raasta 2.1.0: `dist/kiran-navigation.cyr`, ways, and people who walk them and step aside for each other; and `dist/kiran-navigation-bodies.cyr`, by which they walk as bodies, for either kind of physics ([ADR 015](../adr/015-people-who-walk.md)). *C58, C68, C75, C86*

### M7 — Sound (924 lines, 72 tests)

*Done when* a room of any shape has the reverberation of the volume it encloses, and a sound source and a voice play in it.

- [x] **7.1 Audio** (2026-12-30): `dist/kiran-audio.cyr`, which makes the finished sound of a world, left and right; and beside it `kiran-audio-files`, sounds from files, `kiran-audio-made`, weather and machines, and `kiran-audio-bodies`, collisions that are heard ([ADR 016](../adr/016-sound-that-is-finished.md)). *C8, C20, C66, C74, C87 to C89*
- [x] **7.2 Acoustics** (2026-12-30): `dist/kiran-acoustics.cyr`, rooms, walls, doors and the pitch of what moves, which are heard by themselves ([ADR 017](../adr/017-rooms-that-are-heard.md)); and `room`, `wall`, `door`, `weather` and `machine` in levels. *C3, C23, C56, C59 to C65, C90, C91*
- [x] **7.3 Voice** (2026-12-30): `dist/kiran-voice.cyr`, figures that speak and animals that call, which are heard by themselves ([ADR 018](../adr/018-figures-that-speak.md)); and `voice` in levels. *C92*
- [x] **7.4 Media** (2026-12-30): `dist/kiran-media.cyr`, films whose time goes on, and whose sound is heard from where the screen is ([ADR 019](../adr/019-films-without-pictures.md)). The pictures wait for tarang (D15). *C93*

### M8 — Rendering (334 lines, 17 tests)

*Done when* a scene is drawn in a window on Linux, and its picture agrees with one worked out by the oracle.

- [x] **8.1 The renderer on soorat** (2026-12-30): `dist/kiran-models.cyr` and `dist/kiran-rendering.cyr`, which draw all that is visible in a world: models, figures that move, lights, shadows, pictures and lines ([ADR 020](../adr/020-levels-that-are-seen.md)); `model`, `picture`, `light`, `camera` and `film` in levels; and the viewer `kiran-show`. *C94, C95*
- [x] **8.2 Colour grading and the frame histogram** (2026-12-30): `dist/kiran-images.cyr`, filters that entities have and pictures in memory, on every target; the exposure of a camera on the screen; `grading` and `filters` in levels ([ADR 021](../adr/021-how-a-picture-looks.md)). *C67, C96, C97*

### M9 — Network, scripts, AI (1,032 lines, 101 tests)

*Done when* two programs keep one world in step over a lossy line, and a script can't get past its limits.

- [x] **9.1 Several machines** (2026-12-30): `dist/kiran-net.cyr`, a connection over UDP that keeps what is shared in step: places, turns, who comes and who goes; what a player steers moves at once and is put right; messages that arrive once and in their order, read strictly; and all the parts of 1.1.0 for a game with a connection of its own ([ADR 022](../adr/022-several-machines.md), [guide](../guides/multiplayer.md)). `shared` in levels. *C9, C11, C19, C21, C27, C28, C55, C57, C98, C99, C100*
- [x] **9.2 Scripts** (2026-12-30): `dist/kiran-script.cyr`, modules in kavach's sandbox (D8) that are told a message, their state and their entity, and answer with a state, messages and six commands, beside the game and in the order of the questions ([ADR 023](../adr/023-scripts-that-answer.md), [guide](../guides/scripts.md)). `script` in levels. *C101, C102, C103*
- [x] **9.3 Figures that are asked** (2026-12-30): `dist/kiran-ai.cyr`, questions to a language model by hoosh's client, in the background for a figure or waited for, and registering with today's daimon ([ADR 024](../adr/024-figures-that-are-asked.md), [guide](../guides/language-models.md)). *C104, C105, C106*

### M10 — Worlds (1,012 lines, 51 tests)

*Done when* each science's functions agree with its library to the bit, or with the oracle where kiran computes.

- [x] **10.1 Dynamics** (2026-12-30): `dist/kiran-dynamics.cyr` with the four components, and on them heat that flows and melts (`kiran-heat`, `kiran-heat-bodies`), things that wear and break (`kiran-wear`) and wings that carry (`kiran-wings`), each with its library ([ADR 025](../adr/025-heat-blows-and-wings.md), [guide](../guides/dynamics.md)). `heat`, `breaks` and `wing` in levels. *C12, C22*
- [x] **10.2 Behavior** (2026-12-30): `dist/kiran-behavior.cyr`, who somebody is, how they feel and how they think; `dist/kiran-ai-behavior.cyr`, by which a language model knows it; `dist/kiran-creatures.cyr`, animals that get hungry and afraid; and `dist/kiran-brain.cyr` ([ADR 026](../adr/026-feelings-and-drives.md), [guide](../guides/behavior.md)). `personality`, `creature` and `character` in levels, and one speed of time for the world. *C69, C70, C107*
- [x] **10.3 Biology and chemistry** (2026-12-31): `dist/kiran-biology.cyr`, germs that multiply and runners who get tired; `dist/kiran-plants.cyr`, plants that grow by the seasons; `dist/kiran-chemistry.cyr` and `dist/kiran-decays.cyr`, stones that get weaker ([ADR 027](../adr/027-what-lives-and-what-decays.md), [guide](../guides/living-things.md)). `plant`, `germs`, `decays` and `runner` in levels, and a date and a place for the world. *C72, C108 to C111*
- [x] **10.4 Astronomy and world** (2026-12-31): `dist/kiran-orbits.cyr`, planets and moons that go round; `dist/kiran-weather.cyr`, climates that go over into each other, and the sun in the sky; five small bundles by which weather warms, carries wings, pushes bodies, waters plants and is heard; and `dist/kiran-lore.cyr` and `dist/kiran-chance.cyr`, cultures and numbers that are drawn ([ADR 028](../adr/028-planets-weather-and-chance.md), [guide](../guides/sky-and-weather.md)). `orbit` and `climate` in levels. It completes M10. *C112 to C114*

### M11 — Release 2.0.0

*Done when* a game in a fresh project takes kiran by its tag, and the register of conflicts is closed.

- [x] **11.1 Examples and benchmarks** (2026-12-31): the 8 [examples](../examples/), which print the same on three targets, and twins of the 119 benches, with [both columns](speed.md).
- [x] **11.2 Documents** (2026-12-31): the [guide from 1.1.0](../guides/from-1.1.0.md), with every new name in the [ledger](ledger.md#public-items); guides to [making a game](../guides/making-a-game.md) and to [levels](../guides/levels.md); and a [reference](../reference/README.md) of every public function.
- [x] **11.3 The hardening pass** (P(-1)) and a security [audit](../audit/2026-12-31-audit.md). *(done 2026-12-31)*
- [x] **11.4 Release 2.0.0**: `VERSION` on the maintainer's word; they push and tag it. *(cut 2026-12-31)*

---

## 7. Testing

- **Truth**: the port's own output against the oracle, on the inputs of games and on range edges. Fails at the first result past 1 ulp.
- **State**: clocks, blends, fades, interpolation and emitters over at least 1,000,000 ticks, with constant and with random frame times.
- **Decisions**: inputs on the boundary and one ulp to each side.
- **Bits**: one digest per module, equal on three targets and for any number of worker threads.
- **Order**: the same world built in different insertion orders gives the same physics.
- **Files**: every scene and message that kiran writes is read back as the same.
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
| L4 | cyrius | Higher limits for source size, tokens, structs and float literals (16,384, and not of different ones, as the message says: each time that one is written counts, so finding those that are there already would do as well; seen on 2027-01-01, when 23 more zeros and ones were too many for a program with all of kiran); or bundles without comments, which are 7.1 of the 18.1 MB of the largest game. That game doesn't compile today (§2.2). Measured with kiran's own bundles on 2026-12-31: some 16.5 MB of bundles fit, so a game with bodies, people who go somewhere, sound, what is seen and moods (17.7) doesn't either | the combinations of §2.2 | not filed: the maintainer wants to discuss what concerns the language first |
| L5 | naad | Another name for its `fit_polynomial`, which kept `chemistry` from `audio` and `voice` | M7, M10 | done 2026-12-29: 2.3.7, and both pairs compile |
| L9 | sankhya | Another name for `mod_inverse` (abaco has one, too), which keeps `world` from `audio`; and a bundle without avatara, whose many numbers keep it from `astronomy` | M10 | filed 2026-12-30 in sankhya: `mod-inverse-collides-with-abaco`; done 2026-12-30: 3.5.1, with three more names |
| L10 | kimiya, tanmatra | `q_value` has another unit in each, and one silently replaces the other. Both plan prefixes at their 3.0.0 | games with `chemistry` | known there |
| L11 | dhvani | A bundle without the bridges to svara, prani, shabda and nidhi, which `audio` doesn't have: 11 warnings | 7.1 | done 2026-12-29: 2.12.5 has `dist/dhvani-core.cyr`. `cyrius deps` still brings a consumer all of dhvani's own dependencies; making them optional would be its 2.13.0 |
| L12 | badal | Its test and comment on steep ground describe what pravash repaired in 2.1.0 | nothing | goes with badal's pin, which is the maintainer's |
| L13 | impetus | Turning by the exact rotation of a step instead of adding a small one: a direction is off by up to 1e-4 after 10 s | after 2.0.0 | **done**: impetus 2.1.1, taken 2026-12-31. 3D worlds in which something turns go another way since |
| L14 | kavach | A `wasmtime` that stays between calls, or compiled modules that are kept: each script takes 6 ms, and 20 to 30 on a busy machine | after 2.0.0 | filed 2026-12-30 in kavach: `modules-that-stay-compiled` |
| L6 | goonj | The enclosed volume of any closed room (C3), so that kiran need not compute it | 7.2 | **done**: goonj 2.4.1, taken 2026-12-31. The volume stays kiran's, to the nearest f32; whether a room is closed is goonj's |
| L7 | majra | **The relay on Windows**, as a bundle without the three modules that need a futex | 9.1 | done 2026-12-29: 2.13.2 has `dist/majra-relay.cyr`, and `multiplayer` compiles on all three targets |
| L8 | hisab | A small bundle for vectors and matrices. All of hisab is 4.4 MB, a sixth of what a program may have, and every feature brings it | after 2.0.0 | hisab has an issue on the f32 vectors, written but not committed |
| L15 | bhava | A mood that doesn't drift: in f32 it is multiplied each frame, 136 ulp off after 600 frames (C69, C70). Each single step is within the limit | nothing | done: bhava 3.2.0 has a bundle in f64, `bhava-f64.cyr`, and kiran stands on that |
| L16 | shravan | **Sound files on Windows**: it calls `is_err`, which the stdlib doesn't have there, so a program that reaches a codec is refused; and its AAC encoder reads past a table, which ends the program there | 7.1 | **done**: shravan 2.12.8, taken 2026-12-31 |
| L17 | ganita | Public names for the triple-double steps below its correctly rounded functions. kiran's `src/wide.cyr` and badal call them by their private ones (`_gcr_td_mul` and others; since phase 5.2 also those for sines and exponentials, `_gcr_sc_acc_td` and `_gcr_expm1_td`), which a release may rename; the build would then fail | nothing | not filed: ganita is part of the stdlib, so it is for the discussion of L4 |
| L18 | bayan | Its strict TOML reader keeps the f64 of a number and not where its text stands, as its JSON reader does, so an f32 would be rounded twice (C25); and a public name for its check of UTF-8, which kiran's `src/scene.cyr` calls by the private one, `_jp_utf8_bad`. Stand-in: the simple reader is asked for the digits, in the rare case that they matter | nothing | not filed: bayan is part of the stdlib, so it is for the discussion of L4 |
| L19 | ganita | Exact running sums. kiran's `src/sum.cyr` is mathematics that knows nothing of games, and other libraries can use it as well. Once a toolchain that kiran is pinned to carries ganita's, `sum.cyr` goes. Since phase 5.2 the same holds for `src/exact.cyr`, products and sums of f32s without any error, which isn't in the issue there yet. hisab has such sums for itself, for four products at most (`_m4_xsum`) | nothing | filed 2026-12-29 at the maintainer's word, in ganita's `docs/development/issues/2026-12-29-exact-running-sums.md`, with `sum.cyr` to begin from |
| L20 | cyrius | `map_free_a` in the stdlib's hashmap, as vec has `vec_free_a`. `src/store.cyr` gives the two blocks of a map back by hand | nothing | not filed: it is the stdlib's, so it is for the discussion of L4 |
| L21 | cyrius | A call through a `dyn` refuses the number 0 for a parameter of type `*T` ("cannot pass an integer to struct parameter"), where a direct call and the guide take it. kiran only passes variables on, so nothing stands in for it. A game that calls a `KiranRenderer` has to pass an error, too | nothing | not filed: it is the language's, so it is for the discussion of L4 |
| L22 | cyrius | Sorting by who waits for whom. majra, dhvani, mabda, takumi, argonaut, nous and mela each have their own, with names of their own kind, and kiran's `src/scheduler.cyr` is one more. All of theirs give up on a circle, which C34 doesn't | nothing | not filed: a question for the stdlib, so it is for the discussion of L4 |
| L23 | cyrius | How many cores a program may run on. agnosai and mihi each have their own way, for Linux alone, and kiran's `kiran_cores` in `src/jobs.cyr` asks Windows as well | nothing | not filed: it is the stdlib's, so it is for the discussion of L4 |
| L24 | cyrius | Where an open file or folder really is. For Windows `lib/fs_win.cyr` has `win_handle_under`; for Linux there is nothing, nor a `realpath`, nor a name for the flag `O_PATH`. And on Windows a folder isn't "under" itself, for which there is only the private `_win_same_file`. That one says no when Wine gives 0 as the number of a volume, which it does now and then on a busy machine, 5 times in some 180,000 (2026-12-31), so kiran compares where the two are. kriya, hapi and mirshi each follow links by themselves. `src/files.cyr` asks `/proc/self/fd` | nothing | not filed: it is the stdlib's, so it is for the discussion of L4 |
| L25 | cyrius | `cyrius test --win` ends all that a finished suite leaves behind, and so also the wine server that it happened to start, on which other suites may still be running. They end with the code 0 and without their summary. A server that stays (`wineserver -p`) prevents it, as `scripts/gates.sh` has it | nothing | not filed: it is the tool's, so it is for the discussion of L4 |
| L26 | cyrius | A `#derive(Serialize, names = "...")` can't be broken over several lines, and `cyrius lint` objects to one past 120 characters. The 83 keys take 500. `scripts/gates.sh` lets just such lines pass | nothing | not filed: it concerns the language, so it is for the discussion of L4 |
| L27 | impetus | A call that reads a collider back: its shape, its offset, what it is made of. kiran's outlines show what the engine has, and get it by impetus's private names (`_im_b2_as_coll`, `_colliders`). Nor does it tell how heavy a body is, which what floats needs (`_body(h).inv_mass`) | nothing | **done**: impetus 2.1.1 (`get_collider`, `body_mass`), taken 2026-12-31. Wings still read a body's record, for what pushes and turns it |
| L28 | impetus | Without memory `add_collider` crashes over a hull, takes one without its points, or keeps a collider that its body doesn't know of; and `ImPhysicsWorld_new` doesn't say when it had none; in 2D a step in which two begin to touch crashes as well. kiran asks for the room before it calls, and looks whether all is there afterwards | nothing | **done**: impetus 2.1.1, taken 2026-12-31 |
| L29 | cyrius | `cyrius distlib` tries each bundle by itself, so one that builds on another of the same library can't pass: it writes `dist/kiran-physics.cyr`, says that it does not compile, and ends with 1. bhava has the same with its `store`. A line in the manifest that names what a bundle is tried with would do. `--check` is right, and `scripts/gates.sh` builds a program with all of them | nothing | not filed: it is the tool's, so it is for the discussion of L4 |
| L30 | pravash | A step for water with air above it. In `PvSphSolver.step` a drop that is thinner than water at rest has a pressure below 0 and pulls the others, so that the drops of a tap pull each other up to 50 m/s. A setting that ends the pressure at 0 would do. `_kiran_fluid_free_step` is the same step with that, made of pravash's private parts, and as fast | nothing | on pravash's roadmap ("Negative free-surface pressure") |
| L31 | pravash | Walls that count. To the solver a wall is empty space, so drops crowd at it, and a pool settles by one or two rows of drops. Drops in the wall, or a density that knows of it (Akinci and others, 2012), would do | nothing | on pravash's roadmap ("Boundary particles") |
| L32 | raasta | A public call that appends to a `RaastaBuf`. raasta gives its lists out as these and takes them back, but puts something into one only by the private `_raasta_buf_append`, which kiran uses for paths | nothing | **done**: raasta 2.1.1 (`raasta_buf_append`), taken 2026-12-31 |
| L33 | dhvani, garjan, ghurni, shravan, svara, prani, and cyrius | Memory that can be given back. They asked `alloc()`, which keeps everything, and once a game had a thread nothing could be led elsewhere: 0.4 MB for a sentence, 8 kB for a call | nothing | **done**: shravan 2.12.8, ghurni 2.8.2, dhvani 2.12.8, naad 2.3.9, garjan 2.9.2, svara 3.15.2 and prani 2.4.2, taken 2026-12-31. What is left is the stdlib's: it keeps 96 bytes of each arena, which waits for the discussion of L4 |
| L34 | cyrius | **`dce = true` refuses a program with dhvani on x86_64**: "dead-code elimination corrupted 3 live function bodies". Nothing is corrupted. `wp_compact` in `src/common/ir.cyr` keeps the jump tables of functions that it has taken out, and `_fx_audit_live` then finds these numbers inside functions that have moved there. Dropping the tables of what is gone would do; without them every function passes. Other targets build | nothing: such a program is built with `CYRIUS_DCE=0` and carries 5 MB that it doesn't use | not filed: it is the language's, and waits for the next pins |
| L35 | naad, garjan | The same bits on ARM. 5 of 47 sounds differ there in the last digit of an f64 (rain at its strongest, thunder, two kinds of water, footsteps on sand), as `f64_exp` does. ganita's correctly rounded one would do | nothing | **done**: garjan 2.9.1 and naad 2.3.8, taken 2026-12-31. A check holds all 47 sounds to one number on every target |
| L36 | shravan | Constants that set themselves up. Until somebody calls `shravan_init_constants()`, WAV and FLAC files are read and written as silence, and it says that all is well. Its other tables are made when they are first needed | nothing: kiran calls it | **done**: shravan 2.12.8, taken 2026-12-31 |
| L37 | shravan | **Vorbis**, which most `.ogg` files of games have. Only those with Opus are read; the others are told to be of no kind that can be read | such files have to be converted | shravan 2.12.8 has an error of its own for it, and kiran says so. The decoder waits for the maintainer: it is large |
| L38 | goonj, pravash | Another name for one of their two `logging_init`. A program with water and rooms, or with water and weather, gets the warning that the last one wins | nothing: neither is called | known there since 2026-11-15: soorat's issue in both |
| L39 | goonj | An error in place of the end. `goonj_alloc` ends the program when there is no memory, so a room or an echo that is too large takes the game with it. Constructors that take an allocator, and answer 0, would do | nothing: kiran makes the parts of an `Fdn` itself and keeps to goonj's functions that need no memory | **done**: goonj 2.4.1, taken 2026-12-31: `fdn_new_a` |
| L40 | svara, shabda | **A sentence in steps.** `svara_sequence_stream` returns at its end, after some 28 ms for 3.4 s, and a frame has 16. kiran makes one sound at a time by svara's public parts (`_kiran_speech_step`). And an error in place of the end when there is no memory: kiran reserves all that svara can want before it asks it | nothing | **done**: svara 3.15.1 and shabda 3.6.0, taken 2026-12-31. The steps stay kiran's, for L42 |
| L41 | prani | **A stream that is the whole call.** The present one leaves out how the mouth moves, the second tones, the trill, and how a call swells and fades. kiran makes the whole call in pieces (`_kiran_call_step`), to the last bit the same | nothing | **done**: prani 2.4.1, taken 2026-12-31 |
| L42 | svara | **Speech as fast and as loud as planned.** Its transitions take half of the time away, so that it speaks 376 words a minute, and hissing is 20 dB louder than vowels. kiran puts the sounds together itself, and makes each as loud as Fletcher measured it | nothing | both were on svara's roadmap, and wait for the maintainer; what kiran found is in the issue of L40 |
| L43 | prani | **A throat that goes on.** It begins anew every 20 ms, so that each call buzzes at 50 Hz, and clicks where the mouth moves; and voices lie 40 dB apart. kiran has a throat of its own, of prani's parts (`_kiran_call_own`, `_kiran_call_mouth`, `_kiran_call_even`) | nothing | **done**: prani 2.4.1, taken 2026-12-31: 365 lines fewer in `src/calls.cyr` |
| L44 | cyrius | The warning about large static data counts tables of constants, of which ganita has 53 KB and shabdakosh 30, and everything that nobody calls. A program with voices gets it at 142 KB, and nothing is wrong. With dead code taken out it is gone, but see L34 | nothing: `scripts/gates.sh` lets just this line pass | not filed: it is the language's, and waits for the next pins |
| L45 | svara | **A vibrato that moves.** It goes on by one sample for each period of the voice, so it stands still at its lowest, and every voice is 4 % too low. kiran turns it off | nothing | **done**: svara 3.15.1, taken 2026-12-31 |
| L46 | svara | **A diphthong as fast as any other sound.** On a context, which a stream needs, it takes 7 ms, and the others less than 1: its filters are worked out for every sample, where svara's other path does so for every 64th | nothing: one person who speaks takes up to 7 ms of a frame, for one block in ten | **done**: svara 3.15.1, taken 2026-12-31: less than 1 ms |
| L47 | shravan | **The sound of a film, packet by packet.** `mp4_decode_track` only decodes a track whole: 8 ms and 0.8 MB for each second. kiran does it with what shravan does that with itself, and so with private names (`src/film_sound.cyr`). And noise in AAC that is the same each time: shravan's goes on where the last decode has ended | nothing | **done**: shravan 2.12.8, taken 2026-12-31: `src/film_sound.cyr` has 283 lines, from 452 |
| L48 | dhvani | **Another rate for less.** `dh_rsr_frac_frame` works out the weights of its filter anew for each frame, though they come again every 160 frames from 44,100 to 48,000 | a film with 44,100 frames a second takes 1.7 ms of a block of 21, and 0.28 without that | **done**: dhvani 2.12.8, taken 2026-12-31: 0.74 ms, from 2.0 |
| L49 | soorat | **Where the pieces of a model are, and of what they are.** Its reader gives the shapes of a file and keeps the rest to itself: places, surfaces and whether one sees through them, which bones bend a corner, what the bones hang on. `src/models.cyr` takes that from what the reader has left, by private names | nothing | done and used 2026-12-30: `src/models.cyr` reads by `sr_load_gltf_model`, without private names |
| L50 | soorat | **Pictures for more than the colour**: metalness and roughness, bumps, glow. Where a file has the first, kiran takes the surface for no metal | models look flatter than they are | done and used 2026-12-30 |
| L51 | soorat | **A pipeline for meshes that bones bend.** It has the shader and nothing that draws with it, as in Rust. kiran bends each corner itself (`src/figures.cyr`), which takes 0.24 µs | crowds | done and used 2026-12-30: twenty figures of 10,000 corners take 1.7 ms and no longer 35.8. `src/figures.cyr` works out poses only |
| L52 | soorat | **More than 64 meshes that throw a shadow.** Its shadow pass takes 64 and clears what was there. `src/card.cyr` does the others with soorat's own steps | nothing | done and used 2026-12-30: `SrModelPipeline_render_shadows` can keep what is there |
| L53 | soorat | **Tightly packed bytes**: a valid file whose vertices have four bytes for their bones, and that doesn't say how far these are apart, is refused. `src/models.cyr` then says it, and asks once more | nothing | done and used 2026-12-30 |
| L54 | soorat | **More than one surface in a pass.** The mesh pipeline has one place for a surface and one for the lights. kiran makes up to 32 more pipelines that share all but these (`_kiran_card_set`); without them 100 surfaces took 7 ms and now 1.4 | nothing | done and used 2026-12-30: in `SrModelPipeline` each material has a place of its own |
| L55 | soorat | **Bones without memory**: where it works out a place without any error, and there is no memory for that, it crashes. Nobody outside can do anything about it | nothing, but for the moment in which memory runs out | done and used 2026-12-30: the fuzzer lets figures run out of memory as well |
| L56 | soorat | **Colour grading in its last step.** It has an exposure, and no brightness, contrast, saturation, vibrance, hue or dark corners. kiran shows the exposure, and says once that the others aren't shown | all of a level's `grading` on the screen | done and used 2026-12-30: all seven settings are seen |
| L57 | ranga | **Grey that stays grey.** Its filters cut off and don't round, so that a stronger or weaker saturation makes 13 to 22 of the 256 greys one level darker. And turning the hue takes two allocations for each pixel, and a blur of 16 pixels half a second for a million | nothing | **done**: ranga 2.5.1, taken 2026-12-31 |
| L58 | cyrius | **UDP on Windows, and JSON that says where its memory comes from.** `sys_recvfrom` answers -38 there, so nobody can say who has sent a packet; `src/net_wire.cyr` finds ws2_32's `recvfrom` the way in which the stdlib finds `sendto`. And `T_from_json_str` takes its memory from the heap for good, as soon as a thread was started: a component from another machine costs as much as it is large, each time | nothing | not filed: noted for the day on which the pin moves (the maintainer, 2026-12-30) |
| L59 | majra | **A relay can't be given back**: there is no `relay_free`. Six blocks and about 1 kB stay for each. kiran makes one only when a game asks for it | nothing | **done**: majra 2.13.5 (`relay_free`), taken 2026-12-31 |
| L60 | kavach | **For games**: each call of a module keeps 1.4 kB of the heap (`src/script_run.cyr`); a game can't bring its own `wasmtime`, which is looked for in three folders and not in the `PATH`; and there is no bundle for modules on Windows, where `wasmtime` runs as well | nothing. On Windows no script runs | **done**: kavach 3.14.11, taken 2026-12-31. Scripts run on Windows, by a `wasmtime.exe` beside the game; `kiran_script_runtime` names one; and a run leaves nothing behind |
| L61 | hoosh | **Its client says too little twice**: when there is no memory to read an answer it calls the answer broken, and it doesn't tell a certificate that nobody vouches for from a gateway that is down (`src/daimon.cyr`) | nothing | **done**: hoosh 3.0.7 (`HOOSHC_UNSAFE`), taken 2026-12-31 |
| L62 | cyrius | sandhi keeps 112 bytes of the heap for each request. A thousand questions are 0.1 MB. And its requests can't be cut off before an answer has begun, so each of a game's questions has a thread that nobody waits for | nothing | not filed: noted for the day on which the pin moves (the maintainer, 2026-12-30) |
| L63 | pavan | **Lift beyond the stall.** Its surfaces never stall. `src/wings.cyr` has Viterna and Corrigan's relations, which pavan's roadmap plans for its 2.2.x, and works out Helmbold's slope and the drag in triple precision | nothing | on pavan's own roadmap |
| L64 | ushma | **Heats of melting and boiling** for its metals, and water as ice and steam. `src/heat.cyr` and `src/dynamics.cyr` bring the numbers | nothing | **done**: ushma 2.1.1, taken 2026-12-31. Copper, aluminum and iron take up to 3 % more or less heat since, and steam conducts 2 % better |
| L65 | dravya | **For blows in a game**: Hertz's impact takes 200 µs for each of the two, and concrete and oak have no strength for being pressed. `src/wear.cyr` works out the same in 6 µs | nothing | **done**: dravya 2.2.1, taken 2026-12-31. Cast iron holds 960 MPa of a blow since, and no longer 300. The blow stays kiran's, which rounds once |
| L66 | bodh | **Three laws within 1 ulp**: Ebbinghaus' is up to 466 ulp off, Fitts' any number near where the result is 0, and infinite where a quotient doesn't fit, Hick's 1.5. `src/cognition.cyr` works them out in three f64s | nothing | **done**: bodh 2.1.1. kiran keeps its own three, as it needs nothing else of bodh |
| L67 | itihas | **Another name for `str_lower` and `str_upper`**, which abaco has as well, for C strings. sankhya needs itihas, and dhvani abaco, so `world` and `audio` together have both: with itihas behind abaco the registry of units ends the program, and the other way round the compiler warns twice | M10 | filed 2026-12-30 in itihas: `str-lower-and-str-upper-collide-with-abaco`; done 2026-12-30: 2.7.2, with `xalloc`, which avatara has as well |
| L68 | vanaspati | **An oak that takes as long as one**: by its preset it is half grown after 3 years of full growth, 6.5 with winters. `grown_after` in a level slows it | nothing | **done**: vanaspati 2.2.1, taken 2026-12-31: forestry's curve |
| L69 | shabda | **An engine without memory**: `shabda_g2p_new` ends the program when its tables get none (`vec: alloc failed`), and returns 0 only for the engine itself | nothing any more | **done**: shabda 3.6.1, taken 2026-12-31. Once a program has started a thread it can still end there, so the voices begin before |
| L70 | dhvani | **A resampler that begins in the middle**: a sound at another rate is made page by page as it is heard, and dhvani's streaming one only begins at frame 0 | nothing any more | **done**: dhvani 2.12.9, taken 2026-12-31: `dhvani_resampler_seek` |
| L71 | shravan | **A scratch block that is lost** under `CYRIUS_POISON` when there is no memory for its note | nothing any more | **done**: shravan 2.12.10 |
| L72 | soorat | **A skinned mesh is checked once for each node** that has it: 2,000 nodes on 30,000 corners, 1.4 MB, take 3.5 s | nothing | **done**: soorat 2.4.1, with eleven more cases of the same |
| L73 | vani | **Why a card doesn't open.** `vani_open_playback` tells one that is taken from all others, but not one that the user may not use from one that isn't there | kiran opens the device once more by itself and looks at what the kernel answers (`src/sound_card.cyr`) |
| L74 | shravan | **Decoders side by side.** They share what they work with, so only one thread may be in one at a time, and a film waits while a long sound is decoded | a lock around its calls (`src/sound_files.cyr`, `_kiran_decoders_take`) | filed 2027-01-01 |
| L75 | shravan | **No memory at a decoder's first use** ends the program: its tables are taken without a look | nothing; the fuzzer `audio/late` uses each decoder once before | filed by others 2027-01-01 (`two-answers-when-memory-runs-out`) |
| L76 | vani | **Which output can be heard.** Its mixer reads volumes and mutes, but not whether something is in a jack, nor what a screen says of its loudspeakers (`ELD`) | kiran asks the card's controls by itself, by vani's private names (`src/sound_card.cyr`) |
| L77 | dhancha | **The widgets without the desktop's connection.** Its bundle needs setu, which doesn't compile for Windows, and a game has a window of its own | menus are for Linux and AGNOS only | filed 2027-01-02: without four of its modules it compiles and runs on all three targets, to the same pixels |

Each row that is not filed is checked against the target's issues and CHANGELOG first. Since 2026-12-30 repairs in dependencies are filed in their repositories at once, in `docs/development/issues/`; what concerns the stdlib or the language is only noted here until the pins move (the maintainer).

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

By version in the [roadmap](roadmap.md): the known limits, a game loop with a window and input, menus, saving, the better models of §3.5, the pictures of films once tarang is ported (§1.2). Speed: what phase 11.1 finds slower. salai and joshua move to the bundles by plans of their own. The zugot recipe.
