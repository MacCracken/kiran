# Speed beside 1.1.0

Every benchmark of the Rust crate 1.1.0 has a counterpart here, under the same name, and this is what both take. The port was
never meant to be faster: it gives exact results where 1.1.0 gave f32 ones, and that was accepted before it began
([plan §8](kiran-port-plan.md#8-performance)). What a game would notice
became faster with 2.0.3: [below](#what-203-has-changed).

| | 1.1.0 | the port |
|---|---|---|
| Measured | 2026-12-23, by its release run, as `rust-old/bench-history.csv` has it | 2026-12-31, phase 11.3, after the audit; the eight that 2.0.3 has changed on 2027-01-01 |
| With | criterion's estimate, `cargo bench` | the lowest average of six runs of `cyrius bench` |
| On | not written down | AMD Ryzen 7 5800H, with a load of 5 to 20 from other work |

So the port's column is, if anything, too high: single runs under that load differed by up to four times. A line where the two are
within a factor of 1.5 says nothing about who is faster. An empty call costs the port's harness about 5 ns, which are in its column.

Of 119, 17 are faster, 13 take up to 1.5 times as long, 60 up to 5 times, and 29 longer than that.

## What it does to a frame

A frame at 60 a second has 16.7 ms.

| What | takes | of a frame |
|---|---|---|
| 1,000 entities that all move find their places in the world | 561 µs | 3.4% |
| 100 entities are written as JSON and read back | 433 µs | 2.6% |
| 1,000 entities that stand still keep theirs | 169 µs | 1.0% |
| 100 bodies make a step | 126 µs | 0.8% |
| 1,000 pictures are handed to the renderer | 65 µs | 0.4% |
| 1,000 boxes are looked at, whether the camera sees them | 52 µs | 0.3% |
| 100 figures go from one animation to another | 40 µs | 0.2% |
| A way through 50 by 50 cells | 24.9 µs | 0.1% |
| 1,000 entities are gone through | 18.4 µs | 0.1% |
| The camera follows somebody | 2.42 µs | 0.01% |
| The camera's matrix | 0.5 µs | 0.003% |

The boxes are those that the renderer asks for. `kiran_box_is_visible`, as 1.1.0 has it, takes 98 µs for as many, since it is given the matrix
each time and not the six planes.

## What 2.0.3 has changed

The lowest average of six runs each of 2.0.2 and 2.0.3, in turns on the same machine on 2027-01-01, with a load of 15 to 20 from other
work. All of it has the same bits as before.

| What | 2.0.2 | 2.0.3 | times as fast |
|---|---|---|---|
| `kiran_propagate_transforms`, 1,000 that stand still | 534 µs | 169 µs | 3.2 |
| the same, 1,000 that all move | 566 µs | 561 µs | 1.0 |
| `kiran_transform_matrix` | 212 ns | 145 ns | 1.5 |
| `kiran_camera_view_projection` | 6.47 µs | 0.53 µs | 12 |
| `kiran_camera_view` | 4.77 µs | 0.32 µs | 15 |
| `kiran_frustum_of_camera` | 4.18 µs | 0.76 µs | 5.5 |
| `kiran_box_is_visible`, 100 boxes | 34.4 µs | 9.8 µs | 3.5 |
| a frame with 100 pictures | 11.2 µs | 6.5 µs | 1.7 |
| a figure that plays one animation | 225 ns | 176 ns | 1.3 |
| a figure that goes over into another | 629 ns | 401 ns | 1.6 |

## All of them

| Benchmark | 1.1.0 | the port | times as long |
|---|---|---|---|
| `animation/tick_no_transition` | 9.16 ns | 176 ns | 19 |
| `animation/tick_with_blend` | 6.67 ns | 401 ns | 60 |
| `animation/evaluate_10_transitions` | 4.99 ns | 228 ns | 46 |
| `archetype/insert_1000` | 540 µs | 394 µs | 0.73 |
| `archetype/query_1000` | 6.22 µs | 18.4 µs | 2.96 |
| `archetype/query2_1000` | 12.2 µs | 31.5 µs | 2.59 |
| `archetype/get_component` | 60.4 ns | 36 ns | 0.60 |
| `asset/register_100_assets` | 6.62 ms | 687 µs | 0.10 |
| `asset/lookup_by_path` | 106 ns | 160 ns | 1.51 |
| `asset/preprocess_pipeline_steps_for` | 116 ns | 140 ns | 1.21 |
| `biology/physiology/create` | 12.8 ns | 43 ns | 3.36 |
| `biology/physiology/with_gait` | 26.3 ns | 49 ns | 1.86 |
| `biology/physiology/insert_component` | 60 ns | 163 ns | 2.72 |
| `biology/microbe/create` | 31.9 ns | 64 ns | 2.00 |
| `biology/microbe/with_growth_rate` | 35.6 ns | 67 ns | 1.88 |
| `biology/metabolic/create` | 9.65 ns | 6 ns | 0.62 |
| `biology/metabolic/is_energy_crisis` | 0.912 ns | 5 ns | 5.48 |
| `biology/metabolic/is_anaerobic` | 0.922 ns | 5 ns | 5.42 |
| `biology/plant/seed` | 35.1 ns | 71 ns | 2.02 |
| `biology/plant/mature` | 32.1 ns | 79 ns | 2.46 |
| `biology/plant/total_mass` | 0.856 ns | 160 ns | 187 |
| `clock/tick` | 8.16 ns | 197 ns | 24 |
| `clock/consume_fixed` | 8.88 ns | 508 ns | 57 |
| `dynamics/em_field/create` | 16.6 ns | 35 ns | 2.10 |
| `dynamics/em_field/create_electric_only` | 16.5 ns | 25 ns | 1.51 |
| `dynamics/em_field/insert_component` | 68.9 ns | 127 ns | 1.84 |
| `dynamics/material/create_steel` | 19 ns | 29 ns | 1.53 |
| `dynamics/material/create_aluminum` | 14.3 ns | 29 ns | 2.03 |
| `dynamics/material/is_yielded` | 1.02 ns | 35 ns | 34 |
| `dynamics/thermal/create` | 15.9 ns | 39 ns | 2.45 |
| `dynamics/thermal/apply_heat` | 11.7 ns | 611 ns | 52 |
| `dynamics/thermal/with_phase` | 19 ns | 44 ns | 2.32 |
| `dynamics/aero/create` | 19 ns | 22 ns | 1.16 |
| `events/publish_100` | 9.29 µs | 14.3 µs | 1.54 |
| `events/publish_drain_100` | 12.9 µs | 14.5 µs | 1.12 |
| `events/multi_type_publish_drain` | 10 µs | 15.5 µs | 1.54 |
| `game_loop/tick_10_entities` | 83.1 ns | 309 ns | 3.72 |
| `hierarchy/spawn_10_with_children` | 9.29 µs | 32.8 µs | 3.53 |
| `hierarchy/propagate_1000_transforms` | 166 µs | 169 µs | 1.02 |
| `input/process_key_event` | 138 ns | 64 ns | 0.46 |
| `input/query_key_state` | 61.2 ns | 16 ns | 0.26 |
| `input/clear_frame` | 18.1 ns | 55 ns | 3.04 |
| `input/process_10_keys` | 1.77 µs | 688 ns | 0.39 |
| `input/mouse_button_edge` | 308 ns | 173 ns | 0.56 |
| `job/scope_100_jobs` | 7.1 µs | 6.5 µs | 0.92 |
| `job/scope_1000_jobs` | 36.8 µs | 32.7 µs | 0.89 |
| `navigation/grid_astar_20x20` | 2.05 µs | 9.09 µs | 4.43 |
| `navigation/grid_astar_50x50` | 5.1 µs | 24.9 µs | 4.88 |
| `navigation/flow_field_20x20` | 19.4 µs | 76.5 µs | 3.95 |
| `navigation/nav_agent_step` | 10.3 ns | 74 ns | 7.18 |
| `net/build_snapshot_100` | 3.92 µs | 12.8 µs | 3.27 |
| `net/build_delta_100` | 2.27 µs | 26 µs | 11 |
| `net/apply_snapshot_100` | 2.22 µs | 4.74 µs | 2.13 |
| `net/snapshot_serde_100` | 46.9 µs | 433 µs | 9.23 |
| `net/net_state_messaging` | 7.24 µs | 11 µs | 1.52 |
| `personality/create` | 26.5 ns | 113 ns | 4.26 |
| `personality/stimulate` | 5.36 ns | 15 ns | 2.80 |
| `personality/decay` | 4.31 ns | 23 ns | 5.34 |
| `personality/compose_prompt` | 641 ns | 2.31 µs | 3.61 |
| `personality/process_stimuli_100` | 7.24 µs | 24.6 µs | 3.40 |
| `personality/decay_all_100` | 5.45 µs | 6.01 µs | 1.10 |
| `physics/step_100_bodies` | 127 µs | 126 µs | 0.99 |
| `pool/acquire_release_100` | 726 ns | 2.98 µs | 4.11 |
| `pool/arena_alloc_reset` | 677 ns | 520 ns | 0.77 |
| `pool/simd_vec_apply_1000` | 1.01 µs | 16.5 µs | 16 |
| `pool/simd_vec_add_assign_1000` | 166 ns | 197 ns | 1.18 |
| `pool/soa3d_translate_1000` | 454 ns | 983 ns | 2.17 |
| `pool/soa3d_add_velocities_1000` | 646 ns | 595 ns | 0.92 |
| `reload/diff_update_10` | 18.9 µs | 53.4 µs | 2.82 |
| `render/camera_view_projection` | 97.8 ns | 525 ns | 5.37 |
| `render/null_renderer_frame` | 19.1 ns | 87 ns | 4.57 |
| `render/orbit_controller_apply` | 2.3 ns | 3.6 µs | 1563 |
| `render/fly_controller_move` | 9.54 ns | 5.5 µs | 577 |
| `render/follow_controller` | 5.25 ns | 2.42 µs | 461 |
| `render/aabb_is_visible_100` | 3.42 µs | 9.83 µs | 2.87 |
| `render/null_renderer_10_commands` | 120 ns | 632 ns | 5.25 |
| `resources/get_resource` | 20.9 ns | 26 ns | 1.25 |
| `resources/get_resource_mut` | 15.7 ns | 26 ns | 1.66 |
| `scene/load_10_entities` | 28 µs | 46.9 µs | 1.68 |
| `scene/load_100_entities` | 251 µs | 381 µs | 1.52 |
| `scene/spawn_10_entities` | 6.41 µs | 16.6 µs | 2.60 |
| `scene/spawn_100_entities` | 63.7 µs | 104 µs | 1.64 |
| `scene/scene_serialize` | 59.8 µs | 147 µs | 2.46 |
| `scheduler/run_4_systems` | 17 ns | 80 ns | 4.71 |
| `scheduler/run_10_systems` | 22.1 ns | 208 ns | 9.41 |
| `scheduler_ordering/run_10_systems_ordered` | 37.7 ns | 203 ns | 5.39 |
| `scheduler_ordering/run_50_systems_4_stages` | 162 ns | 974 ns | 6.03 |
| `science/chemistry/chemical_body_create` | 32.4 ns | 42 ns | 1.29 |
| `science/chemistry/chemical_body_builder` | 33.8 ns | 45 ns | 1.33 |
| `science/chemistry/geological_body_create` | 22.8 ns | 44 ns | 1.93 |
| `science/chemistry/radioactive_source_create` | 28.1 ns | 58 ns | 2.06 |
| `science/astronomy/celestial_circular` | 32.8 ns | 66 ns | 2.01 |
| `science/astronomy/celestial_elliptical` | 32.3 ns | 61 ns | 1.89 |
| `science/astronomy/weather_standard` | 8.21 ns | 64 ns | 7.80 |
| `science/astronomy/weather_builder` | 23 ns | 73 ns | 3.17 |
| `science/lore/culture_profile_create` | 47.1 ns | 175 ns | 3.71 |
| `science/lore/culture_profile_builder` | 60.7 ns | 203 ns | 3.35 |
| `science/lore/stochastic_uniform` | 21 ns | 88 ns | 4.19 |
| `science/lore/stochastic_normal` | 20.5 ns | 92 ns | 4.49 |
| `script/send_100_messages` | 20.7 µs | 23 µs | 1.11 |
| `script/run_10_scripted_entities` | 67.5 µs | 58.4 µs | 0.86 |
| `soorat/frame_empty` | 10.1 ns | 60 ns | 5.93 |
| `soorat/frame_10_sprites` | 168 ns | 682 ns | 4.06 |
| `soorat/frame_100_sprites` | 1.56 µs | 6.48 µs | 4.15 |
| `voice/voice_source_create` | 26.3 ns | 178 ns | 6.77 |
| `voice/voice_source_builder` | 24.1 ns | 202 ns | 8.39 |
| `voice/creature_voice_create` | 24.6 ns | 82 ns | 3.33 |
| `voice/creature_voice_builder` | 46.1 ns | 96 ns | 2.08 |
| `voice/voice_insert_component` | 61.5 ns | 291 ns | 4.73 |
| `world/spawn_entity` | 8.99 ns | 36 ns | 4.00 |
| `world/spawn_despawn` | 17.3 ns | 112 ns | 6.47 |
| `world/insert_component` | 74.5 ns | 94 ns | 1.26 |
| `world/get_component` | 35 ns | 35 ns | 1.00 |
| `world/has_component` | 30.4 ns | 35 ns | 1.15 |
| `world/remove_component` | 117 ns | 191 ns | 1.63 |
| `world/entity_count` | 0.832 ns | 6 ns | 7.21 |
| `world/spawn_100_entities` | 11.9 µs | 15.3 µs | 1.29 |
| `world/despawn_with_components` | 19 µs | 12.7 µs | 0.67 |
| `world/iterate_components` | 35.5 µs | 33.2 µs | 0.93 |
