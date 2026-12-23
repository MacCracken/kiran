# Benchmarks

Three-point tracking: **baseline** (first run) / **previous** / **latest**

| Point | Date | Commit |
|-------|------|--------|
| Baseline | 2026-03-23T08:26:15Z | `38d5f28` |
| Previous | 2026-12-23T08:55:50Z | `299839f` |
| Latest | 2026-12-23T09:47:19Z | `299839f-dirty` |

## biology/physiology

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `create` | — | 11.71 ns | 12.79 ns |
| `with_gait` | — | 18.43 ns | 26.33 ns |
| `insert_component` | — | 52.97 ns | 60.01 ns |

## biology/microbe

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `create` | — | 31.86 ns | 31.94 ns |
| `with_growth_rate` | — | 34.27 ns | 35.60 ns |

## biology/metabolic

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `create` | — | 9.67 ns | 9.65 ns |
| `is_energy_crisis` | — | 909.70 ps | 911.90 ps |
| `is_anaerobic` | — | 1.09 ns | 922.20 ps |

## biology/plant

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `seed` | — | 31.91 ns | 35.11 ns |
| `mature` | — | 32.55 ns | 32.12 ns |
| `total_mass` | — | 1.01 ns | 856.00 ps |

## dynamics/em_field

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `create` | — | 16.82 ns | 16.64 ns |
| `create_electric_only` | — | 17.03 ns | 16.50 ns |
| `insert_component` | — | 65.53 ns | 68.88 ns |

## dynamics/material

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `create_steel` | — | 15.97 ns | 18.99 ns |
| `create_aluminum` | — | 13.77 ns | 14.26 ns |
| `is_yielded` | — | 1.96 ns | 1.02 ns |

## dynamics/thermal

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `create` | — | 13.35 ns | 15.91 ns |
| `apply_heat` | — | 7.16 ns | 11.69 ns |
| `with_phase` | — | 17.84 ns | 18.96 ns |

## dynamics/aero

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `create` | — | 20.09 ns | 19.03 ns |

## world

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `spawn_entity` | 4.95 ns | 8.63 ns | 8.99 ns |
| `spawn_despawn` | 5.29 ns | 15.75 ns | 17.31 ns |
| `insert_component` | 50.16 ns | 77.30 ns | 74.50 ns |
| `get_component` | 33.32 ns | 33.14 ns | 35.01 ns |
| `has_component` | — | 27.04 ns | 30.43 ns |
| `remove_component` | — | 109.71 ns | 117.15 ns |
| `entity_count` | — | 966.70 ps | 831.90 ps |
| `spawn_100_entities` | 11.30 µs | 14.57 µs | 11.91 µs |
| `despawn_with_components` | — | 12.01 µs | 19.00 µs |
| `iterate_components` | — | 42.34 µs | 35.53 µs |

## scene

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `load_10_entities` | 23.40 µs | 33.59 µs | 27.98 µs |
| `load_100_entities` | 229.36 µs | 258.37 µs | 251.18 µs |
| `spawn_10_entities` | 1.94 µs | 4.37 µs | 6.41 µs |
| `spawn_100_entities` | 22.35 µs | 65.25 µs | 63.67 µs |
| `scene_serialize` | — | 211.14 µs | 59.76 µs |

## input

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `process_key_event` | 56.08 ns | 165.00 ns | 138.07 ns |
| `query_key_state` | 27.38 ns | 78.36 ns | 61.22 ns |
| `clear_frame` | 1.95 ns | 15.27 ns | 18.10 ns |
| `process_10_keys` | — | 2.56 µs | 1.77 µs |
| `mouse_button_edge` | — | 293.66 ns | 308.17 ns |

## render

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `camera_view_projection` | 30.00 ns | 56.55 ns | 97.79 ns |
| `null_renderer_frame` | 10.30 ns | 16.96 ns | 19.05 ns |
| `orbit_controller_apply` | — | 3.53 ns | 2.30 ns |
| `fly_controller_move` | — | 52.73 ns | 9.54 ns |
| `follow_controller` | — | 5.23 ns | 5.25 ns |
| `aabb_is_visible_100` | — | — | 3.42 µs |
| `null_renderer_10_commands` | — | 124.31 ns | 120.31 ns |

## clock

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `tick` | 769.60 ps | 2.50 ns | 8.16 ns |
| `consume_fixed` | 1.75 ns | 4.95 ns | 8.88 ns |

## events

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `publish_100` | 4.17 µs | 11.00 µs | 9.29 µs |
| `publish_drain_100` | 4.39 µs | 11.97 µs | 12.92 µs |
| `multi_type_publish_drain` | — | 10.46 µs | 10.03 µs |

## game_loop

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `tick_10_entities` | — | 85.87 ns | 83.09 ns |

## scheduler

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `run_4_systems` | — | 26.10 ns | 16.99 ns |
| `run_10_systems` | — | 49.22 ns | 22.11 ns |

## hierarchy

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `spawn_10_with_children` | — | 9.57 µs | 9.29 µs |
| `propagate_1000_transforms` | — | — | 166.10 µs |

