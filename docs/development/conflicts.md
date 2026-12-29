# Conflicts with 1.1.0

Every place where Rust 1.1.0 gives something else than exact mathematics or its own documentation, with both values. Accuracy wins ([plan](kiran-port-plan.md), §3.4). A row that changes an answer, and not only its digits, needs the maintainer's word
before it is built.

"Exact" is worked out from the same inputs by the [oracle](../guides/oracle.md), by two methods, and rounded to the format that is stored. `scripts/oracle/cross.py` holds every row that can be calculated against the exact value printed here. The values of
1.1.0 were read off the crate itself. An "ulp" is the distance to the next number of the format.

**State**: C1 to C31 are from the plan and accepted. C32 to C52 were found by the sweep of the core (phase 0.4, 2026-12-29). The sweep of the rest (phase 0.5) will add more.

## A. The answer itself changes

### Accepted

C1, C2 and C5 were accepted with the plan's decisions D3, D4 and D5, the others with the rule that accuracy wins.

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

### Open: for the maintainer

In all five the documentation of 1.1.0 says one thing and the code does another. "Right" is what the documentation says, and what the port would do.

| # | Call | Rust 1.1.0 | Right | Cause |
|---|---|---|---|---|
| **C32** | `World::despawn` of an entity that is despawned already<br>`insert_component` and `set_parent` on one | "entity 0v0 does not exist" (`EntityNotFound`). Once the slot is used again, `despawn` says "has already been despawned" | "has already been despawned" (`EntityDespawned`) every time. "Does not exist" is left for an entity that there never was | whether the slot is free is looked at before the generation. `EntityDespawned` is documented as "already despawned (stale handle)" |
| **C33** | `propagate_transforms`, a child whose `Parent` was set by hand and that is not on the parent's `Children` list | no `GlobalTransform` at all, or for ever the last one it had | parent × child, as for every other | documented for "every entity that has a `Transform`". The walk only follows `Children`. The port goes by `Parent`; entities in a circle have no root and still get none |
| **C34** | `Scheduler`: "late" after "early", and in the same stage "a" after "b" and "b" after "a" | late, early, a, b | early, late, a, b | one circle throws away every constraint of its stage. Documented: "respects before/after ordering constraints". Only those of the circle cannot be respected |
| **C35** | `AssetRegistry::register` of a file that is not there yet, and written later | never reported by `poll_changes`, and its size stays 0 | reported once it is there | documented: "register an asset and start watching it". A watched file that goes missing and returns is reported already |
| **C36** | `ActionMap::is_action_just_pressed`, a trigger that goes from 0 to 1 and back to 0 within one frame | false. For a key that is pressed and released within one frame it is true | true for both | documented: pressed "when the axis crosses the threshold". Only its values at the end of two frames are compared |

## B. The same answer with fewer wrong digits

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
| C37 | `OrbitController::rotate`, 600 × 0.01 rad, yaw | 6.0000424 | 6.0 | 89 |
| C38 | `OrbitController::zoom`, from 50, 400 × 0.1 | 10.000191 | 9.999999 | 201 |
| C39 | `FlyController::rotate`, 1,000 × 0.001 rad, pitch | 0.9999907 | 1.0 | 78 |
| C40 | `InputState::mouse_delta`, 0.1 → 1000.3 → 0.4 | 0.2999999999999545 | 0.30000000000000004 | 820 |
| C41 | `InputState::scroll_delta`, 0.1, 0.2, −0.3 | 5.551115123125783e-17 | 2.7755575615628914e-17 | cancelled |
| C42 | `Transform::matrix`, turned by 90° about z (0, 0, 0.70710677, 0.70710677), first element | 5.9604645e-8 | 3.4228542e-8 | cancelled |
| C43 | `Camera::projection_matrix`, 1 rad, 1.25, 0.1 to 100, first element | 1.46439 | 1.4643902 | 1.2 |
| C44 | `OrthoCamera::projection_matrix`, −16 to 10, −9 to 5, 0.1 to 10, x of the move | 0.23076925 | 0.23076923 | 1.1 |
| C45 | `FlyController::forward`, yaw −2.5, pitch −1, z | −0.4328597 | −0.43285975 | 1.8 |
| C46 | `FrameProfiler::system_averages`, once 1,000,004 ns and then 1,000 × 1,000,000 ns | 1,000,004 ns: it stands still | 1,000,000 ns | 4 ns |
| C47 | `FrameProfiler::slow_frame_percentage`, 209 of 354 | 59.03954802259888 | 59.03954802259887 | 1.3 |
| C48 | `FrameProfiler::overlay_text`, 68.0645 ms | 68.064 | 68.065 | a tie |
| | the same, 273 slow frames of 400 (68.25 %) | 68.2 % | 68.3 % | a tie |

C21, C25 and C48 are within the limit: 1.1.0's value is one of the two neighbours, or as near as the other one. They are here because 1.1.0 rounds twice, and so the same half goes up in one case and down in the next: of 20,000 ties in the overlay 9,995
went up. The port rounds once, and a tie away from zero, as `ColorGrading` does.

## C. Lost to overflow or underflow, although the result fits

