# Speed beside 1.1.0

Every benchmark of the Rust crate 1.1.0 has a counterpart here, under the same name, and this is what both take. The port was
never meant to be faster: it gives exact results where 1.1.0 gave f32 ones, and that was accepted before it began
([plan §8](kiran-port-plan.md#8-performance)). What a game would notice is in the [roadmap](roadmap.md#20x--what-a-game-trips-over).

| | 1.1.0 | the port |
|---|---|---|
| Measured | 2026-12-23, by its release run, as `rust-old/bench-history.csv` has it | 2026-12-31, phase 11.1 |
| With | criterion's estimate, `cargo bench` | the lowest average of six runs of `cyrius bench` |
| On | not written down | AMD Ryzen 7 5800H, with a load of 11 to 18 from other work |

So the port's column is, if anything, too high: single runs under that load differed by up to four times. A line where the two are
within a factor of 1.5 says nothing about who is faster. An empty call costs the port's harness about 5 ns, which are in its column.

Of 119, 13 are faster, 16 take up to 1.5 times as long, 60 up to 5 times, and 30 longer than that.

## What it does to a frame

A frame at 60 a second has 16.7 ms.

| What | takes | of a frame |
|---|---|---|
| 1,000 entities find their places in the world | 600 µs | 3.6% |
| 1,000 boxes are looked at, whether the camera sees them | 372 µs | 2.2% |
| 100 entities are written as JSON and read back | 432 µs | 2.6% |
| 1,000 pictures are handed to the renderer | 130 µs | 0.8% |
| 100 bodies make a step | 123 µs | 0.7% |
| 100 figures go from one animation to another | 59.9 µs | 0.4% |
| A way through 50 by 50 cells | 25.4 µs | 0.2% |
| 1,000 entities are gone through | 21.5 µs | 0.1% |
| The camera's matrix | 7.07 µs | 0.04% |
| The camera follows somebody | 2.51 µs | 0.02% |

## All of them

| Benchmark | 1.1.0 | the port | times as long |
|---|---|---|---|
| `animation/tick_no_transition` | 9.16 ns | 197 ns | 21 |
| `animation/tick_with_blend` | 6.67 ns | 599 ns | 90 |
| `animation/evaluate_10_transitions` | 4.99 ns | 253 ns | 51 |
| `archetype/insert_1000` | 540 µs | 525 µs | 0.97 |
| `archetype/query_1000` | 6.22 µs | 21.5 µs | 3.45 |
| `archetype/query2_1000` | 12.2 µs | 35 µs | 2.88 |
| `archetype/get_component` | 60.4 ns | 39 ns | 0.65 |
| `asset/register_100_assets` | 6.62 ms | 768 µs | 0.12 |
| `asset/lookup_by_path` | 106 ns | 189 ns | 1.79 |
| `asset/preprocess_pipeline_steps_for` | 116 ns | 159 ns | 1.37 |
| `biology/physiology/create` | 12.8 ns | 44 ns | 3.44 |
| `biology/physiology/with_gait` | 26.3 ns | 50 ns | 1.90 |
| `biology/physiology/insert_component` | 60 ns | 163 ns | 2.72 |
| `biology/microbe/create` | 31.9 ns | 66 ns | 2.07 |
| `biology/microbe/with_growth_rate` | 35.6 ns | 68 ns | 1.91 |
| `biology/metabolic/create` | 9.65 ns | 5 ns | 0.52 |
| `biology/metabolic/is_energy_crisis` | 0.912 ns | 5 ns | 5.48 |
| `biology/metabolic/is_anaerobic` | 0.922 ns | 5 ns | 5.42 |
| `biology/plant/seed` | 35.1 ns | 73 ns | 2.08 |
| `biology/plant/mature` | 32.1 ns | 84 ns | 2.61 |
| `biology/plant/total_mass` | 0.856 ns | 165 ns | 193 |
| `clock/tick` | 8.16 ns | 185 ns | 23 |
| `clock/consume_fixed` | 8.88 ns | 445 ns | 50 |
| `dynamics/em_field/create` | 16.6 ns | 34 ns | 2.04 |
| `dynamics/em_field/create_electric_only` | 16.5 ns | 26 ns | 1.58 |
| `dynamics/em_field/insert_component` | 68.9 ns | 130 ns | 1.89 |
| `dynamics/material/create_steel` | 19 ns | 31 ns | 1.63 |
| `dynamics/material/create_aluminum` | 14.3 ns | 31 ns | 2.17 |
| `dynamics/material/is_yielded` | 1.02 ns | 38 ns | 37 |
| `dynamics/thermal/create` | 15.9 ns | 42 ns | 2.64 |
| `dynamics/thermal/apply_heat` | 11.7 ns | 693 ns | 59 |
| `dynamics/thermal/with_phase` | 19 ns | 51 ns | 2.69 |
| `dynamics/aero/create` | 19 ns | 27 ns | 1.42 |
| `events/publish_100` | 9.29 µs | 15.8 µs | 1.70 |
| `events/publish_drain_100` | 12.9 µs | 15.7 µs | 1.22 |
| `events/multi_type_publish_drain` | 10 µs | 15.8 µs | 1.58 |
| `game_loop/tick_10_entities` | 83.1 ns | 267 ns | 3.21 |
| `hierarchy/spawn_10_with_children` | 9.29 µs | 21.5 µs | 2.31 |
| `hierarchy/propagate_1000_transforms` | 166 µs | 600 µs | 3.61 |
| `input/process_key_event` | 138 ns | 61 ns | 0.44 |
| `input/query_key_state` | 61.2 ns | 14 ns | 0.23 |
| `input/clear_frame` | 18.1 ns | 33 ns | 1.82 |
| `input/process_10_keys` | 1.77 µs | 633 ns | 0.36 |
| `input/mouse_button_edge` | 308 ns | 150 ns | 0.49 |
| `job/scope_100_jobs` | 7.1 µs | 6.2 µs | 0.87 |
| `job/scope_1000_jobs` | 36.8 µs | 47 µs | 1.28 |
| `navigation/grid_astar_20x20` | 2.05 µs | 9.18 µs | 4.47 |
| `navigation/grid_astar_50x50` | 5.1 µs | 25.4 µs | 4.97 |
| `navigation/flow_field_20x20` | 19.4 µs | 77.2 µs | 3.98 |
| `navigation/nav_agent_step` | 10.3 ns | 75 ns | 7.28 |
| `net/build_snapshot_100` | 3.92 µs | 12.5 µs | 3.20 |
| `net/build_delta_100` | 2.27 µs | 25.3 µs | 11 |
| `net/apply_snapshot_100` | 2.22 µs | 4.89 µs | 2.20 |
| `net/snapshot_serde_100` | 46.9 µs | 432 µs | 9.21 |
| `net/net_state_messaging` | 7.24 µs | 11.3 µs | 1.55 |
| `personality/create` | 26.5 ns | 127 ns | 4.79 |
| `personality/stimulate` | 5.36 ns | 14 ns | 2.61 |
| `personality/decay` | 4.31 ns | 22 ns | 5.11 |
| `personality/compose_prompt` | 641 ns | 2.23 µs | 3.48 |
| `personality/process_stimuli_100` | 7.24 µs | 24.4 µs | 3.36 |
| `personality/decay_all_100` | 5.45 µs | 5.79 µs | 1.06 |
| `physics/step_100_bodies` | 127 µs | 123 µs | 0.97 |
| `pool/acquire_release_100` | 726 ns | 2.84 µs | 3.91 |
| `pool/arena_alloc_reset` | 677 ns | 505 ns | 0.75 |
| `pool/simd_vec_apply_1000` | 1.01 µs | 18.2 µs | 18 |
| `pool/simd_vec_add_assign_1000` | 166 ns | 193 ns | 1.16 |
| `pool/soa3d_translate_1000` | 454 ns | 1.04 µs | 2.29 |
| `pool/soa3d_add_velocities_1000` | 646 ns | 644 ns | 1.00 |
| `reload/diff_update_10` | 18.9 µs | 49.9 µs | 2.63 |
| `render/camera_view_projection` | 97.8 ns | 7.07 µs | 72 |
| `render/null_renderer_frame` | 19.1 ns | 84 ns | 4.41 |
| `render/orbit_controller_apply` | 2.3 ns | 3.53 µs | 1533 |
| `render/fly_controller_move` | 9.54 ns | 5 µs | 524 |
| `render/follow_controller` | 5.25 ns | 2.51 µs | 478 |
| `render/aabb_is_visible_100` | 3.42 µs | 37.2 µs | 11 |
| `render/null_renderer_10_commands` | 120 ns | 608 ns | 5.05 |
| `resources/get_resource` | 20.9 ns | 25 ns | 1.20 |
| `resources/get_resource_mut` | 15.7 ns | 26 ns | 1.66 |
| `scene/load_10_entities` | 28 µs | 45.5 µs | 1.62 |
| `scene/load_100_entities` | 251 µs | 381 µs | 1.52 |
| `scene/spawn_10_entities` | 6.41 µs | 13.2 µs | 2.05 |
| `scene/spawn_100_entities` | 63.7 µs | 109 µs | 1.71 |
| `scene/scene_serialize` | 59.8 µs | 146 µs | 2.44 |
| `scheduler/run_4_systems` | 17 ns | 66 ns | 3.88 |
| `scheduler/run_10_systems` | 22.1 ns | 148 ns | 6.69 |
| `scheduler_ordering/run_10_systems_ordered` | 37.7 ns | 149 ns | 3.95 |
| `scheduler_ordering/run_50_systems_4_stages` | 162 ns | 693 ns | 4.29 |
| `science/chemistry/chemical_body_create` | 32.4 ns | 39 ns | 1.20 |
| `science/chemistry/chemical_body_builder` | 33.8 ns | 45 ns | 1.33 |
| `science/chemistry/geological_body_create` | 22.8 ns | 44 ns | 1.93 |
| `science/chemistry/radioactive_source_create` | 28.1 ns | 57 ns | 2.03 |
| `science/astronomy/celestial_circular` | 32.8 ns | 67 ns | 2.04 |
| `science/astronomy/celestial_elliptical` | 32.3 ns | 64 ns | 1.98 |
| `science/astronomy/weather_standard` | 8.21 ns | 65 ns | 7.92 |
| `science/astronomy/weather_builder` | 23 ns | 75 ns | 3.26 |
| `science/lore/culture_profile_create` | 47.1 ns | 145 ns | 3.08 |
| `science/lore/culture_profile_builder` | 60.7 ns | 175 ns | 2.88 |
| `science/lore/stochastic_uniform` | 21 ns | 78 ns | 3.72 |
| `science/lore/stochastic_normal` | 20.5 ns | 76 ns | 3.71 |
| `script/send_100_messages` | 20.7 µs | 19.3 µs | 0.93 |
| `script/run_10_scripted_entities` | 67.5 µs | 52.9 µs | 0.78 |
| `soorat/frame_empty` | 10.1 ns | 59 ns | 5.83 |
| `soorat/frame_10_sprites` | 168 ns | 1.38 µs | 8.25 |
| `soorat/frame_100_sprites` | 1.56 µs | 13 µs | 8.36 |
| `voice/voice_source_create` | 26.3 ns | 147 ns | 5.59 |
| `voice/voice_source_builder` | 24.1 ns | 165 ns | 6.85 |
| `voice/creature_voice_create` | 24.6 ns | 76 ns | 3.08 |
| `voice/creature_voice_builder` | 46.1 ns | 89 ns | 1.93 |
| `voice/voice_insert_component` | 61.5 ns | 255 ns | 4.15 |
| `world/spawn_entity` | 8.99 ns | 34 ns | 3.78 |
| `world/spawn_despawn` | 17.3 ns | 106 ns | 6.12 |
| `world/insert_component` | 74.5 ns | 90 ns | 1.21 |
| `world/get_component` | 35 ns | 34 ns | 0.97 |
| `world/has_component` | 30.4 ns | 33 ns | 1.08 |
| `world/remove_component` | 117 ns | 179 ns | 1.53 |
| `world/entity_count` | 0.832 ns | 6 ns | 7.21 |
| `world/spawn_100_entities` | 11.9 µs | 14 µs | 1.18 |
| `world/despawn_with_components` | 19 µs | 12 µs | 0.63 |
| `world/iterate_components` | 35.5 µs | 30.8 µs | 0.87 |