## resources

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `get_resource` | — | 30.84 ns | 20.88 ns |
| `get_resource_mut` | — | 53.03 ns | 15.71 ns |

## reload

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `diff_update_10` | — | 11.24 µs | 18.94 µs |

## script

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `send_100_messages` | — | 20.44 µs | 20.68 µs |
| `run_10_scripted_entities` | — | 77.17 µs | 67.55 µs |

## soorat

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `frame_empty` | — | 12.95 ns | 10.12 ns |
| `frame_10_sprites` | — | 211.16 ns | 167.51 ns |
| `frame_100_sprites` | — | 3.04 µs | 1.56 µs |

## net

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `build_snapshot_100` | — | 10.24 µs | 3.92 µs |
| `build_delta_100` | — | 4.96 µs | 2.27 µs |
| `apply_snapshot_100` | — | 4.07 µs | 2.22 µs |
| `snapshot_serde_100` | — | 45.85 µs | 46.88 µs |
| `net_state_messaging` | — | 7.54 µs | 7.24 µs |

## animation

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `tick_no_transition` | — | 8.91 ns | 9.16 ns |
| `tick_with_blend` | — | 11.06 ns | 6.67 ns |
| `evaluate_10_transitions` | — | 9.19 ns | 4.99 ns |

## navigation

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `grid_astar_20x20` | — | 4.40 µs | 2.05 µs |
| `grid_astar_50x50` | — | 10.66 µs | 5.10 µs |
| `flow_field_20x20` | — | 60.50 µs | 19.37 µs |
| `nav_agent_step` | — | 9.56 ns | 10.30 ns |

## asset

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `register_100_assets` | — | 1.17 ms | 6.62 ms |
| `lookup_by_path` | — | 100.59 ns | 105.79 ns |
| `preprocess_pipeline_steps_for` | — | 232.73 ns | 116.09 ns |

## scheduler_ordering

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `run_10_systems_ordered` | — | 33.88 ns | 37.69 ns |
| `run_50_systems_4_stages` | — | 151.33 ns | 161.51 ns |

## pool

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `acquire_release_100` | — | 831.09 ns | 725.80 ns |
| `arena_alloc_reset` | — | 631.09 ns | 676.77 ns |
| `simd_vec_apply_1000` | — | 1.04 µs | 1.01 µs |
| `simd_vec_add_assign_1000` | — | 250.50 ns | 166.46 ns |
| `soa3d_translate_1000` | — | 577.74 ns | 454.03 ns |
| `soa3d_add_velocities_1000` | — | 787.90 ns | 646.38 ns |

## archetype

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `insert_1000` | — | 386.39 µs | 539.72 µs |
| `query_1000` | — | 6.32 µs | 6.22 µs |
| `query2_1000` | — | 11.63 µs | 12.16 µs |
| `get_component` | — | 66.00 ns | 60.40 ns |

## job

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `scope_100_jobs` | — | 67.55 µs | 7.10 µs |
| `scope_1000_jobs` | — | 429.50 µs | 36.78 µs |

## physics

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `step_100_bodies` | — | — | 127.04 µs |

## personality

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `create` | — | 32.32 ns | 26.52 ns |
| `stimulate` | — | 6.39 ns | 5.36 ns |
| `decay` | — | 5.92 ns | 4.31 ns |
| `compose_prompt` | — | 659.87 ns | 640.59 ns |
| `process_stimuli_100` | — | 8.33 µs | 7.24 µs |
| `decay_all_100` | — | 7.23 µs | 5.45 µs |

## science/chemistry

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `chemical_body_create` | — | 37.49 ns | 32.44 ns |
| `chemical_body_builder` | — | 40.68 ns | 33.85 ns |
| `geological_body_create` | — | 25.41 ns | 22.83 ns |
| `radioactive_source_create` | — | 32.25 ns | 28.10 ns |

## science/astronomy

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `celestial_circular` | — | 32.76 ns | 32.79 ns |
| `celestial_elliptical` | — | 33.54 ns | 32.32 ns |
| `weather_standard` | — | 11.62 ns | 8.21 ns |
| `weather_builder` | — | 28.65 ns | 23.04 ns |

## science/lore

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `culture_profile_create` | — | 74.72 ns | 47.11 ns |
| `culture_profile_builder` | — | 147.56 ns | 60.66 ns |
| `stochastic_uniform` | — | 27.76 ns | 20.99 ns |
| `stochastic_normal` | — | 27.09 ns | 20.51 ns |

## voice

| Benchmark | Baseline | Previous | Latest |
|-----------|----------|----------|--------|
| `voice_source_create` | — | 25.00 ns | 26.28 ns |
| `voice_source_builder` | — | 28.24 ns | 24.08 ns |
| `creature_voice_create` | — | 27.13 ns | 24.64 ns |
| `creature_voice_builder` | — | 46.43 ns | 46.09 ns |
| `voice_insert_component` | — | 72.18 ns | 61.47 ns |

---

Generated by `./scripts/bench-history.sh`. Full history in `bench-history.csv`.