| # | Call | Rust 1.1.0 | Exact |
|---|---|---|---|
| C26 | `AABB::center` of 3e38 and 3.2e38 | ∞ | 3.1e38 |
| C27 | `NetInterpolation::current`, −3e38 → 3e38 at 0.5 | ∞ | 0 |
| C28 | `PredictionBuffer::check_prediction`, (3e19, 4e19, 0) apart | ∞ | 5e19 |
| | (3e-23, 4e-23, 0) apart | 5.293956e-23 | 5e-23 |
| C29 | `FluidBody::compute_buoyancy`, 1e30 m³, 1e10 kg/m³, 1e-5 m/s² | NaN, ∞, NaN | 0, 1e35, 0 |
| C49 | `Camera::view_matrix`, target 2e19 away along x, or 2e-23 | looks along −z | looks along x |
| | `up` of length 2e19 | some other direction is taken for up | up |
| C50 | `AABB::is_visible`, a box beyond the right plane where x and w pass 3.4e38 | visible | culled |
| C51 | `SimdVec::sum` of 3e38, 3e38, −3e38 | ∞ | 3e38 |
| | `SimdVec::dot`, 1e30·1e30 − 1e30·1e30 | NaN | 0 |
| C52 | `FlyController::fly`, speed 1e30, forward 1e10, 1e-10 s | ∞ | 1e30 |
| | `propagate_transforms`, scales 1e30, 1e30 and 1e-30 | ∞ | 1e30 |

`view_matrix` loses the direction from 2^64 (1.8e19) up and from 2^-75 (2.6e-23) down, because the square of the length does not fit into an f32.

## D. Read in the code, not run

The profiler takes its times from the system clock.

| # | Call | Rust 1.1.0 | Exact |
|---|---|---|---|
| C30 | `FrameProfiler::average_fps`, frames of 16,666,666 and 16,666,667 ns | 60.0000024 | 60.0000006 |
| C31 | its default limit, documented as "60fps threshold" | 16.67 ms | 16.6666… ms (1000/60) |

A threshold that is no number falls back to "16.67 ms". That is documented as it is, and stays.

## How often

500 random calls for each function, with inputs as a game has them. "Wrong" is more than 1 ulp off, or another decision.

| Function | Wrong | Worst, ulp |
|---|---|---|
| `Camera::view_matrix` | 359 | 220 |
| `Camera::projection_matrix` | 102 | 1.8 |
| `Camera::view_projection` | 440 | 266 |
| `OrthoCamera::projection_matrix` | 253 | 2.4 |
| `OrbitController::rotate`, up to 59 turns | 333 | 779 |
| `OrbitController::zoom`, up to 59 steps | 183 | 17 |
| `OrbitController::apply` | 181 | 263 |
| `FlyController::rotate`, up to 59 turns | 347 | 312 |
| `FlyController::forward`, `right` | 32 | 1.5 |
| `FlyController::fly`, up to 49 frames | 486 | 4,993 |
| `Transform::matrix` | 421 | 628 |
| `propagate_transforms`, up to 8 levels | 492 | 3,522 |
| `InputState::mouse_delta`, up to 10 moves | 163 | 384 |
| `InputState::scroll_delta`, up to 11 moves | 79 | 40 |
| `GameClock`, up to 89 frames | 209, 6 of them another number of steps | 78,903 after an hour (C14) |
| `AnimState::tick`, up to 89 frames | 385, 5 of them another tick for the end of a blend | — (C7) |
| `SimdVec::sum`, `dot` | 137, 92 | 135 and more |
| `FrameProfiler::system_averages` | 77 | 2 ns |
| `FrameProfiler::slow_frame_percentage` | 4 | 1.1 |

A whole matrix counts as one call, and the worst values are elements that nearly cancel. `FollowController::follow` is not in the table, because D3 changes its formula.

## Looked at, no conflict

- `archetype`, `asset`, `gizmos`, `job`, `reload` and `state` calculate nothing that is rounded. Where their documentation and their code part, there is a row above
- `AABB::from_center`, `center`, `contains_point`, `intersects`. `is_visible` in 500 random cameras; its errors lie on the edge (C4)
- Numbers in scene files that are kept as f64, and every position that `save_scene` writes, which `load_scene` reads back to the bit
- The exposure table of `ColorGrading` (all 256,256 combinations of −5 to 5 stops and 256 levels), the 0.2 and 0.8 luminance limits on flat frames, `doppler` on three samples, and the standard atmosphere's 288.15 K and 101,325 Pa
- `near` equal to `far`, or a box of no width in `OrthoCamera`: there is no right value. 1.1.0 gives ∞ or NaN
- An entity that loses its `Transform` keeps its last `GlobalTransform`. Nothing is documented against it
- `SimdVec::new().sum()` is −0.0 in 1.1.0, and 0.0 in the port. The two are equal

**Orders that 1.1.0 leaves to chance.** They come from hash maps: `AssetRegistry::assets_of_type` gave 43 different orders in 50 runs, and `AssetRegistry::poll_changes`, `FileWatcher::poll_changes` and `SceneReloader::poll_and_reload` go through the
same kind of map. The last decides which indices new entities get. The port takes the order of registration ([ADR 007](../adr/007-component-ids-and-order.md)).

**Not swept yet** (phase 0.5): `physics.rs`, the portal, directivity and reverberation wrappers, frame histograms, sound and network beyond the rows above, and everything in `dynamics`, `personality`, `biology`, `chemistry`, `astronomy` and `lore` that is not
named above.

## Repeat it

`scripts/oracle/sweep.py PROGRAM` sends calls to a program and holds its answers against the oracle. For this sweep the program was a small one around the frozen crate, built outside `rust-old/` and not kept, as no Rust goes into the tooling. From M1 on it is the
port's own.
