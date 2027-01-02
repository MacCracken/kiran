# The ledger of the port

> Written by `scripts/ledger.py`, which says how it works. The gate checks it with `--check`. Every test, public item, bench, example and fuzz target of 1.1.0
> gets a counterpart, or a reason why not. Each is due when the plan ticks its phase.

| Phase | Tests | Public items | Benches | Examples | Fuzz targets |
|---|---:|---:|---:|---:|---:|
| 1.1, done |  | 2 of 2 |  |  |  |
| 2.1, done | 39 of 39 | 38 of 38 |  |  |  |
| 2.2, done | 27 of 27 | 30 of 30 |  |  |  |
| 2.3, done | 37 of 37 | 48 of 48 |  |  | 1 of 1 |
| 2.4, done | 7 of 7 | 6 of 6 |  |  |  |
| 3.1, done | 29 of 29 | 50 of 50 |  |  |  |
| 3.2, done | 13 of 13 | 6 of 6 |  |  |  |
| 4.1, done | 20 of 20 | 14 of 14 |  |  |  |
| 4.2, done | 34 of 34 | 18 of 18 |  |  | 1 of 1 |
| 4.3, done | 41 of 41 | 25 of 25 |  |  | 1 of 1 |
| 5.1, done | 33 of 33 | 46 of 46 |  |  | 1 of 1 |
| 5.2, done | 39 of 39 | 49 of 49 |  |  |  |
| 5.3, done | 22 of 22 | 32 of 32 |  |  |  |
| 5.4, done | 41 of 41 | 58 of 58 |  |  |  |
| 5.5, done | 25 of 25 |  |  |  |  |
| 6.1, done | 49 of 49 | 43 of 43 |  |  |  |
| 6.2, done | 2 of 2 |  |  |  |  |
| 6.3, done | 21 of 21 | 21 of 21 |  |  |  |
| 6.4, done | 12 of 12 | 8 of 8 |  |  |  |
| 7.1, done | 31 of 31 | 69 of 69 |  |  |  |
| 7.2, done | 22 of 22 | 40 of 40 |  |  |  |
| 7.3, done | 11 of 11 | 19 of 19 |  |  |  |
| 7.4, done | 5 of 5 | 9 of 9 |  |  |  |
| 8.1, done | 19 of 19 | 12 of 12 |  |  |  |
| 8.2, done | 2 of 2 | 21 of 21 |  |  |  |
| 9.1, done | 61 of 61 | 80 of 80 |  |  |  |
| 9.2, done | 33 of 33 | 27 of 27 |  |  |  |
| 9.3, done | 8 of 8 | 12 of 12 |  |  |  |
| 10.1, done | 15 of 15 | 25 of 25 |  |  |  |
| 10.2, done | 17 of 17 | 23 of 23 |  |  |  |
| 10.3, done | 21 of 21 | 42 of 42 |  |  |  |
| 10.4, done | 15 of 15 | 24 of 24 |  |  |  |
| 11.1, done |  |  | 119 of 119 | 8 of 8 |  |
| **All** | 751 of 751 | 897 of 897 | 119 of 119 | 8 of 8 | 4 of 4 |

## Not carried

- It tests a re-export of another library (D7). That library's own suite has it: `src/nav.rs`: `nav_grid_reexport`, `src/nav.rs`: `nav_mesh_reexport`, `src/nav.rs`: `steer_reexport`, `src/nav.rs`: `smooth_reexport`, `src/ai.rs`: `inference_request_reexport`, `src/fluids.rs`: `fluid_material_presets`, `tests/integration.rs`: `soorat_re_exports_complete`, `tests/integration.rs`: `draw_params_re_exported`, `src/acoustics.rs`: `coupled_rooms_decay`, `src/acoustics.rs`: `ir_generation_basic`, `src/acoustics.rs`: `bformat_encoding`, `src/acoustics.rs`: `speed_of_sound_standard`, `src/acoustics.rs`: `sabine_rt60_positive`, `src/acoustics.rs`: `diffraction_loss_negative`, `src/acoustics.rs`: `material_presets`
- It guards against tokio's refusal to start a runtime inside another. Cyrius has none: `src/script.rs`: `exec_works_on_a_runtime_thread`
- The stdlib's arena does this, and games call it (the maintainer, 2026-12-29); `tests/frame_memory.tcyr` holds it to 1.1.0's tests: `src/pool.rs`: `FrameArena`, `src/pool.rs`: `FrameArena::new`, `src/pool.rs`: `FrameArena::alloc_slice`, `src/pool.rs`: `FrameArena::reset`, `src/pool.rs`: `FrameArena::used`, `src/pool.rs`: `FrameArena::capacity`, `src/pool.rs`: `FrameArena::remaining`
- It asks for addresses that 64 divides. The stdlib's arena gives multiples of 8, which is enough for whatever kiran keeps in it: `src/pool.rs`: `arena_aligns_addresses`
- A `KiranTransform` says where an entity is, seen from the one that it hangs on; there is no second kind (the maintainer, 2026-12-29): `src/scene.rs`: `Position`
- Nothing in 1.1.0 makes JSON of it: these derives serve TOML, which `kiran_scene_load` and `kiran_scene_write` read and write, as they do CYML (ADR 010, ADR 011): `src/scene.rs`: `SceneDefinition::json`, `src/scene.rs`: `EntityDef::json`, `src/scene.rs`: `PhysicsDef::json`, `src/scene.rs`: `ColliderDef::json`, `src/scene.rs`: `SoundDef::json`, `src/scene.rs`: `PrefabDef::json`

## Tests

| File | Name | Phase | Ported by |
|---|---|---|---|
| `src/acoustics.rs` | `room_acoustics_shoebox` | 7.2 | `tests/acoustics/rooms.tcyr:28` |
| `src/acoustics.rs` | `room_acoustics_from_room` | 7.2 | `tests/acoustics/rooms.tcyr:28` |
| `src/acoustics.rs` | `room_acoustics_update_rt60` | 7.2 | `tests/acoustics/rooms.tcyr:28` |
| `src/acoustics.rs` | `room_acoustics_serde_roundtrip` | 7.2 | `tests/acoustics/rooms.tcyr:504` |
| `src/acoustics.rs` | `acoustic_source_default` | 7.2 | `tests/acoustics/rooms.tcyr:188` |
| `src/acoustics.rs` | `acoustic_source_omnidirectional` | 7.2 | `tests/acoustics/rooms.tcyr:188` |
| `src/acoustics.rs` | `acoustic_source_cardioid` | 7.2 | `tests/acoustics/rooms.tcyr:188` |
| `src/acoustics.rs` | `acoustic_source_builder` | 7.2 | `tests/acoustics/rooms.tcyr:189` |
| `src/acoustics.rs` | `acoustic_source_per_band_gains` | 7.2 | `tests/acoustics/rooms.tcyr:189` |
| `src/acoustics.rs` | `acoustic_portal_creation` | 7.2 | `tests/acoustics/rooms.tcyr:234` |
| `src/acoustics.rs` | `acoustic_portal_energy_transfer` | 7.2 | `tests/acoustics/rooms.tcyr:234` |
| `src/acoustics.rs` | `wall_transmission_presets` | 7.2 | `tests/acoustics/rooms.tcyr:281` |
| `src/acoustics.rs` | `wall_transmission_frequency_dependent` | 7.2 | `tests/acoustics/rooms.tcyr:281` |
| `src/acoustics.rs` | `acoustics_engine_creation` | 7.2 | `tests/acoustics/rooms.tcyr:312` |
| `src/acoustics.rs` | `acoustics_engine_from_room_acoustics` | 7.2 | `tests/acoustics/rooms.tcyr:312` |
| `src/acoustics.rs` | `acoustics_engine_unoccluded_query` | 7.2 | `tests/acoustics/rooms.tcyr:313` |
| `src/acoustics.rs` | `acoustics_engine_distance_attenuation` | 7.2 | `tests/acoustics/rooms.tcyr:313` |
| `src/acoustics.rs` | `acoustics_engine_doppler` | 7.2 | `tests/acoustics/rooms.tcyr:314` |
| `src/acoustics.rs` | `acoustics_engine_atmospheric_absorption` | 7.2 | `tests/acoustics/rooms.tcyr:314` |
| `src/acoustics.rs` | `reverb_processor_for_room` | 7.2 | `tests/acoustics/rooms.tcyr:457` |
| `src/acoustics.rs` | `reverb_processor_reset` | 7.2 | `tests/acoustics/rooms.tcyr:457` |
| `src/acoustics.rs` | `coupled_rooms_decay` | 7.2 | not carried |
| `src/acoustics.rs` | `ir_generation_basic` | 7.2 | not carried |
| `src/acoustics.rs` | `bformat_encoding` | 7.2 | not carried |
| `src/acoustics.rs` | `rebuild_engine_from_world` | 7.2 | `tests/acoustics/rooms.tcyr:596` |
| `src/acoustics.rs` | `speed_of_sound_standard` | 7.2 | not carried |
| `src/acoustics.rs` | `sabine_rt60_positive` | 7.2 | not carried |
| `src/acoustics.rs` | `diffraction_loss_negative` | 7.2 | not carried |
| `src/acoustics.rs` | `material_presets` | 7.2 | not carried |
| `src/ai.rs` | `default_config` | 9.3 | `tests/ai/daimon.tcyr:3` |
| `src/ai.rs` | `client_not_registered` | 9.3 | `tests/ai/daimon.tcyr:3` |
| `src/ai.rs` | `client_hoosh_accessible` | 9.3 | `tests/ai/daimon.tcyr:3` |
| `src/ai.rs` | `inference_request_reexport` | 9.3 | not carried |
| `src/ai.rs` | `config_serde_roundtrip` | 9.3 | `tests/ai/daimon.tcyr:3` |
| `src/ai.rs` | `register_stores_id` | 9.3 | `tests/ai/daimon.tcyr:4` |
| `src/ai.rs` | `register_reports_failures` | 9.3 | `tests/ai/daimon.tcyr:4` |
| `src/ai.rs` | `heartbeat_escapes_id_and_reports_rejection` | 9.3 | `tests/ai/daimon.tcyr:4` |
| `src/ai.rs` | `agent_id_cannot_leave_its_path` | 9.3 | `tests/ai/daimon.tcyr:5` |
| `src/animation.rs` | `anim_state_basic` | 5.3 | `tests/animation.tcyr:48` |
| `src/animation.rs` | `anim_state_tick_advances_time` | 5.3 | `tests/animation.tcyr:48` |
| `src/animation.rs` | `anim_state_transition` | 5.3 | `tests/animation.tcyr:105` |
| `src/animation.rs` | `anim_state_transition_completes` | 5.3 | `tests/animation.tcyr:105` |
| `src/animation.rs` | `anim_state_instant_transition` | 5.3 | `tests/animation.tcyr:105` |
| `src/animation.rs` | `anim_state_speed_multiplier` | 5.3 | `tests/animation.tcyr:49` |
| `src/animation.rs` | `anim_state_params` | 5.3 | `tests/animation.tcyr:77` |
| `src/animation.rs` | `anim_state_trigger_resets_after_transition` | 5.3 | `tests/animation.tcyr:106` |
| `src/animation.rs` | `anim_state_serde_roundtrip` | 5.3 | `tests/animation.tcyr:461` |
| `src/animation.rs` | `anim_node_once` | 5.3 | `tests/animation.tcyr:48` |
| `src/animation.rs` | `anim_state_no_nodes` | 5.3 | `tests/animation.tcyr:48` |
| `src/animation.rs` | `anim_state_chain_transitions` | 5.3 | `tests/animation.tcyr:106` |
| `src/animation.rs` | `transition_resets_its_own_trigger` | 5.3 | `tests/animation.tcyr:144` |
| `src/animation.rs` | `transition_to_missing_state_is_ignored` | 5.3 | `tests/animation.tcyr:144` |
| `src/animation.rs` | `bad_time_step_changes_nothing` | 5.3 | `tests/animation.tcyr:201` |
| `src/animation.rs` | `state_saved_without_trigger_field_loads` | 5.3 | `tests/animation.tcyr:502` |
| `src/animation.rs` | `doc 95` | 5.3 | `tests/animation.tcyr:49` |
| `src/archetype.rs` | `store_new` | 2.3 | `tests/archetypes.tcyr:120` |
| `src/archetype.rs` | `insert_and_get` | 2.3 | `tests/archetypes.tcyr:120` |
| `src/archetype.rs` | `same_archetype_grouped` | 2.3 | `tests/archetypes.tcyr:120` |
| `src/archetype.rs` | `different_archetypes` | 2.3 | `tests/archetypes.tcyr:120` |
| `src/archetype.rs` | `get_mut` | 2.3 | `tests/archetypes.tcyr:120` |
| `src/archetype.rs` | `remove_entity` | 2.3 | `tests/archetypes.tcyr:166` |
| `src/archetype.rs` | `remove_with_swap` | 2.3 | `tests/archetypes.tcyr:166` |
| `src/archetype.rs` | `query_single` | 2.3 | `tests/archetypes.tcyr:244` |
| `src/archetype.rs` | `query2_components` | 2.3 | `tests/archetypes.tcyr:244` |
| `src/archetype.rs` | `get_missing_component` | 2.3 | `tests/archetypes.tcyr:121` |
| `src/archetype.rs` | `get_missing_entity` | 2.3 | `tests/archetypes.tcyr:121` |
| `src/archetype.rs` | `remove_missing_entity` | 2.3 | `tests/archetypes.tcyr:166` |
| `src/archetype.rs` | `archetype_sizes` | 2.3 | `tests/archetypes.tcyr:121` |
| `src/archetype.rs` | `archetype_id_order_independent` | 2.3 | `tests/archetypes.tcyr:121` |
| `src/archetype.rs` | `store_as_world_resource` | 2.3 | `tests/archetypes.tcyr:378` |
| `src/archetype.rs` | `large_archetype_iteration` | 2.3 | `tests/archetypes.tcyr:350` |
| `src/archetype.rs` | `reinsert_replaces_entity` | 2.3 | `tests/archetypes.tcyr:198` |
| `src/archetype.rs` | `repeated_type_keeps_columns_aligned` | 2.3 | `tests/archetypes.tcyr:198` |
| `src/asset.rs` | `asset_handle_none` | 5.4 | `tests/assets.tcyr:83` |
| `src/asset.rs` | `asset_type_from_extension` | 5.4 | `tests/assets.tcyr:45` |
| `src/asset.rs` | `registry_register` | 5.4 | `tests/assets.tcyr:83` |
| `src/asset.rs` | `registry_register_auto` | 5.4 | `tests/assets.tcyr:83` |
| `src/asset.rs` | `registry_duplicate_returns_same_handle` | 5.4 | `tests/assets.tcyr:84` |
| `src/asset.rs` | `registry_handle_for` | 5.4 | `tests/assets.tcyr:85` |
| `src/asset.rs` | `registry_path_for` | 5.4 | `tests/assets.tcyr:85` |
| `src/asset.rs` | `registry_assets_of_type` | 5.4 | `tests/assets.tcyr:85` |
| `src/asset.rs` | `registry_poll_no_changes` | 5.4 | `tests/assets.tcyr:85` |
| `src/asset.rs` | `asset_handle_serde` | 5.4 | `tests/assets.tcyr:203` |
| `src/asset.rs` | `asset_type_serde` | 5.4 | `tests/assets.tcyr:203` |
| `src/asset.rs` | `async_loader_new` | 5.4 | `tests/loader.tcyr:33` |
| `src/asset.rs` | `async_loader_queue` | 5.4 | `tests/loader.tcyr:33` |
| `src/asset.rs` | `async_loader_poll_missing_file` | 5.4 | `tests/loader.tcyr:33` |
| `src/asset.rs` | `async_loader_poll_limit` | 5.4 | `tests/loader.tcyr:33` |
| `src/asset.rs` | `async_loader_drain_clears` | 5.4 | `tests/loader.tcyr:34` |
| `src/asset.rs` | `preprocess_pipeline_new` | 5.4 | `tests/preprocess.tcyr:42` |
| `src/asset.rs` | `preprocess_pipeline_add_steps` | 5.4 | `tests/preprocess.tcyr:42` |
| `src/asset.rs` | `preprocess_pipeline_steps_for` | 5.4 | `tests/preprocess.tcyr:42` |
| `src/asset.rs` | `preprocess_pipeline_process` | 5.4 | `tests/preprocess.tcyr:76` |
| `src/asset.rs` | `preprocess_pipeline_process_no_steps` | 5.4 | `tests/preprocess.tcyr:76` |
| `src/asset.rs` | `preprocess_pipeline_serde` | 5.4 | `tests/preprocess.tcyr:105` |
| `src/asset.rs` | `load_status_variants` | 5.4 | `tests/loader.tcyr:34` |
| `src/asset.rs` | `registry_as_world_resource` | 5.4 | `tests/assets.tcyr:271` |
| `src/asset.rs` | `paths_outside_cwd_are_rejected` | 4.2 | `tests/files.tcyr:66` |
| `src/asset.rs` | `links_out_of_cwd_are_rejected` | 4.2 | `tests/files.tcyr:145` |
| `src/asset.rs` | `loader_keeps_order_and_checks_paths` | 5.4 | `tests/loader.tcyr:65` |
| `src/asset.rs` | `read_limit_is_exact` | 4.2 | `tests/files.tcyr:242` |
| `src/asset.rs` | `registry_updates_size_of_changed_file` | 5.4 | `tests/assets.tcyr:167` |
| `src/asset.rs` | `doc 176` | 5.4 | `tests/assets.tcyr:85` |
| `src/astronomy.rs` | `celestial_circular` | 10.4 | `tests/astronomy/astronomy.tcyr:8` |
| `src/astronomy.rs` | `celestial_elliptical` | 10.4 | `tests/astronomy/astronomy.tcyr:8` |
| `src/astronomy.rs` | `weather_standard` | 10.4 | `tests/astronomy/astronomy.tcyr:47` |
| `src/astronomy.rs` | `weather_builder` | 10.4 | `tests/astronomy/astronomy.tcyr:47` |
| `src/astronomy.rs` | `celestial_as_component` | 10.4 | `tests/astronomy/astronomy.tcyr:8` |
| `src/astronomy.rs` | `weather_as_component` | 10.4 | `tests/astronomy/astronomy.tcyr:47` |
| `src/astronomy.rs` | `doc 159` | 10.4 | `tests/astronomy/astronomy.tcyr:8` |
| `src/astronomy.rs` | `doc 260` | 10.4 | `tests/astronomy/astronomy.tcyr:47` |
| `src/audio.rs` | `sound_source_builder` | 7.1 | `tests/audio/sounds.tcyr:15` |
| `src/audio.rs` | `sound_source_non_spatial` | 7.1 | `tests/audio/sounds.tcyr:15` |
| `src/audio.rs` | `sound_source_default` | 7.1 | `tests/audio/sounds.tcyr:15` |
| `src/audio.rs` | `sound_trigger_collision` | 7.1 | `tests/audio/sounds.tcyr:180` |
| `src/audio.rs` | `sound_trigger_action` | 7.1 | `tests/audio/sounds.tcyr:180` |
| `src/audio.rs` | `audio_engine_defaults` | 7.1 | `tests/audio/mix.tcyr:80` |
| `src/audio.rs` | `audio_engine_set_listener` | 7.1 | `tests/audio/mix.tcyr:80` |
| `src/audio.rs` | `audio_engine_advance` | 7.1 | `tests/audio/mix.tcyr:80` |
| `src/audio.rs` | `spatial_gain_calculation` | 7.1 | `tests/audio/sounds.tcyr:90` |
| `src/audio.rs` | `spatial_pan_calculation` | 7.1 | `tests/audio/sounds.tcyr:90` |
| `src/audio.rs` | `sound_source_serde_roundtrip` | 7.1 | `tests/audio/sounds.tcyr:273` |
| `src/audio.rs` | `action_event_triggers_sound` | 7.1 | `tests/audio/sounds.tcyr:180` |
| `src/audio.rs` | `sound_source_as_component` | 7.1 | `tests/audio/sounds.tcyr:181` |
| `src/audio.rs` | `action_trigger_updates_source_path` | 7.1 | `tests/audio/sounds.tcyr:182` |
| `src/audio.rs` | `wrong_action_does_not_trigger` | 7.1 | `tests/audio/sounds.tcyr:182` |
| `src/audio.rs` | `audio_listener_component` | 7.1 | `tests/audio/sounds.tcyr:183` |
| `src/audio.rs` | `sound_trigger_serde_roundtrip` | 7.1 | `tests/audio/sounds.tcyr:273` |
| `src/audio.rs` | `spatial_gain_negative_distance` | 7.1 | `tests/audio/sounds.tcyr:90` |
| `src/audio.rs` | `mix_bus_defaults` | 7.1 | `tests/audio/sounds.tcyr:110` |
| `src/audio.rs` | `mix_bus_set_get` | 7.1 | `tests/audio/sounds.tcyr:110` |
| `src/audio.rs` | `mix_bus_effective_volume` | 7.1 | `tests/audio/sounds.tcyr:110` |
| `src/audio.rs` | `mix_bus_mute` | 7.1 | `tests/audio/sounds.tcyr:110` |
| `src/audio.rs` | `mix_bus_clamp` | 7.1 | `tests/audio/sounds.tcyr:110` |
| `src/audio.rs` | `mix_bus_serde` | 7.1 | `tests/audio/sounds.tcyr:273` |
| `src/audio.rs` | `fade_out_reaches_silence_and_stops` | 7.1 | `tests/audio/sounds.tcyr:40` |
| `src/audio.rs` | `fade_accepts_odd_durations` | 7.1 | `tests/audio/sounds.tcyr:40` |
| `src/audio.rs` | `loaded_sound_source_is_audible` | 7.1 | `tests/audio/sounds.tcyr:274` |
| `src/audio.rs` | `trigger_restores_faded_source` | 7.1 | `tests/audio/sounds.tcyr:182` |
| `src/audio.rs` | `nan_volume_and_distance` | 7.1 | `tests/audio/sounds.tcyr:91` |
| `src/audio.rs` | `play_restarts_after_fade_out` | 7.1 | `tests/audio/sounds.tcyr:40` |
| `src/biology.rs` | `physiology_builder` | 10.3 | `tests/biology/biology.tcyr:8` |
| `src/biology.rs` | `microbe_builder` | 10.3 | `tests/biology/biology.tcyr:33` |
| `src/biology.rs` | `metabolic_homeostasis` | 10.3 | `tests/biology/biology.tcyr:64` |
| `src/biology.rs` | `metabolic_crisis` | 10.3 | `tests/biology/biology.tcyr:64` |
| `src/biology.rs` | `plant_seed` | 10.3 | `tests/biology/biology.tcyr:83` |
| `src/biology.rs` | `plant_mature` | 10.3 | `tests/biology/biology.tcyr:83` |
| `src/biology.rs` | `physiology_as_component` | 10.3 | `tests/biology/biology.tcyr:8` |
| `src/biology.rs` | `microbe_as_component` | 10.3 | `tests/biology/biology.tcyr:33` |
| `src/biology.rs` | `plant_as_component` | 10.3 | `tests/biology/biology.tcyr:83` |
| `src/biology.rs` | `doc 186` | 10.3 | `tests/biology/biology.tcyr:8` |
| `src/biology.rs` | `doc 260` | 10.3 | `tests/biology/biology.tcyr:33` |
| `src/biology.rs` | `doc 316` | 10.3 | `tests/biology/biology.tcyr:64` |
| `src/biology.rs` | `doc 409` | 10.3 | `tests/biology/biology.tcyr:83` |
| `src/chemistry.rs` | `chemical_body_builder` | 10.3 | `tests/chemistry/chemistry.tcyr:9` |
| `src/chemistry.rs` | `geological_body_builder` | 10.3 | `tests/chemistry/chemistry.tcyr:31` |
| `src/chemistry.rs` | `radioactive_source` | 10.3 | `tests/chemistry/chemistry.tcyr:52` |
| `src/chemistry.rs` | `chemical_as_component` | 10.3 | `tests/chemistry/chemistry.tcyr:9` |
| `src/chemistry.rs` | `geological_as_component` | 10.3 | `tests/chemistry/chemistry.tcyr:31` |
| `src/chemistry.rs` | `doc 144` | 10.3 | `tests/chemistry/chemistry.tcyr:9` |
| `src/chemistry.rs` | `doc 202` | 10.3 | `tests/chemistry/chemistry.tcyr:31` |
| `src/chemistry.rs` | `doc 250` | 10.3 | `tests/chemistry/chemistry.tcyr:52` |
| `src/dynamics.rs` | `em_field_default` | 10.1 | `tests/dynamics/dynamics.tcyr:7` |
| `src/dynamics.rs` | `em_field_electric_only` | 10.1 | `tests/dynamics/dynamics.tcyr:7` |
| `src/dynamics.rs` | `material_body_steel` | 10.1 | `tests/dynamics/dynamics.tcyr:21` |
| `src/dynamics.rs` | `material_body_yield` | 10.1 | `tests/dynamics/dynamics.tcyr:21` |
| `src/dynamics.rs` | `thermal_body_stays_physical` | 10.1 | `tests/dynamics/dynamics.tcyr:40` |
| `src/dynamics.rs` | `thermal_body_heat` | 10.1 | `tests/dynamics/dynamics.tcyr:40` |
| `src/dynamics.rs` | `thermal_body_phase` | 10.1 | `tests/dynamics/dynamics.tcyr:40` |
| `src/dynamics.rs` | `aero_surface_builder` | 10.1 | `tests/dynamics/dynamics.tcyr:117` |
| `src/dynamics.rs` | `em_field_as_component` | 10.1 | `tests/dynamics/dynamics.tcyr:129` |
| `src/dynamics.rs` | `material_body_as_component` | 10.1 | `tests/dynamics/dynamics.tcyr:129` |
| `src/dynamics.rs` | `thermal_body_as_component` | 10.1 | `tests/dynamics/dynamics.tcyr:129` |
| `src/dynamics.rs` | `doc 135` | 10.1 | `tests/dynamics/dynamics.tcyr:21` |
| `src/dynamics.rs` | `doc 223` | 10.1 | `tests/dynamics/dynamics.tcyr:40` |
| `src/dynamics.rs` | `doc 295` | 10.1 | `tests/dynamics/dynamics.tcyr:117` |
| `src/dynamics.rs` | `doc 373` | 10.1 | `tests/dynamics/dynamics.tcyr:129` |
| `src/fluids.rs` | `fluid_emitter_new` | 6.3 | `tests/fluids/fluids.tcyr:21` |
| `src/fluids.rs` | `fluid_emitter_builders` | 6.3 | `tests/fluids/fluids.tcyr:21` |
| `src/fluids.rs` | `fluid_emitter_particles_to_emit` | 6.3 | `tests/fluids/fluids.tcyr:40` |
| `src/fluids.rs` | `fluid_emitter_inactive` | 6.3 | `tests/fluids/fluids.tcyr:40` |
| `src/fluids.rs` | `fluid_emitter_accumulates` | 6.3 | `tests/fluids/fluids.tcyr:40` |
| `src/fluids.rs` | `fluid_body_new` | 6.3 | `tests/fluids/fluids.tcyr:87` |
| `src/fluids.rs` | `fluid_body_buoyancy` | 6.3 | `tests/fluids/fluids.tcyr:87` |
| `src/fluids.rs` | `fluid_body_partial_submersion` | 6.3 | `tests/fluids/fluids.tcyr:87` |
| `src/fluids.rs` | `fluid_simulation_new` | 6.3 | `tests/fluids/fluids.tcyr:152` |
| `src/fluids.rs` | `fluid_simulation_add_particle` | 6.3 | `tests/fluids/fluids.tcyr:152` |
| `src/fluids.rs` | `fluid_simulation_step` | 6.3 | `tests/fluids/fluids.tcyr:152` |
| `src/fluids.rs` | `fluid_simulation_inactive` | 6.3 | `tests/fluids/fluids.tcyr:153` |
| `src/fluids.rs` | `fluid_simulation_clear` | 6.3 | `tests/fluids/fluids.tcyr:153` |
| `src/fluids.rs` | `fluid_emitter_as_component` | 6.3 | `tests/fluids/fluids.tcyr:185` |
| `src/fluids.rs` | `fluid_body_as_component` | 6.3 | `tests/fluids/fluids.tcyr:185` |
| `src/fluids.rs` | `fluid_simulation_as_resource` | 6.3 | `tests/fluids/fluids.tcyr:185` |
| `src/fluids.rs` | `step_fluid_system` | 6.3 | `tests/fluids/fluids.tcyr:186` |
| `src/fluids.rs` | `fluid_material_presets` | 6.3 | not carried |
| `src/fluids.rs` | `fluid_emitter_serde` | 6.3 | `tests/fluids/fluids.tcyr:108` |
| `src/fluids.rs` | `fluid_body_serde` | 6.3 | `tests/fluids/fluids.tcyr:108` |
| `src/fluids.rs` | `emitter_limits_and_survives_bad_input` | 6.3 | `tests/fluids/fluids.tcyr:41` |
| `src/fluids.rs` | `buoyancy_limits_submersion` | 6.3 | `tests/fluids/fluids.tcyr:87` |
| `src/gizmos.rs` | `gizmos_default` | 5.3 | `tests/gizmos.tcyr:24` |
| `src/gizmos.rs` | `gizmos_draw_shapes` | 5.3 | `tests/gizmos.tcyr:24` |
| `src/gizmos.rs` | `gizmos_clear` | 5.3 | `tests/gizmos.tcyr:24` |
| `src/gizmos.rs` | `gizmos_as_resource` | 5.3 | `tests/gizmos.tcyr:113` |
| `src/gizmos.rs` | `gizmo_commands_accessible` | 5.3 | `tests/gizmos.tcyr:24` |
| `src/gpu.rs` | `soorat_renderer_lifecycle` | 8.1 | `tests/rendering/soorat.tcyr:44` |
| `src/gpu.rs` | `soorat_renderer_clear_color` | 8.1 | `tests/rendering/soorat.tcyr:77` |
| `src/gpu.rs` | `soorat_renderer_sprites` | 8.1 | `tests/rendering/soorat.tcyr:93` |
| `src/gpu.rs` | `soorat_renderer_camera` | 8.1 | `tests/rendering/soorat.tcyr:130` |
| `src/gpu.rs` | `soorat_renderer_begin_without_init` | 8.1 | `tests/rendering/soorat.tcyr:63` |
| `src/gpu.rs` | `soorat_renderer_submit_outside_frame` | 8.1 | `tests/rendering/soorat.tcyr:63` |
| `src/gpu.rs` | `soorat_renderer_end_without_begin` | 8.1 | `tests/rendering/soorat.tcyr:64` |
| `src/gpu.rs` | `soorat_renderer_multiple_frames` | 8.1 | `tests/rendering/soorat.tcyr:44` |
| `src/gpu.rs` | `soorat_color_bridge` | 8.1 | `tests/rendering/soorat.tcyr:94` |
| `src/gpu.rs` | `soorat_sprite_bridge` | 8.1 | `tests/rendering/soorat.tcyr:93` |
| `src/gpu.rs` | `soorat_renderer_mesh_no_panic` | 8.1 | `tests/rendering/soorat.tcyr:144` |
| `src/gpu.rs` | `soorat_renderer_sprite_batch_clears_between_frames` | 8.1 | `tests/rendering/soorat.tcyr:93` |
| `src/gpu.rs` | `soorat_renderer_default_clear_color` | 8.1 | `tests/rendering/soorat.tcyr:77` |
| `src/gpu.rs` | `soorat_renderer_config` | 8.1 | `tests/rendering/soorat.tcyr:144` |
| `src/gpu.rs` | `soorat_renderer_shutdown_reinit` | 8.1 | `tests/rendering/soorat.tcyr:44` |
| `src/gpu.rs` | `soorat_renderer_camera_persists_across_frames` | 8.1 | `tests/rendering/soorat.tcyr:130` |
| `src/gpu.rs` | `exposure_scales_pixels` | 8.2 | `tests/images/tones.tcyr:44` |
| `src/gpu.rs` | `doc 152` | 8.2 | `tests/images/filters.tcyr:80` |
| `src/input.rs` | `key_press_release` | 5.1 | `tests/input.tcyr:49` |
| `src/input.rs` | `key_not_pressed` | 5.1 | `tests/input.tcyr:49` |
| `src/input.rs` | `mouse_moved` | 5.1 | `tests/input.tcyr:101` |
| `src/input.rs` | `mouse_button` | 5.1 | `tests/input.tcyr:123` |
| `src/input.rs` | `mouse_scroll` | 5.1 | `tests/input.tcyr:144` |
| `src/input.rs` | `clear_frame_resets_transient` | 5.1 | `tests/input.tcyr:50` |
| `src/input.rs` | `just_pressed_only_on_first_event` | 5.1 | `tests/input.tcyr:49` |
| `src/input.rs` | `multiple_keys` | 5.1 | `tests/input.tcyr:49` |
| `src/input.rs` | `default_mouse_position` | 5.1 | `tests/input.tcyr:101` |
| `src/input.rs` | `serde_input_event` | 5.1 | `tests/input.tcyr:292` |
| `src/input.rs` | `serde_mouse_event` | 5.1 | `tests/input.tcyr:292` |
| `src/input.rs` | `mouse_button_edge_triggers` | 5.1 | `tests/input.tcyr:123` |
| `src/input.rs` | `all_mouse_button_variants` | 5.1 | `tests/input.tcyr:123` |
| `src/input.rs` | `rapid_press_release_same_frame` | 5.1 | `tests/input.tcyr:50` |
| `src/input.rs` | `serde_all_event_variants` | 5.1 | `tests/input.tcyr:292` |
| `src/input.rs` | `mouse_delta` | 5.1 | `tests/input.tcyr:101` |
| `src/input.rs` | `mouse_delta_accumulates` | 5.1 | `tests/input.tcyr:101` |
| `src/input.rs` | `gamepad_button_press_release` | 5.1 | `tests/input.tcyr:160` |
| `src/input.rs` | `gamepad_axis` | 5.1 | `tests/input.tcyr:160` |
| `src/input.rs` | `gamepad_clear_frame` | 5.1 | `tests/input.tcyr:160` |
| `src/input.rs` | `action_map_bind_and_check` | 5.1 | `tests/actions.tcyr:37` |
| `src/input.rs` | `action_map_just_pressed` | 5.1 | `tests/actions.tcyr:37` |
| `src/input.rs` | `action_map_gamepad_axis` | 5.1 | `tests/actions.tcyr:61` |
| `src/input.rs` | `action_map_key_as_axis` | 5.1 | `tests/actions.tcyr:38` |
| `src/input.rs` | `action_map_unknown_action` | 5.1 | `tests/actions.tcyr:37` |
| `src/input.rs` | `action_map_serde` | 5.1 | `tests/actions.tcyr:152` |
| `src/input.rs` | `gamepad_button_serde` | 5.1 | `tests/input.tcyr:293` |
| `src/input.rs` | `gamepad_event_serde` | 5.1 | `tests/input.tcyr:293` |
| `src/input.rs` | `action_axis_covers_all_buttons` | 5.1 | `tests/actions.tcyr:39` |
| `src/input.rs` | `axis_binding_is_just_pressed_once` | 5.1 | `tests/actions.tcyr:61` |
| `src/input.rs` | `bad_values_do_not_stick` | 5.1 | `tests/input.tcyr:262` |
| `src/input.rs` | `touch_ends_wherever_it_was` | 5.1 | `tests/input.tcyr:187` |
| `src/input.rs` | `doc 527` | 5.1 | `tests/input.tcyr:51` |
| `src/job.rs` | `pool_creates_workers` | 3.2 | `tests/jobs.tcyr:36` |
| `src/job.rs` | `pool_auto` | 3.2 | `tests/jobs.tcyr:36` |
| `src/job.rs` | `pool_submit_runs` | 3.2 | `tests/jobs.tcyr:36` |
| `src/job.rs` | `pool_scope_waits` | 3.2 | `tests/jobs.tcyr:64` |
| `src/job.rs` | `pool_scope_empty` | 3.2 | `tests/jobs.tcyr:64` |
| `src/job.rs` | `pool_scope_single_job` | 3.2 | `tests/jobs.tcyr:64` |
| `src/job.rs` | `pool_many_jobs` | 3.2 | `tests/jobs.tcyr:64` |
| `src/job.rs` | `panicking_job_keeps_worker_alive` | 3.2 | `tests/jobs.tcyr:311` |
| `src/job.rs` | `scope_panic_reaches_caller_after_all_jobs` | 3.2 | `tests/jobs.tcyr:311` |
| `src/job.rs` | `nested_scope_finishes` | 3.2 | `tests/jobs.tcyr:380` |
| `src/job.rs` | `pool_dropped_by_its_own_job` | 3.2 | `tests/jobs.tcyr:380` |
| `src/job.rs` | `pool_drop_cleans_up` | 3.2 | `tests/jobs.tcyr:36` |
| `src/job.rs` | `pool_as_world_resource` | 3.2 | `tests/jobs.tcyr:425` |
| `src/lore.rs` | `culture_profile_builder` | 10.4 | `tests/lore/lore.tcyr:8` |
| `src/lore.rs` | `stochastic_uniform` | 10.4 | `tests/lore/lore.tcyr:47` |
| `src/lore.rs` | `stochastic_normal` | 10.4 | `tests/lore/lore.tcyr:47` |
| `src/lore.rs` | `culture_as_component` | 10.4 | `tests/lore/lore.tcyr:8` |
| `src/lore.rs` | `stochastic_as_component` | 10.4 | `tests/lore/lore.tcyr:47` |
| `src/lore.rs` | `doc 138` | 10.4 | `tests/lore/lore.tcyr:8` |
| `src/lore.rs` | `doc 203` | 10.4 | `tests/lore/lore.tcyr:47` |
| `src/media.rs` | `media_source_builder` | 7.4 | `tests/media/media.tcyr:6` |
| `src/media.rs` | `media_source_default_state` | 7.4 | `tests/media/media.tcyr:6` |
| `src/media.rs` | `media_source_volume_clamp` | 7.4 | `tests/media/media.tcyr:27` |
| `src/media.rs` | `media_source_as_component` | 7.4 | `tests/media/media.tcyr:39` |
| `src/media.rs` | `doc 78` | 7.4 | `tests/media/media.tcyr:6` |
| `src/nav.rs` | `nav_agent_new` | 6.4 | `tests/nav/nav.tcyr:35` |
| `src/nav.rs` | `nav_agent_set_path` | 6.4 | `tests/nav/nav.tcyr:35` |
| `src/nav.rs` | `nav_agent_stop` | 6.4 | `tests/nav/nav.tcyr:35` |
| `src/nav.rs` | `nav_agent_step_toward_target` | 6.4 | `tests/nav/nav.tcyr:62` |
| `src/nav.rs` | `nav_agent_reaches_waypoint` | 6.4 | `tests/nav/nav.tcyr:62` |
| `src/nav.rs` | `nav_agent_arrives_at_destination` | 6.4 | `tests/nav/nav.tcyr:62` |
| `src/nav.rs` | `nav_agent_empty_path` | 6.4 | `tests/nav/nav.tcyr:35` |
| `src/nav.rs` | `nav_agent_as_component` | 6.4 | `tests/nav/nav.tcyr:164` |
| `src/nav.rs` | `request_grid_path_works` | 6.4 | `tests/nav/nav.tcyr:164` |
| `src/nav.rs` | `request_grid_path_blocked` | 6.4 | `tests/nav/nav.tcyr:164` |
| `src/nav.rs` | `nav_grid_reexport` | 6.4 | not carried |
| `src/nav.rs` | `nav_mesh_reexport` | 6.4 | not carried |
| `src/nav.rs` | `steer_reexport` | 6.4 | not carried |
| `src/nav.rs` | `smooth_reexport` | 6.4 | not carried |
| `src/nav.rs` | `nav_agent_with_zero_radius_arrives` | 6.4 | `tests/nav/nav.tcyr:63` |
| `src/nav.rs` | `nav_agent_keeps_path_on_nan_position` | 6.4 | `tests/nav/nav.tcyr:63` |
| `src/net.rs` | `net_state_server` | 9.1 | `tests/net/messages.tcyr:3` |
| `src/net.rs` | `net_state_client` | 9.1 | `tests/net/messages.tcyr:3` |
| `src/net.rs` | `net_state_peers` | 9.1 | `tests/net/messages.tcyr:3` |
| `src/net.rs` | `net_state_messaging` | 9.1 | `tests/net/messages.tcyr:3` |
| `src/net.rs` | `net_state_inbox` | 9.1 | `tests/net/messages.tcyr:3` |
| `src/net.rs` | `net_state_tick` | 9.1 | `tests/net/messages.tcyr:4` |
| `src/net.rs` | `build_snapshot_basic` | 9.1 | `tests/net/sync.tcyr:2` |
| `src/net.rs` | `build_delta_detects_changes` | 9.1 | `tests/net/sync.tcyr:2` |
| `src/net.rs` | `build_delta_new_entity` | 9.1 | `tests/net/sync.tcyr:2` |
| `src/net.rs` | `apply_snapshot_updates_positions` | 9.1 | `tests/net/sync.tcyr:3` |
| `src/net.rs` | `apply_delta_updates_only_changed` | 9.1 | `tests/net/sync.tcyr:3` |
| `src/net.rs` | `snapshot_serde_roundtrip` | 9.1 | `tests/net/messages.tcyr:5` |
| `src/net.rs` | `net_message_serde` | 9.1 | `tests/net/messages.tcyr:5` |
| `src/net.rs` | `net_owner_component` | 9.1 | `tests/net/messages.tcyr:6` |
| `src/net.rs` | `replicated_component` | 9.1 | `tests/net/messages.tcyr:6` |
| `src/net.rs` | `relay_accessible` | 9.1 | `tests/net/messages.tcyr:4` |
| `src/net.rs` | `net_role_default` | 9.1 | `tests/net/messages.tcyr:4` |
| `src/net.rs` | `empty_delta_no_changes` | 9.1 | `tests/net/sync.tcyr:3` |
| `src/net.rs` | `delta_with_removed_entity` | 9.1 | `tests/net/sync.tcyr:4` |
| `src/net.rs` | `apply_snapshot_missing_entity_no_panic` | 9.1 | `tests/net/sync.tcyr:4` |
| `src/net.rs` | `large_snapshot_1000` | 9.1 | `tests/net/sync.tcyr:4` |
| `src/net.rs` | `net_state_as_world_resource` | 9.1 | `tests/net/messages.tcyr:4` |
| `src/net.rs` | `entity_state_partial_eq` | 9.1 | `tests/net/sync.tcyr:5` |
| `src/net.rs` | `input_message_serde` | 9.1 | `tests/net/messages.tcyr:5` |
| `src/net.rs` | `delta_serde_roundtrip` | 9.1 | `tests/net/messages.tcyr:5` |
| `src/net.rs` | `broadcast_via_relay` | 9.1 | `tests/net/messages.tcyr:4` |
| `src/net.rs` | `full_snapshot_delta_apply_cycle` | 9.1 | `tests/net/sync.tcyr:5` |
| `src/net.rs` | `build_delta_large_hashmap_path` | 9.1 | `tests/net/sync.tcyr:5` |
| `src/net.rs` | `interpolation_basic` | 9.1 | `tests/net/sync.tcyr:6` |
| `src/net.rs` | `interpolation_clamps` | 9.1 | `tests/net/sync.tcyr:6` |
| `src/net.rs` | `interpolation_retarget` | 9.1 | `tests/net/sync.tcyr:6` |
| `src/net.rs` | `prediction_buffer_record_and_lookup` | 9.1 | `tests/net/sync.tcyr:7` |
| `src/net.rs` | `prediction_buffer_overflow` | 9.1 | `tests/net/sync.tcyr:7` |
| `src/net.rs` | `prediction_check_within_threshold` | 9.1 | `tests/net/sync.tcyr:7` |
| `src/net.rs` | `prediction_discard_old` | 9.1 | `tests/net/sync.tcyr:8` |
| `src/net.rs` | `serialize_replicate_component` | 9.1 | `tests/net/messages.tcyr:6` |
| `src/net.rs` | `step_interpolation_updates_position` | 9.1 | `tests/net/sync.tcyr:8` |
| `src/net.rs` | `prediction_buffer_as_component` | 9.1 | `tests/net/sync.tcyr:8` |
| `src/net.rs` | `reliable_channel_send_unreliable` | 9.1 | `tests/net/sync.tcyr:9` |
| `src/net.rs` | `reliable_channel_send_reliable` | 9.1 | `tests/net/sync.tcyr:9` |
| `src/net.rs` | `reliable_channel_ack` | 9.1 | `tests/net/sync.tcyr:9` |
| `src/net.rs` | `reliable_channel_dedup` | 9.1 | `tests/net/sync.tcyr:10` |
| `src/net.rs` | `reliable_channel_retransmit` | 9.1 | `tests/net/sync.tcyr:10` |
| `src/net.rs` | `interest_area_contains` | 9.1 | `tests/net/sync.tcyr:10` |
| `src/net.rs` | `interest_area_boundary` | 9.1 | `tests/net/sync.tcyr:10` |
| `src/net.rs` | `build_snapshot_filtered_test` | 9.1 | `tests/net/sync.tcyr:11` |
| `src/net.rs` | `build_snapshot_filtered_all_in_range` | 9.1 | `tests/net/sync.tcyr:11` |
| `src/net.rs` | `reliability_serde` | 9.1 | `tests/net/messages.tcyr:6` |
| `src/net.rs` | `tagged_message_serde` | 9.1 | `tests/net/sync.tcyr:11` |
| `src/net.rs` | `dedup_survives_forged_sequence` | 9.1 | `tests/net/sync.tcyr:12` |
| `src/net.rs` | `trimmed_sequences_stay_received` | 9.1 | `tests/net/sync.tcyr:12` |
| `src/net.rs` | `retransmits_in_send_order` | 9.1 | `tests/net/sync.tcyr:12` |
| `src/net.rs` | `non_finite_positions_are_not_applied` | 9.1 | `tests/net/sync.tcyr:13` |
| `src/net.rs` | `inbox_is_limited_by_size` | 9.1 | `tests/net/messages.tcyr:7` |
| `src/net.rs` | `delta_reports_owner_change` | 9.1 | `tests/net/sync.tcyr:13` |
| `src/net.rs` | `interpolation_starts_at_the_entity` | 9.1 | `tests/net/sync.tcyr:13` |
| `src/net.rs` | `prediction_uses_latest_record_and_reports_bad_ones` | 9.1 | `tests/net/sync.tcyr:14` |
| `src/net.rs` | `clock_sync_ignores_bad_samples` | 9.1 | `tests/net/sync.tcyr:14` |
| `src/net.rs` | `negative_interest_radius_contains_nothing` | 9.1 | `tests/net/sync.tcyr:15` |
| `src/net.rs` | `broken_position_does_not_stop_replication` | 9.1 | `tests/net/sync.tcyr:15` |
| `src/net.rs` | `dropped_states_do_not_hide_memory` | 9.1 | `tests/net/messages.tcyr:7` |
| `src/personality.rs` | `personality_new` | 10.2 | `tests/behavior/behavior.tcyr:41` |
| `src/personality.rs` | `personality_set_trait` | 10.2 | `tests/behavior/behavior.tcyr:41` |
| `src/personality.rs` | `personality_stimulate` | 10.2 | `tests/behavior/behavior.tcyr:61` |
| `src/personality.rs` | `personality_decay` | 10.2 | `tests/behavior/behavior.tcyr:61` |
| `src/personality.rs` | `personality_compose_prompt` | 10.2 | `tests/behavior/behavior.tcyr:123` |
| `src/personality.rs` | `personality_as_component` | 10.2 | `tests/behavior/behavior.tcyr:170` |
| `src/personality.rs` | `mood_stimulus_system` | 10.2 | `tests/behavior/behavior.tcyr:170` |
| `src/personality.rs` | `mood_stimulus_inactive_npc` | 10.2 | `tests/behavior/behavior.tcyr:170` |
| `src/personality.rs` | `decay_all_moods_system` | 10.2 | `tests/behavior/behavior.tcyr:171` |
| `src/personality.rs` | `multiple_stimuli_accumulate` | 10.2 | `tests/behavior/behavior.tcyr:171` |
| `src/personality.rs` | `compose_prompt_empty_profile` | 10.2 | `tests/behavior/behavior.tcyr:123` |
| `src/personality.rs` | `query_personality_entities` | 10.2 | `tests/behavior/behavior.tcyr:171` |
| `src/personality.rs` | `personality_multiple_traits` | 10.2 | `tests/behavior/behavior.tcyr:41` |
| `src/personality.rs` | `stimulate_clamps_intensity` | 10.2 | `tests/behavior/behavior.tcyr:61` |
| `src/personality.rs` | `mood_blend_multiple_emotions` | 10.2 | `tests/behavior/behavior.tcyr:62` |
| `src/personality.rs` | `doc 239` | 10.2 | `tests/behavior/cognition.tcyr:7` |
| `src/personality.rs` | `doc 346` | 10.2 | `tests/creatures/creatures.tcyr:35` |
| `src/physics.rs` | `create_physics_engine` | 6.1 | `tests/physics/bodies.cyr:161` |
| `src/physics.rs` | `register_entity` | 6.1 | `tests/physics/bodies.cyr:161` |
| `src/physics.rs` | `unregister_entity` | 6.1 | `tests/physics/bodies.cyr:161` |
| `src/physics.rs` | `physics_step_updates_position` | 6.1 | `tests/physics/steps.cyr:116` |
| `src/physics.rs` | `component_builders` | 6.1 | `tests/physics/bodies.cyr:36` |
| `src/physics.rs` | `apply_force_to_entity` | 6.1 | `tests/physics/bodies.cyr:272` |
| `src/physics.rs` | `entity_count` | 6.1 | `tests/physics/bodies.cyr:162` |
| `src/physics.rs` | `debug_shapes_basic` | 6.1 | `tests/physics/outlines.tcyr:39` |
| `src/physics.rs` | `debug_shapes_multiple_types` | 6.1 | `tests/physics/outlines.tcyr:39` |
| `src/physics.rs` | `collider_with_layer_mask` | 6.1 | `tests/physics/bodies.cyr:36` |
| `src/physics.rs` | `collider_with_mass_builder` | 6.1 | `tests/physics/bodies.cyr:36` |
| `src/physics.rs` | `debug_shapes_capsule` | 6.1 | `tests/physics/outlines.tcyr:39` |
| `src/physics.rs` | `debug_shapes_empty_engine` | 6.1 | `tests/physics/outlines.tcyr:125` |
| `src/physics.rs` | `debug_shapes_no_collider_component` | 6.1 | `tests/physics/outlines.tcyr:125` |
| `src/physics.rs` | `raycast_miss` | 6.1 | `tests/physics/bodies.cyr:300` |
| `src/physics.rs` | `raycast_hit` | 6.1 | `tests/physics/bodies.cyr:300` |
| `src/physics.rs` | `spawn_particle_basic` | 6.1 | `tests/physics/bodies.cyr:272` |
| `src/physics.rs` | `physics_step_updates_velocity` | 6.1 | `tests/physics/steps.cyr:116` |
| `src/physics.rs` | `apply_force_to_nonexistent_entity` | 6.1 | `tests/physics/bodies.cyr:272` |
| `src/physics.rs` | `unregister_nonexistent_entity` | 6.1 | `tests/physics/bodies.cyr:163` |
| `src/physics.rs` | `lookup_unregistered_entity` | 6.1 | `tests/physics/bodies.cyr:163` |
| `src/physics.rs` | `register_twice_replaces_body` | 6.1 | `tests/physics/bodies.cyr:162` |
| `src/physics.rs` | `despawned_entity_loses_its_body` | 6.1 | `tests/physics/steps.cyr:288` |
| `src/physics.rs` | `velocity_component_moves_body` | 6.1 | `tests/physics/steps.cyr:195` |
| `src/physics.rs` | `position_component_moves_kinematic_body` | 6.1 | `tests/physics/steps.cyr:195` |
| `src/physics.rs` | `non_finite_component_does_not_reach_engine` | 6.1 | `tests/physics/steps.cyr:196` |
| `src/physics.rs` | `debug_shape_includes_collider_offset` | 6.1 | `tests/physics/outlines.tcyr:92` |
| `src/physics.rs` | `static_body_does_not_fall` | 6.1 | `tests/physics/steps.cyr:116` |
| `src/physics.rs` | `physics_step_no_engine_resource` | 6.1 | `tests/physics/steps.cyr:117` |
| `src/physics.rs` | `register_multiple_body_types` | 6.1 | `tests/physics/bodies.cyr:163` |
| `src/physics.rs` | `collider_segment` | 6.1 | `tests/physics/bodies.cyr:92` |
| `src/physics.rs` | `collider_convex_hull` | 6.1 | `tests/physics/bodies.cyr:92` |
| `src/physics.rs` | `register_entity_3d_position` | 6.2 | `tests/physics_3d/bodies.tcyr:26` |
| `src/physics.rs` | `physics_step_3d_gravity` | 6.2 | `tests/physics_3d/steps.tcyr:27` |
| `src/physics.rs` | `debug_shapes_segment` | 6.1 | `tests/physics/outlines.tcyr:39` |
| `src/physics.rs` | `moving_a_body_keeps_impulses` | 6.1 | `tests/physics/steps.cyr:242` |
| `src/physics.rs` | `added_components_are_filled_in` | 6.1 | `tests/physics/steps.cyr:265` |
| `src/physics.rs` | `sleeping_body_falls_when_platform_leaves` | 6.1 | `tests/physics/steps.cyr:316` |
| `src/physics.rs` | `despawned_platform_ends_contact_and_drops_load` | 6.1 | `tests/physics/steps.cyr:316` |
| `src/physics.rs` | `layer_in_unused_dimension_does_not_wake` | 6.1 | `tests/physics/steps.tcyr:22` |
| `src/physics.rs` | `moving_platform_pushes_sleeping_body` | 6.1 | `tests/physics/steps.cyr:396` |
| `src/physics.rs` | `contacts_end_once` | 6.1 | `tests/physics/steps.cyr:411` |
| `src/physics.rs` | `removing_both_partners_ends_contact_once` | 6.1 | `tests/physics/steps.cyr:317` |
| `src/pool.rs` | `pool_acquire_release` | 3.1 | `tests/pool.tcyr:52` |
| `src/pool.rs` | `pool_reuses_objects` | 3.1 | `tests/pool.tcyr:52` |
| `src/pool.rs` | `pool_with_capacity` | 3.1 | `tests/pool.tcyr:52` |
| `src/pool.rs` | `pool_warm` | 3.1 | `tests/pool.tcyr:52` |
| `src/pool.rs` | `pool_shrink` | 3.1 | `tests/pool.tcyr:52` |
| `src/pool.rs` | `pool_peak_tracking` | 3.1 | `tests/pool.tcyr:53` |
| `src/pool.rs` | `arena_alloc_and_reset` | 3.1 | `tests/frame_memory.tcyr:17` |
| `src/pool.rs` | `arena_alloc_multiple` | 3.1 | `tests/frame_memory.tcyr:17` |
| `src/pool.rs` | `arena_aligns_addresses` | 3.1 | not carried |
| `src/pool.rs` | `arena_rejects_overflowing_sizes` | 3.1 | `tests/frame_memory.tcyr:18` |
| `src/pool.rs` | `arena_overflow` | 3.1 | `tests/frame_memory.tcyr:17` |
| `src/pool.rs` | `arena_remaining` | 3.1 | `tests/frame_memory.tcyr:17` |
| `src/pool.rs` | `arena_reset_reuses_memory` | 3.1 | `tests/frame_memory.tcyr:18` |
| `src/pool.rs` | `simd_vec_basic` | 3.1 | `tests/floats.tcyr:22` |
| `src/pool.rs` | `simd_vec_apply` | 3.1 | `tests/floats.tcyr:55` |
| `src/pool.rs` | `simd_vec_add_assign` | 3.1 | `tests/floats.tcyr:55` |
| `src/pool.rs` | `simd_vec_scale` | 3.1 | `tests/floats.tcyr:55` |
| `src/pool.rs` | `simd_vec_dot` | 3.1 | `tests/floats.tcyr:107` |
| `src/pool.rs` | `simd_vec_sum` | 3.1 | `tests/floats.tcyr:107` |
| `src/pool.rs` | `simd_vec_set` | 3.1 | `tests/floats.tcyr:22` |
| `src/pool.rs` | `simd_vec_resize` | 3.1 | `tests/floats.tcyr:22` |
| `src/pool.rs` | `soa2d_basic` | 3.1 | `tests/floats.tcyr:153` |
| `src/pool.rs` | `soa2d_translate` | 3.1 | `tests/floats.tcyr:153` |
| `src/pool.rs` | `soa3d_basic` | 3.1 | `tests/floats.tcyr:177` |
| `src/pool.rs` | `soa3d_add_velocities` | 3.1 | `tests/floats.tcyr:177` |
| `src/pool.rs` | `soa3d_translate` | 3.1 | `tests/floats.tcyr:177` |
| `src/pool.rs` | `soa2d_scale` | 3.1 | `tests/floats.tcyr:153` |
| `src/pool.rs` | `pool_as_world_resource` | 3.1 | `tests/pool.tcyr:170` |
| `src/pool.rs` | `arena_as_world_resource` | 3.1 | `tests/frame_memory.tcyr:57` |
| `src/pool.rs` | `doc 208` | 3.1 | `tests/floats.tcyr:55` |
| `src/profiler.rs` | `profiler_default` | 5.4 | `tests/profiler.tcyr:31` |
| `src/profiler.rs` | `profiler_frame_lifecycle` | 5.4 | `tests/profiler.tcyr:47` |
| `src/profiler.rs` | `profiler_time_system` | 5.4 | `tests/profiler.tcyr:47` |
| `src/profiler.rs` | `profiler_average_fps` | 5.4 | `tests/profiler.tcyr:47` |
| `src/profiler.rs` | `profiler_slow_frame_detection` | 5.4 | `tests/profiler.tcyr:48` |
| `src/profiler.rs` | `profiler_no_slow_frames` | 5.4 | `tests/profiler.tcyr:48` |
| `src/profiler.rs` | `profiler_worst_frame` | 5.4 | `tests/profiler.tcyr:48` |
| `src/profiler.rs` | `profiler_system_averages` | 5.4 | `tests/profiler.tcyr:135` |
| `src/profiler.rs` | `profiler_history_wraps` | 5.4 | `tests/profiler.tcyr:71` |
| `src/profiler.rs` | `profiler_accepts_odd_settings` | 5.4 | `tests/profiler.tcyr:71` |
| `src/profiler.rs` | `end_without_begin_is_not_a_frame` | 5.4 | `tests/profiler.tcyr:31` |
| `src/profiler.rs` | `profiler_as_world_resource` | 5.4 | `tests/profiler.tcyr:257` |
| `src/profiler.rs` | `overlay_text_basic` | 5.4 | `tests/profiler.tcyr:194` |
| `src/profiler.rs` | `overlay_text_empty` | 5.4 | `tests/profiler.tcyr:31` |
| `src/reload.rs` | `file_watcher_basics` | 4.3 | `tests/watch.tcyr:38` |
| `src/reload.rs` | `file_watcher_poll_no_changes` | 4.3 | `tests/watch.tcyr:38` |
| `src/reload.rs` | `scene_reloader_new` | 4.3 | `tests/reload.tcyr:62` |
| `src/reload.rs` | `apply_scene_diff_updates_position` | 4.3 | `tests/scene_update.tcyr:107` |
| `src/reload.rs` | `apply_scene_diff_adds_entity` | 4.3 | `tests/scene_update.tcyr:107` |
| `src/reload.rs` | `apply_scene_diff_removes_entity` | 4.3 | `tests/scene_update.tcyr:107` |
| `src/reload.rs` | `apply_scene_diff_updates_components` | 4.3 | `tests/scene_update.tcyr:108` |
| `src/reload.rs` | `apply_scene_diff_preserves_entity_identity` | 4.3 | `tests/scene_update.tcyr:108` |
| `src/reload.rs` | `file_watcher_unwatch` | 4.3 | `tests/watch.tcyr:38` |
| `src/reload.rs` | `file_watcher_watch_real_file` | 4.3 | `tests/watch.tcyr:39` |
| `src/reload.rs` | `scene_reloader_load_nonexistent` | 4.3 | `tests/reload.tcyr:62` |
| `src/reload.rs` | `apply_scene_diff_no_op` | 4.3 | `tests/scene_update.tcyr:109` |
| `src/reload.rs` | `apply_scene_diff_empty_to_populated` | 4.3 | `tests/scene_update.tcyr:109` |
| `src/reload.rs` | `apply_scene_diff_populated_to_empty` | 4.3 | `tests/scene_update.tcyr:109` |
| `src/reload.rs` | `shader_reloader_new` | 4.3 | `tests/reload.tcyr:318` |
| `src/reload.rs` | `shader_reloader_watch_file` | 4.3 | `tests/reload.tcyr:318` |
| `src/reload.rs` | `shader_reloader_watch_nonexistent` | 4.3 | `tests/reload.tcyr:319` |
| `src/reload.rs` | `shader_reloader_poll_and_notify` | 4.3 | `tests/reload.tcyr:320` |
| `src/reload.rs` | `shader_changed_event` | 4.3 | `tests/reload.tcyr:320` |
| `src/reload.rs` | `shader_reloader_as_world_resource` | 4.3 | `tests/reload.tcyr:320` |
| `src/reload.rs` | `shader_reloader_watch_directory_empty` | 4.3 | `tests/reload.tcyr:321` |
| `src/reload.rs` | `shader_reloader_default` | 4.3 | `tests/reload.tcyr:318` |
| `src/reload.rs` | `diff_resolves_prefabs` | 4.3 | `tests/scene_update.tcyr:137` |
| `src/reload.rs` | `diff_covers_children_and_keeps_runtime_ones` | 4.3 | `tests/scene_update.tcyr:137` |
| `src/reload.rs` | `diff_matches_repeated_names_in_order` | 4.3 | `tests/scene_update.tcyr:138` |
| `src/reload.rs` | `diff_covers_physics_and_sound` | 6.1 | `tests/audio_bodies/heard.tcyr:132` |
| `src/reload.rs` | `watcher_sees_older_replacement` | 4.3 | `tests/watch.tcyr:56` |
| `src/reload.rs` | `reload_replaces_whole_scene` | 4.3 | `tests/reload.tcyr:62` |
| `src/reload.rs` | `failed_first_load_is_not_watched` | 4.3 | `tests/reload.tcyr:87` |
| `src/reload.rs` | `shader_changes_wait_for_event_bus` | 4.3 | `tests/reload.tcyr:321` |
| `src/reload.rs` | `diff_follows_entities_the_game_reparented` | 4.3 | `tests/scene_update.tcyr:176` |
| `src/reload.rs` | `diff_leaves_instanced_scenes_alone` | 4.3 | `tests/scene_update.tcyr:176` |
| `src/reload.rs` | `reload_keeps_what_the_game_attached` | 4.3 | `tests/reload.tcyr:97` |
| `src/reload.rs` | `reload_rejects_link_out_of_cwd` | 4.3 | `tests/reload.tcyr:230` |
| `src/reload.rs` | `diff_keeps_unchanged_bodies` | 6.1 | `tests/physics/scenes.tcyr:287` |
| `src/reload.rs` | `entities_below_a_despawned_one_are_replaced` | 4.3 | `tests/scene_update.tcyr:211` |
| `src/reload.rs` | `diff_accepts_repeated_and_nested_entries` | 4.3 | `tests/scene_update.tcyr:211` |
| `src/reload.rs` | `diff_keeps_unchanged_sounds` | 7.1 | `tests/audio/scenes.tcyr:68` |
| `src/render.rs` | `camera_default_matrices` | 5.2 | `tests/camera.tcyr:35` |
| `src/render.rs` | `camera_view_projection` | 5.2 | `tests/camera.tcyr:64` |
| `src/render.rs` | `null_renderer_lifecycle` | 5.2 | `tests/render.tcyr:82` |
| `src/render.rs` | `null_renderer_begin_without_init` | 5.2 | `tests/render.tcyr:82` |
| `src/render.rs` | `null_renderer_submit_outside_frame` | 5.2 | `tests/render.tcyr:82` |
| `src/render.rs` | `null_renderer_multiple_frames` | 5.2 | `tests/render.tcyr:83` |
| `src/render.rs` | `null_renderer_shutdown` | 5.2 | `tests/render.tcyr:83` |
| `src/render.rs` | `null_renderer_end_frame_without_begin` | 5.2 | `tests/render.tcyr:83` |
| `src/render.rs` | `render_config_serde_roundtrip` | 5.2 | `tests/render.tcyr:23` |
| `src/render.rs` | `render_config_default` | 5.2 | `tests/render.tcyr:23` |
| `src/render.rs` | `orbit_controller_apply` | 5.2 | `tests/controllers.tcyr:27` |
| `src/render.rs` | `orbit_controller_rotate` | 5.2 | `tests/controllers.tcyr:27` |
| `src/render.rs` | `orbit_controller_zoom_clamp` | 5.2 | `tests/controllers.tcyr:27` |
| `src/render.rs` | `orbit_controller_pitch_clamp` | 5.2 | `tests/controllers.tcyr:28` |
| `src/render.rs` | `fly_controller_forward` | 5.2 | `tests/controllers.tcyr:188` |
| `src/render.rs` | `fly_controller_move` | 5.2 | `tests/controllers.tcyr:188` |
| `src/render.rs` | `fly_controller_rotate` | 5.2 | `tests/controllers.tcyr:188` |
| `src/render.rs` | `fly_controller_pitch_clamp` | 5.2 | `tests/controllers.tcyr:188` |
| `src/render.rs` | `follow_controller_moves_camera` | 5.2 | `tests/controllers.tcyr:274` |
| `src/render.rs` | `follow_controller_smooth` | 5.2 | `tests/controllers.tcyr:274` |
| `src/render.rs` | `camera_custom_params` | 5.2 | `tests/camera.tcyr:35` |
| `src/render.rs` | `sprite_desc_serde` | 5.2 | `tests/render.tcyr:42` |
| `src/render.rs` | `mesh_desc_serde` | 5.2 | `tests/render.tcyr:42` |
| `src/render.rs` | `ortho_camera_from_screen` | 5.2 | `tests/camera.tcyr:169` |
| `src/render.rs` | `ortho_camera_centered` | 5.2 | `tests/camera.tcyr:169` |
| `src/render.rs` | `ortho_camera_projection_not_identity` | 5.2 | `tests/camera.tcyr:169` |
| `src/render.rs` | `ortho_camera_default` | 5.2 | `tests/camera.tcyr:170` |
| `src/render.rs` | `aabb_contains_point` | 5.2 | `tests/frustum.tcyr:45` |
| `src/render.rs` | `aabb_from_center` | 5.2 | `tests/frustum.tcyr:45` |
| `src/render.rs` | `aabb_intersects` | 5.2 | `tests/frustum.tcyr:45` |
| `src/render.rs` | `aabb_center` | 5.2 | `tests/frustum.tcyr:45` |
| `src/render.rs` | `aabb_visible_identity` | 5.2 | `tests/frustum.tcyr:109` |
| `src/render.rs` | `aabb_visible_far_away` | 5.2 | `tests/frustum.tcyr:109` |
| `src/render.rs` | `box_around_camera_is_visible` | 5.2 | `tests/frustum.tcyr:109` |
| `src/render.rs` | `box_beyond_one_plane_is_culled` | 5.2 | `tests/frustum.tcyr:110` |
| `src/render.rs` | `degenerate_camera_has_finite_view` | 5.2 | `tests/camera.tcyr:107` |
| `src/render.rs` | `controllers_accept_odd_limits` | 5.2 | `tests/controllers.tcyr:62` |
| `src/render.rs` | `right_matches_cross_product` | 5.2 | `tests/controllers.tcyr:189` |
| `src/render.rs` | `doc 65` | 5.2 | `tests/camera.tcyr:35` |
| `src/scene.rs` | `load_scene_basic` | 4.2 | `tests/scene.tcyr:117` |
| `src/scene.rs` | `load_scene_entity_fields` | 4.2 | `tests/scene.tcyr:117` |
| `src/scene.rs` | `load_scene_invalid_toml` | 4.2 | `tests/scene.tcyr:117` |
| `src/scene.rs` | `load_scene_missing_name` | 4.2 | `tests/scene.tcyr:117` |
| `src/scene.rs` | `spawn_scene_entities` | 4.2 | `tests/spawn.tcyr:107` |
| `src/scene.rs` | `spawn_scene_components` | 4.2 | `tests/spawn.tcyr:107` |
| `src/scene.rs` | `spawn_empty_scene` | 4.2 | `tests/spawn.tcyr:107` |
| `src/scene.rs` | `scene_roundtrip_toml` | 4.3 | `tests/scene.tcyr:119` |
| `src/scene.rs` | `spawn_scene_tags_absent` | 4.2 | `tests/spawn.tcyr:107` |
| `src/scene.rs` | `unicode_entity_names` | 4.2 | `tests/spawn.tcyr:108` |
| `src/scene.rs` | `scene_default_position` | 4.2 | `tests/scene.tcyr:118` |
| `src/scene.rs` | `set_parent_creates_relationship` | 4.1 | `tests/hierarchy.tcyr:60` |
| `src/scene.rs` | `set_parent_reparent` | 4.1 | `tests/hierarchy.tcyr:60` |
| `src/scene.rs` | `remove_parent_clears` | 4.1 | `tests/hierarchy.tcyr:60` |
| `src/scene.rs` | `multiple_children` | 4.1 | `tests/hierarchy.tcyr:60` |
| `src/scene.rs` | `scene_with_material` | 4.2 | `tests/spawn.tcyr:139` |
| `src/scene.rs` | `material_default` | 4.2 | `tests/scene.tcyr:119` |
| `src/scene.rs` | `scene_with_children` | 4.2 | `tests/spawn.tcyr:160` |
| `src/scene.rs` | `prefab_template` | 4.2 | `tests/spawn.tcyr:207` |
| `src/scene.rs` | `prefab_entity_overrides` | 4.2 | `tests/spawn.tcyr:207` |
| `src/scene.rs` | `unknown_prefab_ignored` | 4.2 | `tests/spawn.tcyr:207` |
| `src/scene.rs` | `prefab_with_children` | 4.2 | `tests/spawn.tcyr:207` |
| `src/scene.rs` | `deep_hierarchy` | 4.2 | `tests/spawn.tcyr:160` |
| `src/scene.rs` | `serialization_skips_empty_fields` | 4.3 | `tests/scene.tcyr:119` |
| `src/scene.rs` | `scene_with_sound` | 4.2 | `tests/scene.tcyr:118` |
| `src/scene.rs` | `sound_def_defaults` | 4.2 | `tests/scene.tcyr:118` |
| `src/scene.rs` | `scene_with_physics` | 4.2 | `tests/scene.tcyr:118` |
| `src/scene.rs` | `scene_physics_capsule` | 4.2 | `tests/scene.tcyr:119` |
| `src/scene.rs` | `full_featured_entity` | 4.2 | `tests/spawn.tcyr:370` |
| `src/scene.rs` | `scene_definition_partial_eq` | 4.2 | `tests/scene.tcyr:120` |
| `src/scene.rs` | `toml_driven_physics_spawn` | 6.1 | `tests/physics/scenes.tcyr:98` |
| `src/scene.rs` | `toml_driven_physics_capsule_and_kinematic` | 6.1 | `tests/physics/scenes.tcyr:98` |
| `src/scene.rs` | `toml_driven_physics_segment` | 6.1 | `tests/physics/scenes.tcyr:98` |
| `src/scene.rs` | `toml_driven_physics_3d_position` | 6.1 | `tests/physics/scenes.tcyr:99` |
| `src/scene.rs` | `set_parent_self_parenting_rejected` | 4.1 | `tests/hierarchy.tcyr:168` |
| `src/scene.rs` | `set_parent_already_same_parent` | 4.1 | `tests/hierarchy.tcyr:61` |
| `src/scene.rs` | `spawn_scene_1000_entities` | 4.2 | `tests/spawn.tcyr:456` |
| `src/scene.rs` | `transform_default` | 4.1 | `tests/transform.tcyr:60` |
| `src/scene.rs` | `transform_from_position` | 4.1 | `tests/transform.tcyr:60` |
| `src/scene.rs` | `transform_builder` | 4.1 | `tests/transform.tcyr:60` |
| `src/scene.rs` | `transform_matrix_identity` | 4.1 | `tests/transform.tcyr:60` |
| `src/scene.rs` | `transform_matrix_translation` | 4.1 | `tests/transform.tcyr:61` |
| `src/scene.rs` | `global_transform_default` | 4.1 | `tests/transform.tcyr:61` |
| `src/scene.rs` | `propagate_transforms_basic` | 4.1 | `tests/transform.tcyr:112` |
| `src/scene.rs` | `propagate_transforms_hierarchy` | 4.1 | `tests/transform.tcyr:112` |
| `src/scene.rs` | `propagate_transforms_no_transform` | 4.1 | `tests/transform.tcyr:112` |
| `src/scene.rs` | `transform_as_component` | 4.1 | `tests/transform.tcyr:61` |
| `src/scene.rs` | `set_parent_rejects_cycles_and_dead_entities` | 4.1 | `tests/hierarchy.tcyr:168` |
| `src/scene.rs` | `despawn_recursive_takes_the_whole_subtree` | 4.1 | `tests/hierarchy.tcyr:214` |
| `src/scene.rs` | `transforms_propagate_below_plain_root` | 4.1 | `tests/transform.tcyr:113` |
| `src/scene.rs` | `transforms_propagate_through_deep_hierarchy` | 4.1 | `tests/transform.tcyr:196` |
| `src/scene.rs` | `instance_scene_with_dead_parent_spawns_nothing` | 4.2 | `tests/spawn.tcyr:431` |
| `src/scene.rs` | `save_keeps_children_once` | 4.3 | `tests/scene_save.tcyr:190` |
| `src/scene.rs` | `save_uses_transform_without_position` | 4.3 | `tests/scene_save.tcyr:209` |
| `src/scene.rs` | `save_keeps_physics_and_sound` | 6.1 | `tests/audio_bodies/heard.tcyr:156` |
| `src/scene.rs` | `validate_scene_lists_mistakes` | 4.2 | `tests/scene_check.tcyr:42` |
| `src/scene.rs` | `scene_file_errors_name_the_file` | 4.2 | `tests/scene.tcyr:846` |
| `src/scene.rs` | `save_covers_every_listed_live_entity` | 4.3 | `tests/scene_save.tcyr:229` |
| `src/scene.rs` | `save_depth_matches_what_loads` | 4.3 | `tests/scene_save.tcyr:264` |
| `src/scene.rs` | `save_uses_body_position_without_position` | 6.1 | `tests/physics/scenes.tcyr:471` |
| `src/scene.rs` | `validate_scene_shortens_long_paths` | 4.2 | `tests/scene_check.tcyr:184` |
| `src/scene.rs` | `doc 176` | 4.2 | `tests/spawn.tcyr:109` |
| `src/scene.rs` | `doc 520` | 4.2 | `tests/scene_check.tcyr:43` |
| `src/script.rs` | `script_builder` | 9.2 | `tests/scripts/messages.tcyr:3` |
| `src/script.rs` | `script_disabled` | 9.2 | `tests/scripts/messages.tcyr:3` |
| `src/script.rs` | `script_message` | 9.2 | `tests/scripts/messages.tcyr:3` |
| `src/script.rs` | `script_message_routing` | 9.2 | `tests/scripts/messages.tcyr:3` |
| `src/script.rs` | `script_message_serde` | 9.2 | `tests/scripts/messages.tcyr:3` |
| `src/script.rs` | `script_config_default` | 9.2 | `tests/scripts/messages.tcyr:4` |
| `src/script.rs` | `script_engine_messaging` | 9.2 | `tests/scripts/messages.tcyr:4` |
| `src/script.rs` | `script_engine_outbox` | 9.2 | `tests/scripts/messages.tcyr:4` |
| `src/script.rs` | `script_engine_frame_counter` | 9.2 | `tests/scripts/messages.tcyr:4` |
| `src/script.rs` | `script_as_component` | 9.2 | `tests/scripts/messages.tcyr:5` |
| `src/script.rs` | `run_scripts_delivers_messages` | 9.2 | `tests/scripts/messages.tcyr:5` |
| `src/script.rs` | `run_scripts_increments_exec_count` | 9.2 | `tests/scripts/messages.tcyr:5` |
| `src/script.rs` | `script_serde_roundtrip` | 9.2 | `tests/scripts/messages.tcyr:6` |
| `src/script.rs` | `broadcast_message_not_delivered` | 9.2 | `tests/scripts/messages.tcyr:6` |
| `src/script.rs` | `recycled_entity_message_delivery` | 9.2 | `tests/scripts/messages.tcyr:6` |
| `src/script.rs` | `run_scripts_skips_disabled` | 9.2 | `tests/scripts/messages.tcyr:7` |
| `src/script.rs` | `multiple_messages_same_frame` | 9.2 | `tests/scripts/messages.tcyr:7` |
| `src/script.rs` | `message_to_nonexistent_entity` | 9.2 | `tests/scripts/messages.tcyr:7` |
| `src/script.rs` | `multiple_entities_receive_messages` | 9.2 | `tests/scripts/messages.tcyr:8` |
| `src/script.rs` | `script_config_serde` | 9.2 | `tests/scripts/messages.tcyr:8` |
| `src/script.rs` | `wasm_backend_available` | 9.2 | `tests/scripts/modules.tcyr:4` |
| `src/script.rs` | `wasm_backend_unavailable_without_feature` | 9.2 | `tests/scripts/modules.tcyr:4` |
| `src/script.rs` | `exec_wasm_nonexistent_file` | 9.2 | `tests/scripts/modules.tcyr:4` |
| `src/script.rs` | `run_scripts_non_wasm_source_still_works` | 9.2 | `tests/scripts/messages.tcyr:8` |
| `src/script.rs` | `custom_script_config` | 9.2 | `tests/scripts/messages.tcyr:9` |
| `src/script.rs` | `mixed_wasm_and_non_wasm_entities` | 9.2 | `tests/scripts/messages.tcyr:9` |
| `src/script.rs` | `run_scripts_10_entities` | 9.2 | `tests/scripts/messages.tcyr:9` |
| `src/script.rs` | `run_scripts_disabled_wasm_entity_skipped` | 9.2 | `tests/scripts/messages.tcyr:10` |
| `src/script.rs` | `script_engine_outbox_flow` | 9.2 | `tests/scripts/messages.tcyr:10` |
| `src/script.rs` | `exec_runs_module_and_limits_cpu` | 9.2 | `tests/scripts/modules.tcyr:5` |
| `src/script.rs` | `failing_script_keeps_its_state` | 9.2 | `tests/scripts/modules.tcyr:5` |
| `src/script.rs` | `exec_works_on_a_runtime_thread` | 9.2 | not carried |
| `src/script.rs` | `exec_rejects_link_out_of_cwd` | 9.2 | `tests/scripts/modules.tcyr:5` |
| `src/script.rs` | `run_scripts_executes_module` | 9.2 | `tests/scripts/modules.tcyr:6` |
| `src/state.rs` | `state_machine_basic` | 2.3 | `tests/states.tcyr:74` |
| `src/state.rs` | `state_machine_no_transition` | 2.3 | `tests/states.tcyr:74` |
| `src/state.rs` | `state_machine_invalid_index` | 2.3 | `tests/states.tcyr:74` |
| `src/state.rs` | `state_machine_update` | 2.3 | `tests/states.tcyr:75` |
| `src/state.rs` | `enter_and_exit_run_once_per_transition` | 2.3 | `tests/states.tcyr:128` |
| `src/state.rs` | `doc 35` | 2.3 | `tests/states.tcyr:74` |
| `src/voice.rs` | `voice_source_builder` | 7.3 | `tests/voice/voices.tcyr:37` |
| `src/voice.rs` | `voice_source_default` | 7.3 | `tests/voice/voices.tcyr:37` |
| `src/voice.rs` | `creature_voice_builder` | 7.3 | `tests/voice/voices.tcyr:67` |
| `src/voice.rs` | `creature_voice_clamps` | 7.3 | `tests/voice/voices.tcyr:67` |
| `src/voice.rs` | `speech_request_system` | 7.3 | `tests/voice/voices.tcyr:90` |
| `src/voice.rs` | `vocalize_request_system` | 7.3 | `tests/voice/voices.tcyr:90` |
| `src/voice.rs` | `voice_as_component` | 7.3 | `tests/voice/voices.tcyr:37` |
| `src/voice.rs` | `creature_voice_as_component` | 7.3 | `tests/voice/voices.tcyr:67` |
| `src/voice.rs` | `process_requests_hands_back_text` | 7.3 | `tests/voice/voices.tcyr:90` |
| `src/voice.rs` | `doc 114` | 7.3 | `tests/voice/voices.tcyr:37` |
| `src/voice.rs` | `doc 186` | 7.3 | `tests/voice/voices.tcyr:67` |
| `src/world.rs` | `entity_index_generation` | 2.1 | `tests/world.tcyr:28` |
| `src/world.rs` | `entity_id_roundtrip` | 2.1 | `tests/world.tcyr:28` |
| `src/world.rs` | `entity_display` | 2.1 | `tests/world.tcyr:29` |
| `src/world.rs` | `allocator_spawn_sequential` | 2.1 | `tests/world.tcyr:44` |
| `src/world.rs` | `allocator_despawn_and_recycle` | 2.1 | `tests/world.tcyr:44` |
| `src/world.rs` | `allocator_despawn_invalid` | 2.1 | `tests/world.tcyr:44` |
| `src/world.rs` | `allocator_double_despawn` | 2.1 | `tests/world.tcyr:45` |
| `src/world.rs` | `world_spawn_and_count` | 2.1 | `tests/world.tcyr:45` |
| `src/world.rs` | `world_insert_get_component` | 2.1 | `tests/components.tcyr:126` |
| `src/world.rs` | `world_get_missing_component` | 2.1 | `tests/components.tcyr:126` |
| `src/world.rs` | `world_remove_component` | 2.1 | `tests/components.tcyr:127` |
| `src/world.rs` | `world_despawn_removes_components` | 2.1 | `tests/components.tcyr:166` |
| `src/world.rs` | `world_component_mut` | 2.1 | `tests/components.tcyr:126` |
| `src/world.rs` | `world_insert_component_dead_entity` | 2.1 | `tests/components.tcyr:166` |
| `src/world.rs` | `world_multiple_component_types` | 2.1 | `tests/components.tcyr:127` |
| `src/world.rs` | `world_resources` | 2.2 | `tests/resources.tcyr:84` |
| `src/world.rs` | `world_missing_resource` | 2.2 | `tests/resources.tcyr:84` |
| `src/world.rs` | `clock_tick` | 2.4 | `tests/clock.tcyr:42` |
| `src/world.rs` | `clock_fixed_step` | 2.4 | `tests/clock.tcyr:42` |
| `src/world.rs` | `clock_no_fixed_step_when_below` | 2.4 | `tests/clock.tcyr:42` |
| `src/world.rs` | `event_bus_publish_drain` | 2.2 | `tests/resources.tcyr:155` |
| `src/world.rs` | `event_bus_different_types` | 2.2 | `tests/resources.tcyr:155` |
| `src/world.rs` | `event_bus_drain_empty` | 2.2 | `tests/resources.tcyr:155` |
| `src/world.rs` | `event_bus_clear` | 2.2 | `tests/resources.tcyr:155` |
| `src/world.rs` | `stress_spawn_despawn_1000` | 2.1 | `tests/world.tcyr:105` |
| `src/world.rs` | `has_component` | 2.1 | `tests/components.tcyr:127` |
| `src/world.rs` | `resource_replacement` | 2.2 | `tests/resources.tcyr:84` |
| `src/world.rs` | `clock_spike_frame` | 2.4 | `tests/clock.tcyr:42` |
| `src/world.rs` | `clock_zero_dt` | 2.4 | `tests/clock.tcyr:42` |
| `src/world.rs` | `event_bus_publish_after_drain` | 2.2 | `tests/resources.tcyr:156` |
| `src/world.rs` | `entity_boundary_values` | 2.1 | `tests/world.tcyr:28` |
| `src/world.rs` | `world_component_overwrite` | 2.1 | `tests/components.tcyr:127` |
| `src/world.rs` | `alive_count_consistency` | 2.1 | `tests/world.tcyr:45` |
| `src/world.rs` | `scheduler_runs_in_stage_order` | 2.3 | `tests/scheduler.tcyr:100` |
| `src/world.rs` | `scheduler_system_names` | 2.3 | `tests/scheduler.tcyr:100` |
| `src/world.rs` | `scheduler_system_modifies_world` | 2.3 | `tests/scheduler.tcyr:102` |
| `src/world.rs` | `system_stage_ordering` | 2.3 | `tests/scheduler.tcyr:100` |
| `src/world.rs` | `fn_system_basics` | 2.3 | `tests/scheduler.tcyr:100` |
| `src/world.rs` | `scheduler_all_four_stages` | 2.3 | `tests/scheduler.tcyr:101` |
| `src/world.rs` | `scheduler_empty` | 2.3 | `tests/scheduler.tcyr:101` |
| `src/world.rs` | `scheduler_multiple_runs` | 2.3 | `tests/scheduler.tcyr:101` |
| `src/world.rs` | `scheduler_after_ordering` | 2.3 | `tests/scheduler.tcyr:136` |
| `src/world.rs` | `scheduler_before_ordering` | 2.3 | `tests/scheduler.tcyr:136` |
| `src/world.rs` | `scheduler_chain_ordering` | 2.3 | `tests/scheduler.tcyr:136` |
| `src/world.rs` | `scheduler_cross_stage_independence` | 2.3 | `tests/scheduler.tcyr:103` |
| `src/world.rs` | `entity_from_id_roundtrip` | 2.1 | `tests/world.tcyr:28` |
| `src/world.rs` | `get_component_mut_dead_entity` | 2.1 | `tests/components.tcyr:166` |
| `src/world.rs` | `resource_get_wrong_type` | 2.2 | `tests/resources.tcyr:84` |
| `src/world.rs` | `world_is_alive` | 2.1 | `tests/world.tcyr:45` |
| `src/world.rs` | `remove_component_returns_none_if_missing` | 2.1 | `tests/components.tcyr:128` |
| `src/world.rs` | `event_bus_large_batch` | 2.2 | `tests/resources.tcyr:224` |
| `src/world.rs` | `resource_change_detection_basic` | 2.2 | `tests/resources.tcyr:114` |
| `src/world.rs` | `resource_change_on_mut_access` | 2.2 | `tests/resources.tcyr:114` |
| `src/world.rs` | `resource_change_read_only_no_change` | 2.2 | `tests/resources.tcyr:114` |
| `src/world.rs` | `resource_change_multi_tick` | 2.2 | `tests/resources.tcyr:115` |
| `src/world.rs` | `resource_change_untracked_type` | 2.2 | `tests/resources.tcyr:115` |
| `src/world.rs` | `world_tick` | 2.1 | `tests/world.tcyr:123` |
| `src/world.rs` | `query_single_component` | 2.1 | `tests/components.tcyr:268` |
| `src/world.rs` | `query_two_components` | 2.1 | `tests/components.tcyr:268` |
| `src/world.rs` | `query_empty_world` | 2.1 | `tests/components.tcyr:268` |
| `src/world.rs` | `query_no_matches` | 2.1 | `tests/components.tcyr:268` |
| `src/world.rs` | `query_excludes_despawned` | 2.1 | `tests/components.tcyr:269` |
| `src/world.rs` | `query_1000_entities` | 2.1 | `tests/components.tcyr:269` |
| `src/world.rs` | `commands_spawn` | 2.2 | `tests/commands.tcyr:117` |
| `src/world.rs` | `commands_despawn` | 2.2 | `tests/commands.tcyr:117` |
| `src/world.rs` | `commands_insert_component` | 2.2 | `tests/commands.tcyr:117` |
| `src/world.rs` | `commands_remove_component` | 2.2 | `tests/commands.tcyr:117` |
| `src/world.rs` | `commands_empty` | 2.2 | `tests/commands.tcyr:118` |
| `src/world.rs` | `commands_mixed` | 2.2 | `tests/commands.tcyr:118` |
| `src/world.rs` | `change_tracker_basic` | 2.1 | `tests/components.tcyr:373` |
| `src/world.rs` | `change_tracker_added` | 2.1 | `tests/components.tcyr:373` |
| `src/world.rs` | `change_tracker_clear_entity` | 2.1 | `tests/components.tcyr:373` |
| `src/world.rs` | `change_tracker_different_types` | 2.1 | `tests/components.tcyr:374` |
| `src/world.rs` | `bundle_insert` | 2.2 | `tests/commands.tcyr:69` |
| `src/world.rs` | `bundle_dead_entity` | 2.2 | `tests/commands.tcyr:69` |
| `src/world.rs` | `bundle_empty` | 2.2 | `tests/commands.tcyr:69` |
| `src/world.rs` | `stale_handle_does_not_reach_new_entity` | 2.1 | `tests/components.tcyr:167` |
| `src/world.rs` | `commands_skip_dead_entities` | 2.2 | `tests/commands.tcyr:162` |
| `src/world.rs` | `exhausted_slot_is_retired` | 2.1 | `tests/world.tcyr:87` |
| `src/world.rs` | `resource_change_after_clear_counts_in_same_tick` | 2.2 | `tests/resources.tcyr:116` |
| `src/world.rs` | `change_tracker_tells_generations_apart` | 2.1 | `tests/components.tcyr:374` |
| `src/world.rs` | `bundle_with_wrong_type_is_rejected_whole` | 2.2 | `tests/commands.tcyr:69` |
| `src/world.rs` | `ordering_applies_to_all_systems_of_a_name` | 2.3 | `tests/scheduler.tcyr:137` |
| `src/world.rs` | `clock_ends_fixed_loop_for_bad_input` | 2.4 | `tests/clock.tcyr:211` |
| `src/world.rs` | `clock_recovers_from_bad_frame_time` | 2.4 | `tests/clock.tcyr:211` |
| `src/world.rs` | `doc 227` | 2.1 | `tests/components.tcyr:269` |
| `tests/cli.rs` | `check_counts_children` | 5.5 | `tests/program.tcyr:84` |
| `tests/cli.rs` | `check_fails_on_mistakes` | 5.5 | `tests/program.tcyr:119` |
| `tests/cli.rs` | `run_reports_live_entities` | 5.5 | `tests/program.tcyr:84` |
| `tests/cli.rs` | `missing_file_is_an_error` | 5.5 | `tests/program.tcyr:119` |
| `tests/cli.rs` | `deep_nesting_does_not_crash` | 5.5 | `tests/program.tcyr:272` |
| `tests/integration.rs` | `scene_load_spawn_query` | 5.5 | `tests/integration.tcyr:68` |
| `tests/integration.rs` | `world_lifecycle_spawn_despawn` | 5.5 | `tests/integration.tcyr:158` |
| `tests/integration.rs` | `clock_drives_fixed_updates` | 5.5 | `tests/integration.tcyr:256` |
| `tests/integration.rs` | `input_state_multi_frame` | 5.5 | `tests/integration.tcyr:286` |
| `tests/integration.rs` | `null_renderer_full_frame` | 5.5 | `tests/integration.tcyr:330` |
| `tests/integration.rs` | `event_bus_cross_system` | 5.5 | `tests/integration.tcyr:226` |
| `tests/integration.rs` | `scene_and_world_resources` | 5.5 | `tests/integration.tcyr:68` |
| `tests/integration.rs` | `scene_toml_roundtrip` | 5.5 | `tests/integration.tcyr:101` |
| `tests/integration.rs` | `input_serde_roundtrip` | 5.5 | `tests/integration.tcyr:286` |
| `tests/integration.rs` | `stress_spawn_despawn_respawn` | 5.5 | `tests/integration.tcyr:158` |
| `tests/integration.rs` | `has_component_integration` | 5.5 | `tests/integration.tcyr:158` |
| `tests/integration.rs` | `mouse_button_edge_triggers_multi_frame` | 5.5 | `tests/integration.tcyr:286` |
| `tests/integration.rs` | `game_loop_simulation` | 5.5 | `tests/integration.tcyr:256` |
| `tests/integration.rs` | `scheduler_scene_input_combined` | 5.5 | `tests/integration.tcyr:363` |
| `tests/integration.rs` | `reload_diff_integration` | 5.5 | `tests/integration.tcyr:139` |
| `tests/integration.rs` | `entity_from_id_integration` | 5.5 | `tests/integration.tcyr:159` |
| `tests/integration.rs` | `soorat_renderer_full_data_flow` | 8.1 | `tests/rendering/soorat.tcyr:188` |
| `tests/integration.rs` | `soorat_renderer_scene_to_sprites` | 8.1 | `tests/rendering/soorat.tcyr:188` |
| `tests/integration.rs` | `soorat_re_exports_complete` | 8.1 | not carried |
| `tests/integration.rs` | `material_to_uniforms` | 8.1 | `tests/rendering/soorat.tcyr:171` |
| `tests/integration.rs` | `draw_params_re_exported` | 8.1 | not carried |
| `tests/integration.rs` | `scene_save_roundtrip` | 5.5 | `tests/integration.tcyr:101` |
| `tests/integration.rs` | `scene_instance_as_child` | 5.5 | `tests/integration.tcyr:68` |
| `tests/integration.rs` | `bundle_integration` | 5.5 | `tests/integration.tcyr:159` |
| `tests/integration.rs` | `game_state_machine_integration` | 5.5 | `tests/integration.tcyr:363` |

## Public items

What each is called now, for whoever comes from 1.1.0 ([guide](../guides/from-1.1.0.md)). One without a new name is part of another call.

| File | Name | Now | Phase | Ported by |
|---|---|---|---|---|
| `src/acoustics.rs` | `RoomAcoustics` | `KiranRoom` | 7.2 | `src/acoustics.cyr:80` |
| `src/acoustics.rs` | `RoomAcoustics::json` | `kiran_room_to_json` | 7.2 | `src/acoustics.cyr:1162` |
| `src/acoustics.rs` | `RoomAcoustics::shoebox` | `kiran_room_shoebox` | 7.2 | `src/acoustics.cyr:175` |
| `src/acoustics.rs` | `RoomAcoustics::from_room` | `kiran_room_update` | 7.2 | `src/acoustics.cyr:299` |
| `src/acoustics.rs` | `RoomAcoustics::update_rt60` | `kiran_room_update` | 7.2 | `src/acoustics.cyr:299` |
| `src/acoustics.rs` | `AcousticSource` | `KiranAcousticSource` | 7.2 | `src/acoustics.cyr:446` |
| `src/acoustics.rs` | `AcousticSource::json` | `kiran_source_to_json` | 7.2 | `src/acoustics.cyr:1279` |
| `src/acoustics.rs` | `AcousticSource::default` | `kiran_source_init` | 7.2 | `src/acoustics.cyr:465` |
| `src/acoustics.rs` | `AcousticSource::omnidirectional` | `kiran_source_init` | 7.2 | `src/acoustics.cyr:465` |
| `src/acoustics.rs` | `AcousticSource::cardioid` | `kiran_source_cardioid` | 7.2 | `src/acoustics.cyr:473` |
| `src/acoustics.rs` | `AcousticSource::with_directivity` | `kiran_source_directivity` | 7.2 | `src/acoustics.cyr:480` |
| `src/acoustics.rs` | `AcousticSource::with_front` | `kiran_source_front` | 7.2 | `src/acoustics.cyr:486` |
| `src/acoustics.rs` | `AcousticSource::gain_toward` | `kiran_source_gain` | 7.2 | `src/acoustics.cyr:584` |
| `src/acoustics.rs` | `AcousticSource::gain_per_band` | `kiran_source_gains` | 7.2 | `src/acoustics.cyr:562` |
| `src/acoustics.rs` | `AcousticPortal` | `KiranDoor` | 7.2 | `src/acoustics.cyr:667` |
| `src/acoustics.rs` | `AcousticPortal::new` | `kiran_door_between` | 7.2 | `src/acoustics.cyr:689` |
| `src/acoustics.rs` | `AcousticPortal::energy_transfer` | `kiran_door_energy` | 7.2 | `src/acoustics.cyr:715` |
| `src/acoustics.rs` | `WallTransmission` | `KiranWall` | 7.2 | `src/acoustics.cyr:755` |
| `src/acoustics.rs` | `WallTransmission::json` | `kiran_wall_to_json` | 7.2 | `src/acoustics.cyr:1376` |
| `src/acoustics.rs` | `WallTransmission::new` | `kiran_wall_init` | 7.2 | `src/acoustics.cyr:764` |
| `src/acoustics.rs` | `WallTransmission::loss_db` | `kiran_wall_loss` | 7.2 | `src/acoustics.cyr:804` |
| `src/acoustics.rs` | `WallTransmission::coefficient` | `kiran_wall_coefficient` | 7.2 | `src/acoustics.cyr:810` |
| `src/acoustics.rs` | `AcousticsEngine` | `KiranAcoustics` | 7.2 | `src/acoustics.cyr:959` |
| `src/acoustics.rs` | `AcousticsEngine::new` | `kiran_acoustics_init` | 7.2 | `src/acoustics.cyr:980` |
| `src/acoustics.rs` | `AcousticsEngine::from_room_acoustics` | `kiran_acoustics_init` | 7.2 | `src/acoustics.cyr:980` |
| `src/acoustics.rs` | `AcousticsEngine::query_occlusion` | `kiran_acoustics_query` | 7.2 | `src/acoustics.cyr:1000` |
| `src/acoustics.rs` | `AcousticsEngine::distance_attenuation` | `kiran_sound_intensity` | 7.2 | `src/acoustics.cyr:930` |
| `src/acoustics.rs` | `AcousticsEngine::doppler` | `kiran_sound_shifted` | 7.2 | `src/acoustics.cyr:937` |
| `src/acoustics.rs` | `AcousticsEngine::doppler_at_temp` | `kiran_sound_shifted_at` | 7.2 | `src/acoustics.cyr:943` |
| `src/acoustics.rs` | `AcousticsEngine::atmospheric_absorption_at` | `kiran_acoustics_absorption` | 7.2 | `src/acoustics.cyr:1067` |
| `src/acoustics.rs` | `AcousticsEngine::room` | `kiran_acoustics_room` | 7.2 | `src/acoustics.cyr:972` |
| `src/acoustics.rs` | `AcousticsEngine::temperature` | `KiranAcoustics` | 7.2 | `src/acoustics.cyr:959` |
| `src/acoustics.rs` | `ReverbProcessor` | `KiranReverb` | 7.2 | `src/acoustics.cyr:821` |
| `src/acoustics.rs` | `ReverbProcessor::new` | `kiran_reverb_init` | 7.2 | `src/acoustics.cyr:831` |
| `src/acoustics.rs` | `ReverbProcessor::for_room` | `kiran_reverb_for_room` | 7.2 | `src/acoustics.cyr:883` |
| `src/acoustics.rs` | `ReverbProcessor::process_sample` | `kiran_reverb_sample` | 7.2 | `src/acoustics.cyr:913` |
| `src/acoustics.rs` | `ReverbProcessor::process_buffer` | `kiran_reverb_samples` | 7.2 | `src/acoustics.cyr:918` |
| `src/acoustics.rs` | `ReverbProcessor::reset` | `kiran_reverb_reset` | 7.2 | `src/acoustics.cyr:924` |
| `src/acoustics.rs` | `ReverbProcessor::config` | `KiranReverb` | 7.2 | `src/acoustics.cyr:821` |
| `src/acoustics.rs` | `rebuild_acoustics_engine` | `kiran_acoustics_rebuild` | 7.2 | `src/acoustics.cyr:1075` |
| `src/ai.rs` | `DaimonConfig` | `KiranDaimonConfig` | 9.3 | `src/daimon.cyr:22` |
| `src/ai.rs` | `DaimonConfig::json` | `kiran_daimon_config_to_json` | 9.3 | `src/daimon.cyr:73` |
| `src/ai.rs` | `DaimonConfig::default` | `kiran_daimon_config_init` | 9.3 | `src/daimon.cyr:42` |
| `src/ai.rs` | `DaimonClient` | `KiranDaimonClient` | 9.3 | `src/daimon.cyr:110` |
| `src/ai.rs` | `DaimonClient::new` | `kiran_daimon_init` | 9.3 | `src/daimon.cyr:136` |
| `src/ai.rs` | `DaimonClient::register` | `kiran_daimon_register` | 9.3 | `src/daimon.cyr:330` |
| `src/ai.rs` | `DaimonClient::heartbeat` | `kiran_daimon_heartbeat` | 9.3 | `src/daimon.cyr:362` |
| `src/ai.rs` | `DaimonClient::infer` | `kiran_daimon_infer` | 9.3 | `src/daimon.cyr:446` |
| `src/ai.rs` | `DaimonClient::infer_full` | `kiran_daimon_infer_full` | 9.3 | `src/daimon.cyr:424` |
| `src/ai.rs` | `DaimonClient::hoosh` | `kiran_daimon_hoosh` | 9.3 | `src/daimon.cyr:407` |
| `src/ai.rs` | `DaimonClient::agent_id` | `kiran_daimon_agent_id` | 9.3 | `src/daimon.cyr:122` |
| `src/ai.rs` | `DaimonClient::config` | `kiran_daimon_config` | 9.3 | `src/daimon.cyr:115` |
| `src/animation.rs` | `AnimNode` | `KiranAnimNode` | 5.3 | `src/animation.cyr:21` |
| `src/animation.rs` | `AnimNode::json` | `KiranAnimNode` | 5.3 | `src/animation.cyr:21` |
| `src/animation.rs` | `AnimNode::new` | `kiran_anim_add` | 5.3 | `src/animation.cyr:135` |
| `src/animation.rs` | `AnimNode::once` | `kiran_anim_add_once` | 5.3 | `src/animation.cyr:143` |
| `src/animation.rs` | `AnimTransition` | `KiranAnimTransition` | 5.3 | `src/animation.cyr:26` |
| `src/animation.rs` | `AnimTransition::json` | `KiranAnimTransition` | 5.3 | `src/animation.cyr:26` |
| `src/animation.rs` | `AnimState` | `KiranAnimState` | 5.3 | `src/animation.cyr:43` |
| `src/animation.rs` | `AnimState::default` | `kiran_anim_init` | 5.3 | `src/animation.cyr:64` |
| `src/animation.rs` | `AnimState::json` | `kiran_anim_to_json` | 5.3 | `src/animation.cyr:450` |
| `src/animation.rs` | `AnimState::new` | `kiran_anim_init` | 5.3 | `src/animation.cyr:64` |
| `src/animation.rs` | `AnimState::add_node` | `kiran_anim_add` | 5.3 | `src/animation.cyr:135` |
| `src/animation.rs` | `AnimState::add_transition` | `kiran_anim_connect` | 5.3 | `src/animation.cyr:177` |
| `src/animation.rs` | `AnimState::set_param` | `kiran_anim_set` | 5.3 | `src/animation.cyr:241` |
| `src/animation.rs` | `AnimState::get_param` | `kiran_anim_is_set` | 5.3 | `src/animation.cyr:251` |
| `src/animation.rs` | `AnimState::tick` | `kiran_anim_tick` | 5.3 | `src/animation.cyr:326` |
| `src/animation.rs` | `AnimState::current_name` | `kiran_anim_name` | 5.3 | `src/animation.cyr:418` |
| `src/animation.rs` | `AnimState::is_blending` | `kiran_anim_is_blending` | 5.3 | `src/animation.cyr:427` |
| `src/animation.rs` | `AnimState::node_count` | `kiran_anim_node_count` | 5.3 | `src/animation.cyr:111` |
| `src/animation.rs` | `AnimPlayback` | `KiranAnimPlayback` | 5.3 | `src/animation.cyr:58` |
| `src/archetype.rs` | `ArchetypeId` | `KiranArchetype` | 2.3 | `src/archetypes.cyr:33` |
| `src/archetype.rs` | `ArchetypeId::component_count` | `kiran_archetype_types` | 2.3 | `src/archetypes.cyr:346` |
| `src/archetype.rs` | `ArchetypeId::contains` | `kiran_archetype_contains` | 2.3 | `src/archetypes.cyr:364` |
| `src/archetype.rs` | `ArchetypeStore` | `KiranArchetypes` | 2.3 | `src/archetypes.cyr:28` |
| `src/archetype.rs` | `ArchetypeStore::default` | `kiran_archetypes_init` | 2.3 | `src/archetypes.cyr:76` |
| `src/archetype.rs` | `ArchetypeStore::new` | `kiran_archetypes_init` | 2.3 | `src/archetypes.cyr:76` |
| `src/archetype.rs` | `ArchetypeStore::insert` | `kiran_archetypes_set` | 2.3 | `src/archetypes.cyr:248` |
| `src/archetype.rs` | `ArchetypeStore::remove` | `kiran_archetypes_remove` | 2.3 | `src/archetypes.cyr:287` |
| `src/archetype.rs` | `ArchetypeStore::get` | `kiran_archetypes_get` | 2.3 | `src/archetypes.cyr:307` |
| `src/archetype.rs` | `ArchetypeStore::get_mut` | `kiran_archetypes_get` | 2.3 | `src/archetypes.cyr:307` |
| `src/archetype.rs` | `ArchetypeStore::query` | `kiran_archetype_query` | 2.3 | `src/archetypes.cyr:399` |
| `src/archetype.rs` | `ArchetypeStore::query2` | `kiran_archetype_query_with` | 2.3 | `src/archetypes.cyr:412` |
| `src/archetype.rs` | `ArchetypeStore::contains` | `kiran_archetypes_has` | 2.3 | `src/archetypes.cyr:315` |
| `src/archetype.rs` | `ArchetypeStore::entity_count` | `kiran_archetypes_entities` | 2.3 | `src/archetypes.cyr:320` |
| `src/archetype.rs` | `ArchetypeStore::archetype_count` | `kiran_archetypes_count` | 2.3 | `src/archetypes.cyr:325` |
| `src/archetype.rs` | `ArchetypeStore::archetype_sizes` | `kiran_archetype_size` | 2.3 | `src/archetypes.cyr:337` |
| `src/asset.rs` | `validate_asset_path` | `kiran_asset_path_check` | 4.2 | `src/files.cyr:213` |
| `src/asset.rs` | `AssetHandle` | `KIRAN_NO_ASSET` | 5.4 | `src/assets.cyr:23` |
| `src/asset.rs` | `AssetHandle::json` | `KIRAN_NO_ASSET` | 5.4 | `src/assets.cyr:23` |
| `src/asset.rs` | `AssetHandle::NONE` | `KIRAN_NO_ASSET` | 5.4 | `src/assets.cyr:23` |
| `src/asset.rs` | `AssetHandle::is_valid` | `KIRAN_NO_ASSET` | 5.4 | `src/assets.cyr:23` |
| `src/asset.rs` | `AssetEntry` | `KiranAsset` | 5.4 | `src/assets.cyr:28` |
| `src/asset.rs` | `AssetType` | `KiranAssetKind` | 5.4 | `src/assets.cyr:10` |
| `src/asset.rs` | `AssetType::json` | `KiranAssetKind` | 5.4 | `src/assets.cyr:10` |
| `src/asset.rs` | `AssetType::from_extension` | `kiran_asset_kind_of` | 5.4 | `src/assets.cyr:119` |
| `src/asset.rs` | `AssetRegistry` | `KiranAssets` | 5.4 | `src/assets.cyr:33` |
| `src/asset.rs` | `AssetRegistry::new` | `kiran_assets_init` | 5.4 | `src/assets.cyr:41` |
| `src/asset.rs` | `AssetRegistry::register` | `kiran_assets_register` | 5.4 | `src/assets.cyr:193` |
| `src/asset.rs` | `AssetRegistry::register_auto` | `kiran_assets_register_auto` | 5.4 | `src/assets.cyr:230` |
| `src/asset.rs` | `AssetRegistry::handle_for` | `kiran_assets_find` | 5.4 | `src/assets.cyr:236` |
| `src/asset.rs` | `AssetRegistry::get` | `kiran_asset` | 5.4 | `src/assets.cyr:245` |
| `src/asset.rs` | `AssetRegistry::path_for` | `kiran_asset` | 5.4 | `src/assets.cyr:245` |
| `src/asset.rs` | `AssetRegistry::count` | `kiran_assets_count` | 5.4 | `src/assets.cyr:253` |
| `src/asset.rs` | `AssetRegistry::poll_changes` | `kiran_assets_poll` | 5.4 | `src/assets.cyr:285` |
| `src/asset.rs` | `AssetRegistry::is_dirty` | `kiran_asset_is_changed` | 5.4 | `src/assets.cyr:304` |
| `src/asset.rs` | `AssetRegistry::total_size_bytes` | `kiran_assets_size` | 5.4 | `src/assets.cyr:271` |
| `src/asset.rs` | `AssetRegistry::assets_of_type` | `kiran_assets_next` | 5.4 | `src/assets.cyr:260` |
| `src/asset.rs` | `AssetRegistry::default` | `kiran_assets_init` | 5.4 | `src/assets.cyr:41` |
| `src/asset.rs` | `LoadStatus` | `KiranLoadStatus` | 5.4 | `src/loader.cyr:18` |
| `src/asset.rs` | `AsyncLoadRequest` | `KiranLoad` | 5.4 | `src/loader.cyr:31` |
| `src/asset.rs` | `AsyncAssetLoader` | `KiranLoader` | 5.4 | `src/loader.cyr:44` |
| `src/asset.rs` | `AsyncAssetLoader::default` | `kiran_loader_init` | 5.4 | `src/loader.cyr:67` |
| `src/asset.rs` | `AsyncAssetLoader::new` | `kiran_loader_init` | 5.4 | `src/loader.cyr:67` |
| `src/asset.rs` | `AsyncAssetLoader::load` | `kiran_loader_add` | 5.4 | `src/loader.cyr:105` |
| `src/asset.rs` | `AsyncAssetLoader::poll` | `kiran_loader_poll` | 5.4 | `src/loader.cyr:177` |
| `src/asset.rs` | `AsyncAssetLoader::drain_completed` | `kiran_loader_take` | 5.4 | `src/loader.cyr:234` |
| `src/asset.rs` | `AsyncAssetLoader::pending_count` | `kiran_loader_pending` | 5.4 | `src/loader.cyr:253` |
| `src/asset.rs` | `AsyncAssetLoader::completed_count` | `kiran_loader_done` | 5.4 | `src/loader.cyr:258` |
| `src/asset.rs` | `AsyncAssetLoader::is_busy` | `kiran_loader_is_busy` | 5.4 | `src/loader.cyr:263` |
| `src/asset.rs` | `PreprocessStep` | `KiranPreprocessStep` | 5.4 | `src/preprocess.cyr:22` |
| `src/asset.rs` | `PreprocessStep::json` | `KiranPreprocessStep` | 5.4 | `src/preprocess.cyr:22` |
| `src/asset.rs` | `PreprocessPipeline` | `KiranPipeline` | 5.4 | `src/preprocess.cyr:42` |
| `src/asset.rs` | `PreprocessPipeline::default` | `kiran_pipeline_init` | 5.4 | `src/preprocess.cyr:87` |
| `src/asset.rs` | `PreprocessPipeline::json` | `KiranPipeline` | 5.4 | `src/preprocess.cyr:42` |
| `src/asset.rs` | `PreprocessPipeline::new` | `kiran_pipeline_init` | 5.4 | `src/preprocess.cyr:87` |
| `src/asset.rs` | `PreprocessPipeline::add_step` | `kiran_pipeline_add` | 5.4 | `src/preprocess.cyr:96` |
| `src/asset.rs` | `PreprocessPipeline::steps_for` | `kiran_pipeline_next` | 5.4 | `src/preprocess.cyr:139` |
| `src/asset.rs` | `PreprocessPipeline::process` | `kiran_pipeline_run` | 5.4 | `src/preprocess.cyr:155` |
| `src/asset.rs` | `PreprocessPipeline::step_count` | `kiran_pipeline_count` | 5.4 | `src/preprocess.cyr:125` |
| `src/astronomy.rs` | `CelestialBody` | `KiranCelestialBody` | 10.4 | `src/astronomy.cyr:25` |
| `src/astronomy.rs` | `CelestialBody::json` | `KiranCelestialBodyDef` | 10.4 | `src/astronomy.cyr:12` |
| `src/astronomy.rs` | `CelestialBody::circular` | `kiran_celestial_circular` | 10.4 | `src/astronomy.cyr:53` |
| `src/astronomy.rs` | `CelestialBody::elliptical` | `kiran_celestial_elliptical` | 10.4 | `src/astronomy.cyr:41` |
| `src/astronomy.rs` | `CelestialBody::with_inclination` | `kiran_celestial_inclination` | 10.4 | `src/astronomy.cyr:59` |
| `src/astronomy.rs` | `WeatherZone` | `KiranWeatherZone` | 10.4 | `src/astronomy.cyr:97` |
| `src/astronomy.rs` | `WeatherZone::json` | `KiranWeatherZoneDef` | 10.4 | `src/astronomy.cyr:76` |
| `src/astronomy.rs` | `WeatherCondition` | `KiranWeatherCondition` | 10.4 | `src/astronomy.cyr:68` |
| `src/astronomy.rs` | `WeatherCondition::default` | `KiranWeatherCondition` | 10.4 | `src/astronomy.cyr:68` |
| `src/astronomy.rs` | `WeatherCondition::json` | `KiranWeatherCondition` | 10.4 | `src/astronomy.cyr:68` |
| `src/astronomy.rs` | `WeatherZone::standard` | `kiran_weather_standard` | 10.4 | `src/astronomy.cyr:108` |
| `src/astronomy.rs` | `WeatherZone::with_temperature` | `kiran_weather_temperature` | 10.4 | `src/astronomy.cyr:118` |
| `src/astronomy.rs` | `WeatherZone::with_humidity` | `kiran_weather_humidity` | 10.4 | `src/astronomy.cyr:124` |
| `src/astronomy.rs` | `WeatherZone::with_wind` | `kiran_weather_wind` | 10.4 | `src/astronomy.cyr:132` |
| `src/astronomy.rs` | `WeatherZone::with_condition` | `kiran_weather_condition` | 10.4 | `src/astronomy.cyr:139` |
| `src/audio.rs` | `SoundSource` | `KiranSoundSource` | 7.1 | `src/sounds.cyr:38` |
| `src/audio.rs` | `SoundSource::json` | `kiran_sound_to_json` | 7.1 | `src/sounds.cyr:643` |
| `src/audio.rs` | `SoundSource::default` | `kiran_sound_init` | 7.1 | `src/sounds.cyr:57` |
| `src/audio.rs` | `SoundSource::new` | `kiran_sound_init` | 7.1 | `src/sounds.cyr:57` |
| `src/audio.rs` | `SoundSource::with_volume` | `kiran_sound_volume` | 7.1 | `src/sounds.cyr:85` |
| `src/audio.rs` | `SoundSource::with_looping` | `kiran_sound_looping` | 7.1 | `src/sounds.cyr:91` |
| `src/audio.rs` | `SoundSource::non_spatial` | `kiran_sound_flat` | 7.1 | `src/sounds.cyr:97` |
| `src/audio.rs` | `SoundSource::with_max_distance` | `kiran_sound_reach` | 7.1 | `src/sounds.cyr:103` |
| `src/audio.rs` | `SoundSource::with_pitch` | `kiran_sound_pitch` | 7.1 | `src/sounds.cyr:109` |
| `src/audio.rs` | `SoundSource::with_bus` | `kiran_sound_bus` | 7.1 | `src/sounds.cyr:115` |
| `src/audio.rs` | `SoundSource::fade_in` | `kiran_sound_fade_in` | 7.1 | `src/sounds.cyr:136` |
| `src/audio.rs` | `SoundSource::play` | `kiran_sound_play` | 7.1 | `src/sounds.cyr:122` |
| `src/audio.rs` | `SoundSource::fade_out` | `kiran_sound_fade_out` | 7.1 | `src/sounds.cyr:146` |
| `src/audio.rs` | `SoundSource::step_fade` | `kiran_sound_step_fade` | 7.1 | `src/sounds.cyr:167` |
| `src/audio.rs` | `SoundPool` | `KiranSoundPool` | 7.1 | `src/sounds.cyr:213` |
| `src/audio.rs` | `SoundPool::new` | `kiran_sound_pool_init` | 7.1 | `src/sounds.cyr:217` |
| `src/audio.rs` | `SoundPool::try_play` | `kiran_sound_pool_play` | 7.1 | `src/sounds.cyr:224` |
| `src/audio.rs` | `SoundPool::release` | `kiran_sound_pool_release` | 7.1 | `src/sounds.cyr:232` |
| `src/audio.rs` | `SoundPool::is_full` | `kiran_sound_pool_is_full` | 7.1 | `src/sounds.cyr:238` |
| `src/audio.rs` | `AudioListener` | `KiranAudioListener` | 7.1 | `src/sounds.cyr:432` |
| `src/audio.rs` | `AudioListener::default` | `KiranAudioListener` | 7.1 | `src/sounds.cyr:432` |
| `src/audio.rs` | `TriggerKind` | `KiranTriggerKind` | 7.1 | `src/sounds.cyr:467` |
| `src/audio.rs` | `TriggerKind::json` | `kiran_trigger_to_json` | 7.1 | `src/sounds.cyr:807` |
| `src/audio.rs` | `SoundTrigger` | `KiranSoundTrigger` | 7.1 | `src/sounds.cyr:479` |
| `src/audio.rs` | `SoundTrigger::json` | `kiran_trigger_to_json` | 7.1 | `src/sounds.cyr:807` |
| `src/audio.rs` | `SoundTrigger::on_collision` | `kiran_trigger_on_collision` | 7.1 | `src/sounds.cyr:511` |
| `src/audio.rs` | `SoundTrigger::on_action` | `kiran_trigger_on_action` | 7.1 | `src/sounds.cyr:522` |
| `src/audio.rs` | `SoundTrigger::with_volume` | `kiran_trigger_volume` | 7.1 | `src/sounds.cyr:528` |
| `src/audio.rs` | `AudioEngine` | `KiranAudio` | 7.1 | `src/mix.cyr:80` |
| `src/audio.rs` | `AudioEngine::new` | `kiran_audio_init` | 7.1 | `src/mix.cyr:134` |
| `src/audio.rs` | `AudioEngine::set_listener` | `kiran_audio_set_listener` | 7.1 | `src/mix.cyr:223` |
| `src/audio.rs` | `AudioEngine::listener` | `kiran_audio_listener` | 7.1 | `src/mix.cyr:230` |
| `src/audio.rs` | `AudioEngine::sample_rate` | `kiran_audio_sample_rate` | 7.1 | `src/mix.cyr:234` |
| `src/audio.rs` | `AudioEngine::buffer_size` | `kiran_audio_buffer_size` | 7.1 | `src/mix.cyr:238` |
| `src/audio.rs` | `AudioEngine::position_secs` | `kiran_audio_position` | 7.1 | `src/mix.cyr:242` |
| `src/audio.rs` | `AudioEngine::graph` | `kiran_audio_graph` | 7.1 | `src/mix.cyr:253` |
| `src/audio.rs` | `AudioEngine::graph_mut` | `kiran_audio_graph` | 7.1 | `src/mix.cyr:253` |
| `src/audio.rs` | `AudioEngine::advance` | `kiran_audio_advance` | 7.1 | `src/mix.cyr:248` |
| `src/audio.rs` | `AudioEngine::spatial_gain` | `kiran_audio_gain` | 7.1 | `src/sounds.cyr:438` |
| `src/audio.rs` | `AudioEngine::spatial_pan` | `kiran_audio_pan` | 7.1 | `src/sounds.cyr:453` |
| `src/audio.rs` | `AudioEngine::default` | `kiran_audio_init` | 7.1 | `src/mix.cyr:134` |
| `src/audio.rs` | `MixBus` | `KiranMixBus` | 7.1 | `src/sounds.cyr:12` |
| `src/audio.rs` | `MixBus::default` | `KiranMixBus` | 7.1 | `src/sounds.cyr:12` |
| `src/audio.rs` | `MixBus::json` | | 7.1 | `src/sounds.cyr:25` |
| `src/audio.rs` | `MixBusVolumes` | `KiranMixBusVolumes` | 7.1 | `src/sounds.cyr:246` |
| `src/audio.rs` | `MixBusVolumes::default` | `kiran_bus_init` | 7.1 | `src/sounds.cyr:253` |
| `src/audio.rs` | `MixBusVolumes::new` | `kiran_bus_init` | 7.1 | `src/sounds.cyr:253` |
| `src/audio.rs` | `MixBusVolumes::set` | `kiran_bus_set` | 7.1 | `src/sounds.cyr:274` |
| `src/audio.rs` | `MixBusVolumes::get` | `kiran_bus_get` | 7.1 | `src/sounds.cyr:284` |
| `src/audio.rs` | `MixBusVolumes::effective` | `kiran_bus_effective` | 7.1 | `src/sounds.cyr:291` |
| `src/audio.rs` | `MixBusVolumes::mute` | `kiran_bus_mute` | 7.1 | `src/sounds.cyr:298` |
| `src/audio.rs` | `SoundActionEvent` | `KiranSoundAction` | 7.1 | `src/sounds.cyr:535` |
| `src/audio.rs` | `process_sound_triggers` | `kiran_sound_triggers` | 7.1 | `src/sounds.cyr:590` |
| `src/audio.rs` | `EnvironmentSound` | `KiranEnvironmentSound` | 7.1 | `src/sounds.cyr:308` |
| `src/audio.rs` | `EnvironmentSound::json` | `kiran_environment_to_json` | 7.1 | `src/sounds.cyr:710` |
| `src/audio.rs` | `EnvironmentSoundKind` | `KiranEnvironmentKind` | 7.1 | `src/words.cyr:256` |
| `src/audio.rs` | `EnvironmentSoundKind::json` | | 7.1 | `src/words.cyr:269` |
| `src/audio.rs` | `EnvironmentSound::new` | `kiran_environment_init` | 7.1 | `src/sounds.cyr:320` |
| `src/audio.rs` | `EnvironmentSound::with_intensity` | `kiran_environment_intensity` | 7.1 | `src/sounds.cyr:337` |
| `src/audio.rs` | `EnvironmentSound::with_variation` | `kiran_environment_variation` | 7.1 | `src/sounds.cyr:343` |
| `src/audio.rs` | `EnvironmentSound::with_volume` | `kiran_environment_volume` | 7.1 | `src/sounds.cyr:349` |
| `src/audio.rs` | `MechanicalSound` | `KiranMechanicalSound` | 7.1 | `src/sounds.cyr:366` |
| `src/audio.rs` | `MechanicalSound::json` | `kiran_mechanical_to_json` | 7.1 | `src/sounds.cyr:762` |
| `src/audio.rs` | `MechanicalSoundKind` | `KiranMechanicalKind` | 7.1 | `src/words.cyr:285` |
| `src/audio.rs` | `MechanicalSoundKind::json` | | 7.1 | `src/words.cyr:296` |
| `src/audio.rs` | `MechanicalSound::new` | `kiran_mechanical_init` | 7.1 | `src/sounds.cyr:377` |
| `src/audio.rs` | `MechanicalSound::with_rpm` | `kiran_mechanical_rpm` | 7.1 | `src/sounds.cyr:392` |
| `src/audio.rs` | `MechanicalSound::with_load` | `kiran_mechanical_load` | 7.1 | `src/sounds.cyr:398` |
| `src/audio.rs` | `MechanicalSound::with_volume` | `kiran_mechanical_volume` | 7.1 | `src/sounds.cyr:404` |
| `src/biology.rs` | `Physiology` | `KiranPhysiology` | 10.3 | `src/biology.cyr:31` |
| `src/biology.rs` | `Physiology::json` | `KiranPhysiologyDef` | 10.3 | `src/biology.cyr:20` |
| `src/biology.rs` | `PhysiologyGait` | `KiranGait` | 10.3 | `src/biology.cyr:12` |
| `src/biology.rs` | `PhysiologyGait::default` | `KiranGait` | 10.3 | `src/biology.cyr:12` |
| `src/biology.rs` | `PhysiologyGait::json` | `KiranGait` | 10.3 | `src/biology.cyr:12` |
| `src/biology.rs` | `Physiology::new` | `kiran_physiology_init` | 10.3 | `src/biology.cyr:55` |
| `src/biology.rs` | `Physiology::with_gait` | `kiran_physiology_gait` | 10.3 | `src/biology.cyr:66` |
| `src/biology.rs` | `Physiology::with_speed` | `kiran_physiology_speed` | 10.3 | `src/biology.cyr:72` |
| `src/biology.rs` | `Microbe` | `KiranMicrobe` | 10.3 | `src/biology.cyr:100` |
| `src/biology.rs` | `Microbe::json` | `KiranMicrobeDef` | 10.3 | `src/biology.cyr:89` |
| `src/biology.rs` | `MicrobePhase` | `KiranMicrobePhase` | 10.3 | `src/biology.cyr:82` |
| `src/biology.rs` | `MicrobePhase::default` | `KiranMicrobePhase` | 10.3 | `src/biology.cyr:82` |
| `src/biology.rs` | `MicrobePhase::json` | `KiranMicrobePhase` | 10.3 | `src/biology.cyr:82` |
| `src/biology.rs` | `Microbe::new` | `kiran_microbe_init` | 10.3 | `src/biology.cyr:117` |
| `src/biology.rs` | `Microbe::with_growth_rate` | `kiran_microbe_rate` | 10.3 | `src/biology.cyr:129` |
| `src/biology.rs` | `MetabolicProfile` | `KiranMetabolicProfile` | 10.3 | `src/biology.cyr:139` |
| `src/biology.rs` | `MetabolicProfile::json` | `KiranMetabolicProfile` | 10.3 | `src/biology.cyr:139` |
| `src/biology.rs` | `MetabolicProfile::new` | `kiran_metabolism_init` | 10.3 | `src/biology.cyr:149` |
| `src/biology.rs` | `MetabolicProfile::is_energy_crisis` | `kiran_metabolism_in_crisis` | 10.3 | `src/biology.cyr:159` |
| `src/biology.rs` | `MetabolicProfile::is_anaerobic` | `kiran_metabolism_is_anaerobic` | 10.3 | `src/biology.cyr:164` |
| `src/biology.rs` | `MetabolicProfile::default` | `kiran_metabolism_init` | 10.3 | `src/biology.cyr:149` |
| `src/biology.rs` | `PlantState` | `KiranPlantState` | 10.3 | `src/biology.cyr:196` |
| `src/biology.rs` | `PlantState::json` | `KiranPlantStateDef` | 10.3 | `src/biology.cyr:180` |
| `src/biology.rs` | `PlantStage` | `KiranPlantStage` | 10.3 | `src/biology.cyr:172` |
| `src/biology.rs` | `PlantStage::default` | `KiranPlantStage` | 10.3 | `src/biology.cyr:172` |
| `src/biology.rs` | `PlantStage::json` | `KiranPlantStage` | 10.3 | `src/biology.cyr:172` |
| `src/biology.rs` | `PlantState::seed` | `kiran_plant_seed` | 10.3 | `src/biology.cyr:213` |
| `src/biology.rs` | `PlantState::mature` | `kiran_plant_mature` | 10.3 | `src/biology.cyr:230` |
| `src/biology.rs` | `PlantState::above_ground_mass` | `kiran_plant_above_ground_mass` | 10.3 | `src/biology.cyr:240` |
| `src/biology.rs` | `PlantState::total_mass` | `kiran_plant_total_mass` | 10.3 | `src/biology.cyr:245` |
| `src/chemistry.rs` | `ChemicalBody` | `KiranChemicalBody` | 10.3 | `src/chemistry.cyr:10` |
| `src/chemistry.rs` | `ChemicalBody::json` | `KiranChemicalBody` | 10.3 | `src/chemistry.cyr:10` |
| `src/chemistry.rs` | `ChemicalBody::new` | `kiran_chemical_init` | 10.3 | `src/chemistry.cyr:24` |
| `src/chemistry.rs` | `ChemicalBody::with_concentration` | `kiran_chemical_concentration` | 10.3 | `src/chemistry.cyr:35` |
| `src/chemistry.rs` | `ChemicalBody::with_ph` | `kiran_chemical_ph` | 10.3 | `src/chemistry.cyr:41` |
| `src/chemistry.rs` | `GeologicalBody` | `KiranGeologicalBody` | 10.3 | `src/chemistry.cyr:49` |
| `src/chemistry.rs` | `GeologicalBody::json` | `KiranGeologicalBody` | 10.3 | `src/chemistry.cyr:49` |
| `src/chemistry.rs` | `GeologicalBody::new` | `kiran_geological_init` | 10.3 | `src/chemistry.cyr:65` |
| `src/chemistry.rs` | `GeologicalBody::with_weathering` | `kiran_geological_weathering` | 10.3 | `src/chemistry.cyr:76` |
| `src/chemistry.rs` | `RadioactiveSource` | `KiranRadioactiveSource` | 10.3 | `src/chemistry.cyr:92` |
| `src/chemistry.rs` | `RadioactiveSource::json` | `KiranRadioactiveSourceDef` | 10.3 | `src/chemistry.cyr:83` |
| `src/chemistry.rs` | `RadioactiveSource::new` | `kiran_radioactive_init` | 10.3 | `src/chemistry.cyr:107` |
| `src/dynamics.rs` | `EmField` | `KiranEmField` | 10.1 | `src/dynamics.cyr:15` |
| `src/dynamics.rs` | `EmField::json` | `KiranEmField` | 10.1 | `src/dynamics.cyr:15` |
| `src/dynamics.rs` | `EmField::new` | `kiran_em_field_electric` | 10.1 | `src/dynamics.cyr:38` |
| `src/dynamics.rs` | `EmField::electric_only` | `kiran_em_field_electric` | 10.1 | `src/dynamics.cyr:38` |
| `src/dynamics.rs` | `EmField::magnetic_only` | `kiran_em_field_magnetic` | 10.1 | `src/dynamics.cyr:44` |
| `src/dynamics.rs` | `EmField::default` | `kiran_em_field_init` | 10.1 | `src/dynamics.cyr:23` |
| `src/dynamics.rs` | `MaterialBody` | `KiranMaterialBody` | 10.1 | `src/dynamics.cyr:66` |
| `src/dynamics.rs` | `MaterialBody::json` | `KiranMaterialBodyDef` | 10.1 | `src/dynamics.cyr:53` |
| `src/dynamics.rs` | `MaterialBody::new` | `kiran_material_init` | 10.1 | `src/dynamics.cyr:82` |
| `src/dynamics.rs` | `MaterialBody::steel` | `kiran_material_steel` | 10.1 | `src/dynamics.cyr:96` |
| `src/dynamics.rs` | `MaterialBody::aluminum` | `kiran_material_aluminum` | 10.1 | `src/dynamics.cyr:101` |
| `src/dynamics.rs` | `MaterialBody::is_yielded` | `kiran_material_is_yielded` | 10.1 | `src/dynamics.cyr:106` |
| `src/dynamics.rs` | `MaterialBody::is_failed` | `kiran_material_is_failed` | 10.1 | `src/dynamics.cyr:110` |
| `src/dynamics.rs` | `ThermalBody` | `KiranThermalBody` | 10.1 | `src/dynamics.cyr:139` |
| `src/dynamics.rs` | `ThermalBody::json` | `KiranThermalBodyDef` | 10.1 | `src/dynamics.cyr:122` |
| `src/dynamics.rs` | `ThermalPhase` | `KiranThermalPhase` | 10.1 | `src/dynamics.cyr:117` |
| `src/dynamics.rs` | `ThermalPhase::json` | `KiranThermalPhase` | 10.1 | `src/dynamics.cyr:117` |
| `src/dynamics.rs` | `ThermalBody::new` | `kiran_thermal_init` | 10.1 | `src/dynamics.cyr:162` |
| `src/dynamics.rs` | `ThermalBody::with_phase` | `kiran_thermal_phase` | 10.1 | `src/dynamics.cyr:176` |
| `src/dynamics.rs` | `ThermalBody::apply_heat` | `kiran_thermal_heat` | 10.1 | `src/dynamics.cyr:342` |
| `src/dynamics.rs` | `AeroSurface` | `KiranAeroSurface` | 10.1 | `src/dynamics.cyr:383` |
| `src/dynamics.rs` | `AeroSurface::json` | `KiranAeroSurfaceDef` | 10.1 | `src/dynamics.cyr:371` |
| `src/dynamics.rs` | `AeroSurface::new` | `kiran_aero_init` | 10.1 | `src/dynamics.cyr:394` |
| `src/dynamics.rs` | `AeroSurface::with_oswald` | `kiran_aero_oswald` | 10.1 | `src/dynamics.cyr:406` |
| `src/dynamics.rs` | `AeroSurface::with_aoa` | `kiran_aero_angle` | 10.1 | `src/dynamics.cyr:412` |
| `src/fluids.rs` | `FluidEmitter` | `KiranFluidEmitter` | 6.3 | `src/fluids.cyr:33` |
| `src/fluids.rs` | `FluidEmitter::json` | `KiranFluidEmitterDef` | 6.3 | `src/fluids.cyr:20` |
| `src/fluids.rs` | `FluidEmitter::new` | `kiran_fluid_emitter_init` | 6.3 | `src/fluids.cyr:95` |
| `src/fluids.rs` | `FluidEmitter::with_rate` | `kiran_fluid_emitter_rate` | 6.3 | `src/fluids.cyr:115` |
| `src/fluids.rs` | `FluidEmitter::with_velocity` | `kiran_fluid_emitter_velocity` | 6.3 | `src/fluids.cyr:122` |
| `src/fluids.rs` | `FluidEmitter::with_spread` | `kiran_fluid_emitter_spread` | 6.3 | `src/fluids.cyr:131` |
| `src/fluids.rs` | `FluidEmitter::with_max_particles` | `kiran_fluid_emitter_most` | 6.3 | `src/fluids.cyr:138` |
| `src/fluids.rs` | `FluidEmitter::particles_to_emit` | `kiran_fluid_emitter_due` | 6.3 | `src/fluids.cyr:188` |
| `src/fluids.rs` | `FluidBody` | `KiranFluidBody` | 6.3 | `src/fluids.cyr:49` |
| `src/fluids.rs` | `FluidBody::json` | `KiranFluidBodyDef` | 6.3 | `src/fluids.cyr:40` |
| `src/fluids.rs` | `FluidBody::new` | `kiran_fluid_body_init` | 6.3 | `src/fluids.cyr:195` |
| `src/fluids.rs` | `FluidBody::with_drag` | `kiran_fluid_body_drag` | 6.3 | `src/fluids.cyr:211` |
| `src/fluids.rs` | `FluidBody::compute_buoyancy` | `kiran_fluid_body_buoyancy` | 6.3 | `src/fluids.cyr:225` |
| `src/fluids.rs` | `FluidSimulation` | `KiranFluid` | 6.3 | `src/fluids.cyr:63` |
| `src/fluids.rs` | `FluidSimulation::new` | `kiran_fluid_init` | 6.3 | `src/fluids.cyr:327` |
| `src/fluids.rs` | `FluidSimulation::water_2d` | `kiran_fluid_water_2d` | 6.3 | `src/fluids.cyr:350` |
| `src/fluids.rs` | `FluidSimulation::step` | `kiran_fluid_advance` | 6.3 | `src/fluids.cyr:580` |
| `src/fluids.rs` | `FluidSimulation::particle_count` | `kiran_fluid_count` | 6.3 | `src/fluids.cyr:405` |
| `src/fluids.rs` | `FluidSimulation::add_particle` | `kiran_fluid_add` | 6.3 | `src/fluids.cyr:445` |
| `src/fluids.rs` | `FluidSimulation::clear` | `kiran_fluid_clear` | 6.3 | `src/fluids.cyr:464` |
| `src/fluids.rs` | `step_fluid_simulation` | `kiran_fluid_step` | 6.3 | `src/fluids.cyr:601` |
| `src/gizmos.rs` | `GizmoCommand` | `KiranGizmo` | 5.3 | `src/gizmos.cyr:22` |
| `src/gizmos.rs` | `Gizmos` | `KiranGizmos` | 5.3 | `src/gizmos.cyr:32` |
| `src/gizmos.rs` | `Gizmos::default` | `kiran_gizmos_init` | 5.3 | `src/gizmos.cyr:36` |
| `src/gizmos.rs` | `Gizmos::new` | `kiran_gizmos_init` | 5.3 | `src/gizmos.cyr:36` |
| `src/gizmos.rs` | `Gizmos::line` | `kiran_gizmos_line` | 5.3 | `src/gizmos.cyr:88` |
| `src/gizmos.rs` | `Gizmos::draw_box` | `kiran_gizmos_box` | 5.3 | `src/gizmos.cyr:98` |
| `src/gizmos.rs` | `Gizmos::sphere` | `kiran_gizmos_sphere` | 5.3 | `src/gizmos.cyr:108` |
| `src/gizmos.rs` | `Gizmos::ray` | `kiran_gizmos_ray` | 5.3 | `src/gizmos.cyr:118` |
| `src/gizmos.rs` | `Gizmos::point` | `kiran_gizmos_point` | 5.3 | `src/gizmos.cyr:130` |
| `src/gizmos.rs` | `Gizmos::commands` | `kiran_gizmo` | 5.3 | `src/gizmos.cyr:59` |
| `src/gizmos.rs` | `Gizmos::len` | `kiran_gizmos_count` | 5.3 | `src/gizmos.cyr:54` |
| `src/gizmos.rs` | `Gizmos::is_empty` | `kiran_gizmos_count` | 5.3 | `src/gizmos.cyr:54` |
| `src/gizmos.rs` | `Gizmos::clear` | `kiran_gizmos_clear` | 5.3 | `src/gizmos.cyr:67` |
| `src/gpu.rs` | `TextureFilter` | `KiranFilter` | 8.2 | `src/filters.cyr:20` |
| `src/gpu.rs` | `TextureFilter::json` | `KiranFilter` | 8.2 | `src/filters.cyr:20` |
| `src/gpu.rs` | `TextureProcessor` | `KiranFilters` | 8.2 | `src/filters.cyr:44` |
| `src/gpu.rs` | `TextureProcessor::default` | `kiran_filters_init` | 8.2 | `src/filters.cyr:52` |
| `src/gpu.rs` | `TextureProcessor::json` | `kiran_filters_to_json` | 8.2 | `src/filters.cyr:172` |
| `src/gpu.rs` | `TextureProcessor::new` | `kiran_filters_init` | 8.2 | `src/filters.cyr:52` |
| `src/gpu.rs` | `TextureProcessor::push` | `kiran_filters_add` | 8.2 | `src/filters.cyr:133` |
| `src/gpu.rs` | `TextureProcessor::len` | `kiran_filters_count` | 8.2 | `src/filters.cyr:158` |
| `src/gpu.rs` | `TextureProcessor::is_empty` | `kiran_filters_is_empty` | 8.2 | `src/filters.cyr:161` |
| `src/gpu.rs` | `TextureProcessor::apply` | `kiran_filters_apply` | 8.2 | `src/filters.cyr:268` |
| `src/gpu.rs` | `ColorGrading` | `KiranColorGrading` | 8.2 | `src/grading.cyr:14` |
| `src/gpu.rs` | `ColorGrading::json` | `KiranColorGrading` | 8.2 | `src/grading.cyr:14` |
| `src/gpu.rs` | `ColorGrading::default` | `kiran_grading_init` | 8.2 | `src/grading.cyr:27` |
| `src/gpu.rs` | `ColorGrading::neutral` | `kiran_grading_init` | 8.2 | `src/grading.cyr:27` |
| `src/gpu.rs` | `ColorGrading::apply` | `kiran_grading_apply` | 8.2 | `src/tones.cyr:26` |
| `src/gpu.rs` | `ColorGrading::is_neutral` | `kiran_grading_is_neutral` | 8.2 | `src/grading.cyr:41` |
| `src/gpu.rs` | `FrameHistogram` | `KiranFrameHistogram` | 8.2 | `src/tones.cyr:46` |
| `src/gpu.rs` | `FrameHistogram::from_buffer` | `kiran_histogram_of` | 8.2 | `src/tones.cyr:62` |
| `src/gpu.rs` | `FrameHistogram::average_luminance` | `kiran_histogram_average` | 8.2 | `src/tones.cyr:80` |
| `src/gpu.rs` | `FrameHistogram::is_underexposed` | `kiran_histogram_is_underexposed` | 8.2 | `src/tones.cyr:95` |
| `src/gpu.rs` | `FrameHistogram::is_overexposed` | `kiran_histogram_is_overexposed` | 8.2 | `src/tones.cyr:99` |
| `src/gpu.rs` | `SooratRenderer` | `KiranSooratRenderer` | 8.1 | `src/soorat.cyr:70` |
| `src/gpu.rs` | `SooratRenderer::new` | `kiran_soorat_init` | 8.1 | `src/soorat.cyr:89` |
| `src/gpu.rs` | `SooratRenderer::clear_color` | `kiran_soorat_clear_color` | 8.1 | `src/soorat.cyr:149` |
| `src/gpu.rs` | `SooratRenderer::sprite_count` | `kiran_soorat_sprite_count` | 8.1 | `src/soorat.cyr:156` |
| `src/gpu.rs` | `SooratRenderer::frame_count` | `kiran_soorat_frame_count` | 8.1 | `src/soorat.cyr:164` |
| `src/gpu.rs` | `SooratRenderer::camera` | `kiran_soorat_camera` | 8.1 | `src/soorat.cyr:168` |
| `src/gpu.rs` | `SooratRenderer::sprite_batch` | `kiran_soorat_sprites` | 8.1 | `src/soorat.cyr:160` |
| `src/gpu.rs` | `SooratRenderer::mesh_queue` | `kiran_soorat_mesh` | 8.1 | `src/soorat.cyr:180` |
| `src/gpu.rs` | `SooratRenderer::mesh_count` | `kiran_soorat_mesh_count` | 8.1 | `src/soorat.cyr:176` |
| `src/gpu.rs` | `SooratRenderer::config` | `kiran_soorat_config` | 8.1 | `src/soorat.cyr:145` |
| `src/gpu.rs` | `SooratRenderer::default` | `kiran_soorat_init` | 8.1 | `src/soorat.cyr:89` |
| `src/input.rs` | `KeyCode` | `KiranKey` | 5.1 | `src/input.cyr:19` |
| `src/input.rs` | `KeyCode::json` | `KiranKey` | 5.1 | `src/input.cyr:19` |
| `src/input.rs` | `MouseButton` | `KiranMouseButton` | 5.1 | `src/input.cyr:48` |
| `src/input.rs` | `MouseButton::json` | `KiranMouseButton` | 5.1 | `src/input.cyr:48` |
| `src/input.rs` | `GamepadButton` | `KiranGamepadButton` | 5.1 | `src/input.cyr:56` |
| `src/input.rs` | `GamepadButton::json` | `KiranGamepadButton` | 5.1 | `src/input.cyr:56` |
| `src/input.rs` | `GamepadAxis` | `KiranGamepadAxis` | 5.1 | `src/input.cyr:66` |
| `src/input.rs` | `GamepadAxis::json` | `KiranGamepadAxis` | 5.1 | `src/input.cyr:66` |
| `src/input.rs` | `InputEvent` | `KiranInputEvent` | 5.1 | `src/input.cyr:103` |
| `src/input.rs` | `InputEvent::json` | `KiranInputEvent` | 5.1 | `src/input.cyr:103` |
| `src/input.rs` | `TouchPhase` | `KiranTouchPhase` | 5.1 | `src/input.cyr:74` |
| `src/input.rs` | `TouchPhase::json` | `KiranTouchPhase` | 5.1 | `src/input.cyr:74` |
| `src/input.rs` | `ActionName` | `KiranAction` | 5.1 | `src/actions.cyr:25` |
| `src/input.rs` | `InputBinding` | `KiranInputBinding` | 5.1 | `src/actions.cyr:10` |
| `src/input.rs` | `InputBinding::json` | `KiranInputBinding` | 5.1 | `src/actions.cyr:10` |
| `src/input.rs` | `ActionMap` | `KiranActions` | 5.1 | `src/actions.cyr:29` |
| `src/input.rs` | `ActionMap::default` | `kiran_actions_init` | 5.1 | `src/actions.cyr:37` |
| `src/input.rs` | `ActionMap::json` | `kiran_actions_to_json` | 5.1 | `src/actions.cyr:242` |
| `src/input.rs` | `ActionMap::new` | `kiran_actions_init` | 5.1 | `src/actions.cyr:37` |
| `src/input.rs` | `ActionMap::bind` | `kiran_actions_bind` | 5.1 | `src/actions.cyr:101` |
| `src/input.rs` | `ActionMap::is_action_pressed` | `kiran_is_action_pressed` | 5.1 | `src/actions.cyr:181` |
| `src/input.rs` | `ActionMap::is_action_just_pressed` | `kiran_is_action_just_pressed` | 5.1 | `src/actions.cyr:194` |
| `src/input.rs` | `ActionMap::action_axis` | `kiran_action_axis` | 5.1 | `src/actions.cyr:208` |
| `src/input.rs` | `ActionMap::action_count` | `kiran_action_count` | 5.1 | `src/actions.cyr:148` |
| `src/input.rs` | `InputState` | `KiranInput` | 5.1 | `src/input.cyr:185` |
| `src/input.rs` | `InputState::default` | `kiran_input_init` | 5.1 | `src/input.cyr:226` |
| `src/input.rs` | `InputState::new` | `kiran_input_init` | 5.1 | `src/input.cyr:226` |
| `src/input.rs` | `InputState::process_event` | `kiran_input_process` | 5.1 | `src/input.cyr:344` |
| `src/input.rs` | `InputState::is_key_pressed` | `kiran_is_key_pressed` | 5.1 | `src/input.cyr:426` |
| `src/input.rs` | `InputState::is_key_just_pressed` | `kiran_is_key_just_pressed` | 5.1 | `src/input.cyr:430` |
| `src/input.rs` | `InputState::is_key_just_released` | `kiran_is_key_just_released` | 5.1 | `src/input.cyr:434` |
| `src/input.rs` | `InputState::is_mouse_button_pressed` | `kiran_is_mouse_button_pressed` | 5.1 | `src/input.cyr:439` |
| `src/input.rs` | `InputState::is_mouse_button_just_pressed` | `kiran_is_mouse_button_just_pressed` | 5.1 | `src/input.cyr:443` |
| `src/input.rs` | `InputState::is_mouse_button_just_released` | `kiran_is_mouse_button_just_released` | 5.1 | `src/input.cyr:449` |
| `src/input.rs` | `InputState::mouse_position` | `kiran_mouse_position` | 5.1 | `src/input.cyr:481` |
| `src/input.rs` | `InputState::is_gamepad_button_pressed` | `kiran_is_gamepad_button_pressed` | 5.1 | `src/input.cyr:456` |
| `src/input.rs` | `InputState::is_gamepad_button_just_pressed` | `kiran_is_gamepad_button_just_pressed` | 5.1 | `src/input.cyr:460` |
| `src/input.rs` | `InputState::is_gamepad_button_just_released` | `kiran_is_gamepad_button_just_released` | 5.1 | `src/input.cyr:466` |
| `src/input.rs` | `InputState::gamepad_axis` | `kiran_gamepad_axis` | 5.1 | `src/input.cyr:473` |
| `src/input.rs` | `InputState::mouse_delta` | `kiran_mouse_delta` | 5.1 | `src/input.cyr:487` |
| `src/input.rs` | `InputState::scroll_delta` | `kiran_scroll_delta` | 5.1 | `src/input.cyr:492` |
| `src/input.rs` | `InputState::touches` | `kiran_touch_count` | 5.1 | `src/input.cyr:500` |
| `src/input.rs` | `InputState::text_input` | `kiran_text_input` | 5.1 | `src/input.cyr:524` |
| `src/input.rs` | `InputState::is_cursor_locked` | `kiran_is_cursor_locked` | 5.1 | `src/input.cyr:529` |
| `src/input.rs` | `InputState::set_context` | `kiran_input_set_context` | 5.1 | `src/input.cyr:535` |
| `src/input.rs` | `InputState::clear_frame` | `kiran_input_clear_frame` | 5.1 | `src/input.cyr:386` |
| `src/job.rs` | `JobPool` | `KiranJobs` | 3.2 | `src/jobs.cyr:16` |
| `src/job.rs` | `JobPool::new` | `kiran_jobs_init` | 3.2 | `src/jobs.cyr:168` |
| `src/job.rs` | `JobPool::auto` | `kiran_cores` | 3.2 | `src/jobs.cyr:60` |
| `src/job.rs` | `JobPool::submit` | `kiran_jobs_submit` | 3.2 | `src/jobs.cyr:245` |
| `src/job.rs` | `JobPool::scope` | `kiran_jobs_scope` | 3.2 | `src/jobs.cyr:354` |
| `src/job.rs` | `JobPool::worker_count` | `kiran_jobs_threads` | 3.2 | `src/jobs.cyr:234` |
| `src/lore.rs` | `CultureProfile` | `KiranCultureProfile` | 10.4 | `src/lore.cyr:13` |
| `src/lore.rs` | `CultureProfile::json` | `KiranCultureProfile` | 10.4 | `src/lore.cyr:13` |
| `src/lore.rs` | `CultureProfile::new` | `kiran_culture_init` | 10.4 | `src/lore.cyr:33` |
| `src/lore.rs` | `CultureProfile::with_era` | `kiran_culture_era` | 10.4 | `src/lore.cyr:46` |
| `src/lore.rs` | `StochasticSource` | `KiranStochasticSource` | 10.4 | `src/lore.cyr:67` |
| `src/lore.rs` | `StochasticSource::json` | `KiranStochasticSourceDef` | 10.4 | `src/lore.cyr:57` |
| `src/lore.rs` | `StochasticSource::uniform` | `kiran_stochastic_uniform` | 10.4 | `src/lore.cyr:92` |
| `src/lore.rs` | `StochasticSource::normal` | `kiran_stochastic_normal` | 10.4 | `src/lore.cyr:99` |
| `src/lore.rs` | `StochasticSource::poisson` | `kiran_stochastic_poisson` | 10.4 | `src/lore.cyr:105` |
| `src/media.rs` | `MediaSource` | `KiranMediaSource` | 7.4 | `src/media.cyr:35` |
| `src/media.rs` | `MediaSource::json` | `kiran_media_to_json` | 7.4 | `src/media.cyr:131` |
| `src/media.rs` | `PlaybackState` | `KiranPlaybackState` | 7.4 | `src/media.cyr:10` |
| `src/media.rs` | `PlaybackState::default` | `KiranPlaybackState` | 7.4 | `src/media.cyr:10` |
| `src/media.rs` | `PlaybackState::json` | | 7.4 | `src/media.cyr:23` |
| `src/media.rs` | `MediaSource::new` | `kiran_media_init` | 7.4 | `src/media.cyr:54` |
| `src/media.rs` | `MediaSource::with_volume` | `kiran_media_volume` | 7.4 | `src/media.cyr:71` |
| `src/media.rs` | `MediaSource::with_looping` | `kiran_media_looping` | 7.4 | `src/media.cyr:79` |
| `src/media.rs` | `MediaSource::is_playing` | `kiran_media_is_playing` | 7.4 | `src/media.cyr:106` |
| `src/nav.rs` | `NavAgent` | `KiranNavAgent` | 6.4 | `src/nav.cyr:24` |
| `src/nav.rs` | `NavAgent::new` | `kiran_nav_agent_init` | 6.4 | `src/nav.cyr:53` |
| `src/nav.rs` | `NavAgent::set_path` | `kiran_nav_agent_set_path` | 6.4 | `src/nav.cyr:65` |
| `src/nav.rs` | `NavAgent::stop` | `kiran_nav_agent_stop` | 6.4 | `src/nav.cyr:95` |
| `src/nav.rs` | `NavAgent::current_target` | `kiran_nav_agent_target` | 6.4 | `src/nav.cyr:103` |
| `src/nav.rs` | `NavAgent::step` | `kiran_nav_agent_step` | 6.4 | `src/nav.cyr:192` |
| `src/nav.rs` | `NavAgent::remaining_waypoints` | `kiran_nav_agent_remaining` | 6.4 | `src/nav.cyr:112` |
| `src/nav.rs` | `request_grid_path` | `kiran_nav_request_grid` | 6.4 | `src/nav.cyr:215` |
| `src/net.rs` | `NodeId` | | 9.1 | `src/net.cyr:23` |
| `src/net.rs` | `NetRole` | `KiranNetRole` | 9.1 | `src/net.cyr:29` |
| `src/net.rs` | `NetRole::default` | `kiran_net_client` | 9.1 | `src/net.cyr:634` |
| `src/net.rs` | `NetRole::json` | `KIRAN_NET_ROLE_NAMES` | 9.1 | `src/net_text.cyr:22` |
| `src/net.rs` | `NetOwner` | `KiranNetOwner` | 9.1 | `src/net.cyr:105` |
| `src/net.rs` | `NetOwner::json` | `kiran_net_owner_drop` | 9.1 | `src/net.cyr:115` |
| `src/net.rs` | `Replicated` | `KiranReplicated` | 9.1 | `src/net.cyr:111` |
| `src/net.rs` | `Replicated::default` | `kiran_replicated_init` | 9.1 | `src/net.cyr:147` |
| `src/net.rs` | `Reliability` | `KiranReliability` | 9.1 | `src/net.cyr:38` |
| `src/net.rs` | `Reliability::json` | `KIRAN_RELIABILITY_NAMES` | 9.1 | `src/net_text.cyr:24` |
| `src/net.rs` | `NetMessage` | `KiranNetMessage` | 9.1 | `src/net.cyr:85` |
| `src/net.rs` | `NetMessage::json` | | 9.1 | `src/net_text.cyr:20` |
| `src/net.rs` | `StateSnapshot` | `KiranStateSnapshot` | 9.1 | `src/net.cyr:65` |
| `src/net.rs` | `StateSnapshot::json` | `kiran_net_body_to_json` | 9.1 | `src/net_text.cyr:109` |
| `src/net.rs` | `EntityState` | `KiranEntityState` | 9.1 | `src/net.cyr:61` |
| `src/net.rs` | `EntityState::json` | | 9.1 | `src/net_text.cyr:35` |
| `src/net.rs` | `StateDelta` | `KiranStateDelta` | 9.1 | `src/net.cyr:70` |
| `src/net.rs` | `StateDelta::json` | `kiran_net_body_to_json` | 9.1 | `src/net_text.cyr:109` |
| `src/net.rs` | `InputMessage` | `KiranInputMessage` | 9.1 | `src/net.cyr:74` |
| `src/net.rs` | `InputMessage::json` | `kiran_net_body_to_json` | 9.1 | `src/net_text.cyr:109` |
| `src/net.rs` | `NetState` | `KiranNetState` | 9.1 | `src/net.cyr:97` |
| `src/net.rs` | `NetState::new` | `kiran_net_state_init` | 9.1 | `src/net.cyr:617` |
| `src/net.rs` | `NetState::server` | `kiran_net_server` | 9.1 | `src/net.cyr:629` |
| `src/net.rs` | `NetState::client` | `kiran_net_client` | 9.1 | `src/net.cyr:634` |
| `src/net.rs` | `NetState::add_peer` | `kiran_net_add_peer` | 9.1 | `src/net.cyr:668` |
| `src/net.rs` | `NetState::remove_peer` | `kiran_net_remove_peer` | 9.1 | `src/net.cyr:678` |
| `src/net.rs` | `NetState::peer_count` | `kiran_net_peer_count` | 9.1 | `src/net.cyr:687` |
| `src/net.rs` | `NetState::peers` | `kiran_net_peer` | 9.1 | `src/net.cyr:690` |
| `src/net.rs` | `NetState::send` | `kiran_net_send` | 9.1 | `src/net.cyr:519` |
| `src/net.rs` | `NetState::drain_outbox` | `kiran_net_drain_outbox` | 9.1 | `src/net.cyr:529` |
| `src/net.rs` | `NetState::receive` | `kiran_net_receive` | 9.1 | `src/net.cyr:546` |
| `src/net.rs` | `NetState::drain_inbox` | `kiran_net_drain_inbox` | 9.1 | `src/net.cyr:567` |
| `src/net.rs` | `NetState::advance_tick` | `kiran_net_advance_tick` | 9.1 | `src/net.cyr:698` |
| `src/net.rs` | `NetState::relay` | `kiran_net_relay` | 9.1 | `src/net.cyr:714` |
| `src/net.rs` | `NetState::broadcast_via_relay` | `kiran_net_broadcast_via_relay` | 9.1 | `src/net.cyr:721` |
| `src/net.rs` | `NetState::is_server` | `kiran_net_is_server` | 9.1 | `src/net.cyr:704` |
| `src/net.rs` | `NetState::is_client` | `kiran_net_is_client` | 9.1 | `src/net.cyr:707` |
| `src/net.rs` | `TaggedMessage` | `KiranTaggedMessage` | 9.1 | `src/net_channel.cyr:19` |
| `src/net.rs` | `TaggedMessage::json` | `kiran_tagged_message_to_json` | 9.1 | `src/net_channel.cyr:253` |
| `src/net.rs` | `ReliableChannel` | `KiranReliableChannel` | 9.1 | `src/net_channel.cyr:26` |
| `src/net.rs` | `ReliableChannel::default` | `kiran_channel_init` | 9.1 | `src/net_channel.cyr:41` |
| `src/net.rs` | `ReliableChannel::new` | `kiran_channel_init` | 9.1 | `src/net_channel.cyr:41` |
| `src/net.rs` | `ReliableChannel::send` | `kiran_channel_send` | 9.1 | `src/net_channel.cyr:86` |
| `src/net.rs` | `ReliableChannel::ack` | `kiran_channel_ack` | 9.1 | `src/net_channel.cyr:120` |
| `src/net.rs` | `ReliableChannel::pending_retransmit` | `kiran_channel_pending` | 9.1 | `src/net_channel.cyr:131` |
| `src/net.rs` | `ReliableChannel::receive` | `kiran_channel_receive` | 9.1 | `src/net_channel.cyr:145` |
| `src/net.rs` | `ReliableChannel::pending_count` | `kiran_channel_pending_count` | 9.1 | `src/net_channel.cyr:138` |
| `src/net.rs` | `ReliableChannel::trim_received` | `kiran_channel_trim` | 9.1 | `src/net_channel.cyr:184` |
| `src/net.rs` | `InterestArea` | `KiranInterestArea` | 9.1 | `src/net_sync.cyr:18` |
| `src/net.rs` | `InterestArea::new` | `kiran_interest_area_init` | 9.1 | `src/net_sync.cyr:22` |
| `src/net.rs` | `InterestArea::contains` | `kiran_interest_area_contains` | 9.1 | `src/net_sync.cyr:65` |
| `src/net.rs` | `build_snapshot_filtered` | `kiran_snapshot_build_near` | 9.1 | `src/net_sync.cyr:116` |
| `src/net.rs` | `build_snapshot` | `kiran_snapshot_build` | 9.1 | `src/net_sync.cyr:111` |
| `src/net.rs` | `build_delta` | `kiran_delta_build` | 9.1 | `src/net_sync.cyr:180` |
| `src/net.rs` | `apply_snapshot` | `kiran_snapshot_apply` | 9.1 | `src/net_sync.cyr:243` |
| `src/net.rs` | `NetInterpolation` | `KiranNetInterpolation` | 9.1 | `src/net_sync.cyr:261` |
| `src/net.rs` | `NetInterpolation::default` | `kiran_net_interpolation_init` | 9.1 | `src/net_sync.cyr:272` |
| `src/net.rs` | `NetInterpolation::set_target` | `kiran_net_interpolation_target` | 9.1 | `src/net_sync.cyr:298` |
| `src/net.rs` | `NetInterpolation::advance` | `kiran_net_interpolation_advance` | 9.1 | `src/net_sync.cyr:312` |
| `src/net.rs` | `NetInterpolation::current` | `kiran_net_interpolation_current` | 9.1 | `src/net_sync.cyr:360` |
| `src/net.rs` | `NetInterpolation::is_complete` | `kiran_net_interpolation_is_complete` | 9.1 | `src/net_sync.cyr:322` |
| `src/net.rs` | `apply_snapshot_interpolated` | `kiran_snapshot_apply_smoothly` | 9.1 | `src/net_sync.cyr:412` |
| `src/net.rs` | `step_interpolation` | `kiran_interpolation_step` | 9.1 | `src/net_sync.cyr:437` |
| `src/net.rs` | `PredictionBuffer` | `KiranPredictionBuffer` | 9.1 | `src/net_sync.cyr:463` |
| `src/net.rs` | `PredictionBuffer::new` | `kiran_prediction_init` | 9.1 | `src/net_sync.cyr:467` |
| `src/net.rs` | `PredictionBuffer::record` | `kiran_prediction_record` | 9.1 | `src/net_sync.cyr:495` |
| `src/net.rs` | `PredictionBuffer::at_tick` | `kiran_prediction_at` | 9.1 | `src/net_sync.cyr:541` |
| `src/net.rs` | `PredictionBuffer::check_prediction` | `kiran_prediction_check` | 9.1 | `src/net_sync.cyr:553` |
| `src/net.rs` | `PredictionBuffer::discard_before` | `kiran_prediction_discard_before` | 9.1 | `src/net_sync.cyr:580` |
| `src/net.rs` | `PredictionBuffer::len` | `kiran_prediction_count` | 9.1 | `src/net_sync.cyr:593` |
| `src/net.rs` | `PredictionBuffer::is_empty` | `kiran_prediction_count` | 9.1 | `src/net_sync.cyr:593` |
| `src/net.rs` | `ClockSync` | `KiranClockSync` | 9.1 | `src/net_sync.cyr:602` |
| `src/net.rs` | `ClockSync::default` | `kiran_clock_sync_init` | 9.1 | `src/net_sync.cyr:606` |
| `src/net.rs` | `ClockSync::new` | `kiran_clock_sync_init` | 9.1 | `src/net_sync.cyr:606` |
| `src/net.rs` | `ClockSync::record_sample` | `kiran_clock_sync_sample` | 9.1 | `src/net_sync.cyr:637` |
| `src/net.rs` | `ClockSync::to_server_time` | `kiran_clock_sync_there` | 9.1 | `src/net_sync.cyr:667` |
| `src/net.rs` | `ClockSync::to_local_time` | `kiran_clock_sync_here` | 9.1 | `src/net_sync.cyr:675` |
| `src/net.rs` | `serialize_component` | `kiran_net_component_to_json` | 9.1 | `src/net_text.cyr:282` |
| `src/net.rs` | `apply_replicated_component` | `kiran_net_component_from_json` | 9.1 | `src/net_text.cyr:293` |
| `src/net.rs` | `apply_delta` | `kiran_delta_apply` | 9.1 | `src/net_sync.cyr:248` |
| `src/personality.rs` | `Personality` | `KiranPersonality` | 10.2 | `src/behavior.cyr:21` |
| `src/personality.rs` | `Personality::new` | `kiran_personality_init` | 10.2 | `src/behavior.cyr:49` |
| `src/personality.rs` | `Personality::set_trait` | `kiran_personality_trait` | 10.2 | `src/behavior.cyr:59` |
| `src/personality.rs` | `Personality::dominant_emotion` | `kiran_personality_dominant` | 10.2 | `src/behavior.cyr:79` |
| `src/personality.rs` | `Personality::stimulate` | `kiran_personality_stimulate` | 10.2 | `src/behavior.cyr:101` |
| `src/personality.rs` | `Personality::decay_mood` | `kiran_personality_decay` | 10.2 | `src/behavior.cyr:109` |
| `src/personality.rs` | `Personality::emotional_intensity` | `kiran_personality_intensity` | 10.2 | `src/behavior.cyr:85` |
| `src/personality.rs` | `Personality::compose_prompt` | `kiran_personality_prompt` | 10.2 | `src/behavior.cyr:183` |
| `src/personality.rs` | `MoodStimulus` | `KiranMoodStimulus` | 10.2 | `src/behavior.cyr:125` |
| `src/personality.rs` | `process_mood_stimuli` | `kiran_moods_stir` | 10.2 | `src/behavior.cyr:133` |
| `src/personality.rs` | `decay_all_moods` | `kiran_moods_decay` | 10.2 | `src/behavior.cyr:150` |
| `src/personality.rs` | `Cognition` | `KiranCognition` | 10.2 | `src/cognition.cyr:12` |
| `src/personality.rs` | `Cognition::new` | `kiran_cognition_init` | 10.2 | `src/cognition.cyr:19` |
| `src/personality.rs` | `Cognition::decision_time` | `kiran_decision_time` | 10.2 | `src/cognition.cyr:34` |
| `src/personality.rs` | `Cognition::movement_time` | `kiran_movement_time` | 10.2 | `src/cognition.cyr:69` |
| `src/personality.rs` | `Cognition::retention` | `kiran_retention` | 10.2 | `src/cognition.cyr:97` |
| `src/personality.rs` | `Cognition::default` | `kiran_cognition_init` | 10.2 | `src/cognition.cyr:19` |
| `src/personality.rs` | `NeuralState` | `KiranNeuralState` | 10.2 | `src/brain.cyr:13` |
| `src/personality.rs` | `NeuralState::new` | `kiran_neural_init` | 10.2 | `src/brain.cyr:29` |
| `src/personality.rs` | `NeuralState::default` | `kiran_neural_init` | 10.2 | `src/brain.cyr:29` |
| `src/personality.rs` | `CreatureBehavior` | `KiranCreature` | 10.2 | `src/creatures.cyr:40` |
| `src/personality.rs` | `CreatureBehavior::new` | `kiran_creature_init` | 10.2 | `src/creatures.cyr:63` |
| `src/personality.rs` | `CreatureBehavior::default` | `kiran_creature_init` | 10.2 | `src/creatures.cyr:63` |
| `src/physics.rs` | `RigidBody` | `KiranBody` | 6.1 | `src/bodies.cyr:17` |
| `src/physics.rs` | `RigidBody::dynamic` | `kiran_body_dynamic` | 6.1 | `src/bodies.cyr:50` |
| `src/physics.rs` | `RigidBody::fixed` | `kiran_body_fixed` | 6.1 | `src/bodies.cyr:54` |
| `src/physics.rs` | `RigidBody::kinematic` | `kiran_body_kinematic` | 6.1 | `src/bodies.cyr:58` |
| `src/physics.rs` | `RigidBody::with_damping` | `kiran_body_damp` | 6.1 | `src/bodies.cyr:62` |
| `src/physics.rs` | `RigidBody::with_fixed_rotation` | `kiran_body_upright` | 6.1 | `src/bodies.cyr:70` |
| `src/physics.rs` | `RigidBody::with_gravity_scale` | `kiran_body_gravity` | 6.1 | `src/bodies.cyr:77` |
| `src/physics.rs` | `Collider` | `KiranCollider` | 6.1 | `src/bodies.cyr:26` |
| `src/physics.rs` | `Collider::ball` | `kiran_collider_ball` | 6.1 | `src/bodies.cyr:96` |
| `src/physics.rs` | `Collider::cuboid` | `kiran_collider_box` | 6.1 | `src/bodies.cyr:102` |
| `src/physics.rs` | `Collider::capsule` | `kiran_collider_capsule` | 6.1 | `src/bodies.cyr:108` |
| `src/physics.rs` | `Collider::segment` | `kiran_collider_segment` | 6.1 | `src/bodies.cyr:114` |
| `src/physics.rs` | `Collider::convex_hull` | `kiran_collider_hull` | 6.1 | `src/bodies.cyr:121` |
| `src/physics.rs` | `Collider::with_material` | `kiran_collider_material` | 6.1 | `src/bodies.cyr:138` |
| `src/physics.rs` | `Collider::with_offset` | `kiran_collider_offset` | 6.1 | `src/bodies.cyr:145` |
| `src/physics.rs` | `Collider::sensor` | `kiran_collider_sensor` | 6.1 | `src/bodies.cyr:152` |
| `src/physics.rs` | `Collider::with_mass` | `kiran_collider_mass` | 6.1 | `src/bodies.cyr:159` |
| `src/physics.rs` | `Collider::with_layer` | `kiran_collider_layer` | 6.1 | `src/bodies.cyr:167` |
| `src/physics.rs` | `Collider::with_mask` | `kiran_collider_mask` | 6.1 | `src/bodies.cyr:174` |
| `src/physics.rs` | `Velocity` | `KiranVelocity` | 6.1 | `src/motion_2d.cyr:7` |
| `src/physics.rs` | `Velocity::default` | `kiran_velocity_init` | 6.1 | `src/motion_2d.cyr:21` |
| `src/physics.rs` | `PhysicsPosition` | `KiranBodyPlace` | 6.1 | `src/motion_2d.cyr:12` |
| `src/physics.rs` | `PhysicsPosition::default` | `kiran_body_place_init` | 6.1 | `src/motion_2d.cyr:25` |
| `src/physics.rs` | `PhysicsEngine` | `KiranPhysics` | 6.1 | `src/physics.cyr:69` |
| `src/physics.rs` | `PhysicsEngine::new` | `kiran_physics_init` | 6.1 | `src/physics.cyr:114` |
| `src/physics.rs` | `PhysicsEngine::with_config` | `kiran_physics_init` | 6.1 | `src/physics.cyr:114` |
| `src/physics.rs` | `PhysicsEngine::register` | `kiran_physics_register` | 6.1 | `src/physics.cyr:348` |
| `src/physics.rs` | `PhysicsEngine::unregister` | `kiran_physics_unregister` | 6.1 | `src/physics.cyr:308` |
| `src/physics.rs` | `PhysicsEngine::entity_count` | `kiran_physics_count` | 6.1 | `src/physics.cyr:190` |
| `src/physics.rs` | `PhysicsEngine::apply_force` | `kiran_physics_push` | 6.1 | `src/physics.cyr:413` |
| `src/physics.rs` | `PhysicsEngine::apply_impulse` | `kiran_physics_hit` | 6.1 | `src/physics.cyr:423` |
| `src/physics.rs` | `PhysicsEngine::body_handle` | `kiran_physics_body` | 6.1 | `src/physics.cyr:195` |
| `src/physics.rs` | `PhysicsEngine::entity_for_body` | `kiran_physics_entity` | 6.1 | `src/physics.cyr:204` |
| `src/physics.rs` | `PhysicsEngine::raycast` | `kiran_physics_raycast` | 6.1 | `src/physics.cyr:433` |
| `src/physics.rs` | `PhysicsEngine::spawn_particle` | `kiran_physics_particle` | 6.1 | `src/physics.cyr:448` |
| `src/physics.rs` | `PhysicsEngine::collision_events` | `kiran_physics_event` | 6.1 | `src/physics.cyr:461` |
| `src/physics.rs` | `PhysicsEngine::default` | `kiran_physics_init` | 6.1 | `src/physics.cyr:114` |
| `src/physics.rs` | `PhysicsCollisionEvent` | `KiranCollision` | 6.1 | `src/physics.cyr:22` |
| `src/physics.rs` | `DebugShape` | `KiranOutline` | 6.1 | `src/physics_shapes.cyr:6` |
| `src/physics.rs` | `DebugShapeKind` | `KiranOutline` | 6.1 | `src/physics_shapes.cyr:6` |
| `src/physics.rs` | `PhysicsEngine::debug_shapes` | `kiran_physics_outlines` | 6.1 | `src/physics_shapes.cyr:37` |
| `src/physics.rs` | `RaycastHit` | `KiranRayHit` | 6.1 | `src/physics.cyr:29` |
| `src/physics.rs` | `physics_step` | `kiran_physics_step` | 6.1 | `src/physics.cyr:608` |
| `src/pool.rs` | `Pool` | `KiranPool` | 3.1 | `src/pool.cyr:17` |
| `src/pool.rs` | `Pool::new` | `kiran_pool_init` | 3.1 | `src/pool.cyr:40` |
| `src/pool.rs` | `Pool::with_capacity` | `kiran_pool_warm` | 3.1 | `src/pool.cyr:135` |
| `src/pool.rs` | `Pool::acquire` | `kiran_pool_acquire` | 3.1 | `src/pool.cyr:109` |
| `src/pool.rs` | `Pool::release` | `kiran_pool_release` | 3.1 | `src/pool.cyr:115` |
| `src/pool.rs` | `Pool::available` | `kiran_pool_available` | 3.1 | `src/pool.cyr:127` |
| `src/pool.rs` | `Pool::in_use` | `KiranPool` | 3.1 | `src/pool.cyr:17` |
| `src/pool.rs` | `Pool::peak_in_use` | `KiranPool` | 3.1 | `src/pool.cyr:17` |
| `src/pool.rs` | `Pool::total_created` | `KiranPool` | 3.1 | `src/pool.cyr:17` |
| `src/pool.rs` | `Pool::warm` | `kiran_pool_warm` | 3.1 | `src/pool.cyr:135` |
| `src/pool.rs` | `Pool::shrink` | `kiran_pool_shrink` | 3.1 | `src/pool.cyr:148` |
| `src/pool.rs` | `FrameArena` | | 3.1 | not carried |
| `src/pool.rs` | `FrameArena::new` | | 3.1 | not carried |
| `src/pool.rs` | `FrameArena::alloc_slice` | | 3.1 | not carried |
| `src/pool.rs` | `FrameArena::reset` | | 3.1 | not carried |
| `src/pool.rs` | `FrameArena::used` | | 3.1 | not carried |
| `src/pool.rs` | `FrameArena::capacity` | | 3.1 | not carried |
| `src/pool.rs` | `FrameArena::remaining` | | 3.1 | not carried |
| `src/pool.rs` | `SimdVec` | `KiranFloats` | 3.1 | `src/floats.cyr:13` |
| `src/pool.rs` | `SimdVec::new` | `kiran_floats_init` | 3.1 | `src/floats.cyr:21` |
| `src/pool.rs` | `SimdVec::with_capacity` | `kiran_floats_reserve` | 3.1 | `src/floats.cyr:31` |
| `src/pool.rs` | `SimdVec::filled` | `kiran_floats_resize` | 3.1 | `src/floats.cyr:66` |
| `src/pool.rs` | `SimdVec::push` | `kiran_floats_push` | 3.1 | `src/floats.cyr:55` |
| `src/pool.rs` | `SimdVec::get` | `kiran_floats_at` | 3.1 | `src/floats.cyr:76` |
| `src/pool.rs` | `SimdVec::set` | `kiran_floats_at` | 3.1 | `src/floats.cyr:76` |
| `src/pool.rs` | `SimdVec::apply` | `kiran_floats_apply` | 3.1 | `src/floats.cyr:98` |
| `src/pool.rs` | `SimdVec::add_assign` | `kiran_floats_add` | 3.1 | `src/floats.cyr:105` |
| `src/pool.rs` | `SimdVec::scale` | `kiran_floats_scale` | 3.1 | `src/floats.cyr:126` |
| `src/pool.rs` | `SimdVec::dot` | `kiran_floats_dot` | 3.1 | `src/floats.cyr:165` |
| `src/pool.rs` | `SimdVec::sum` | `kiran_floats_sum` | 3.1 | `src/floats.cyr:147` |
| `src/pool.rs` | `SimdVec::len` | `kiran_floats_count` | 3.1 | `src/floats.cyr:85` |
| `src/pool.rs` | `SimdVec::is_empty` | `kiran_floats_count` | 3.1 | `src/floats.cyr:85` |
| `src/pool.rs` | `SimdVec::as_slice` | `kiran_floats_at` | 3.1 | `src/floats.cyr:76` |
| `src/pool.rs` | `SimdVec::as_mut_slice` | `kiran_floats_at` | 3.1 | `src/floats.cyr:76` |
| `src/pool.rs` | `SimdVec::clear` | `kiran_floats_clear` | 3.1 | `src/floats.cyr:90` |
| `src/pool.rs` | `SimdVec::resize` | `kiran_floats_resize` | 3.1 | `src/floats.cyr:66` |
| `src/pool.rs` | `SimdVec::default` | `kiran_floats_init` | 3.1 | `src/floats.cyr:21` |
| `src/pool.rs` | `Soa2d` | `KiranPoints2` | 3.1 | `src/floats.cyr:187` |
| `src/pool.rs` | `Soa2d::default` | `kiran_points2_init` | 3.1 | `src/floats.cyr:221` |
| `src/pool.rs` | `Soa2d::new` | `kiran_points2_init` | 3.1 | `src/floats.cyr:221` |
| `src/pool.rs` | `Soa2d::push` | `kiran_points2_push` | 3.1 | `src/floats.cyr:231` |
| `src/pool.rs` | `Soa2d::get` | `kiran_points2_get` | 3.1 | `src/floats.cyr:240` |
| `src/pool.rs` | `Soa2d::len` | `kiran_points2_count` | 3.1 | `src/floats.cyr:244` |
| `src/pool.rs` | `Soa2d::is_empty` | `kiran_points2_count` | 3.1 | `src/floats.cyr:244` |
| `src/pool.rs` | `Soa2d::translate` | `kiran_points2_translate` | 3.1 | `src/floats.cyr:249` |
| `src/pool.rs` | `Soa2d::scale` | `kiran_points2_scale` | 3.1 | `src/floats.cyr:256` |
| `src/pool.rs` | `Soa2d::clear` | `kiran_points2_clear` | 3.1 | `src/floats.cyr:263` |
| `src/pool.rs` | `Soa3d` | `KiranPoints3` | 3.1 | `src/floats.cyr:191` |
| `src/pool.rs` | `Soa3d::default` | `kiran_points3_init` | 3.1 | `src/floats.cyr:270` |
| `src/pool.rs` | `Soa3d::new` | `kiran_points3_init` | 3.1 | `src/floats.cyr:270` |
| `src/pool.rs` | `Soa3d::push` | `kiran_points3_push` | 3.1 | `src/floats.cyr:280` |
| `src/pool.rs` | `Soa3d::get` | `kiran_points3_get` | 3.1 | `src/floats.cyr:290` |
| `src/pool.rs` | `Soa3d::len` | `kiran_points3_count` | 3.1 | `src/floats.cyr:294` |
| `src/pool.rs` | `Soa3d::is_empty` | `kiran_points3_count` | 3.1 | `src/floats.cyr:294` |
| `src/pool.rs` | `Soa3d::translate` | `kiran_points3_translate` | 3.1 | `src/floats.cyr:299` |
| `src/pool.rs` | `Soa3d::add_velocities` | `kiran_points3_add` | 3.1 | `src/floats.cyr:307` |
| `src/pool.rs` | `Soa3d::clear` | `kiran_points3_clear` | 3.1 | `src/floats.cyr:315` |
| `src/profiler.rs` | `SystemTiming` | `KiranTiming` | 5.4 | `src/profiler.cyr:17` |
| `src/profiler.rs` | `FrameProfiler` | `KiranProfiler` | 5.4 | `src/profiler.cyr:23` |
| `src/profiler.rs` | `FrameProfiler::new` | `kiran_profiler_init_with` | 5.4 | `src/profiler.cyr:43` |
| `src/profiler.rs` | `FrameProfiler::begin_frame` | `kiran_profiler_begin` | 5.4 | `src/profiler.cyr:137` |
| `src/profiler.rs` | `FrameProfiler::record_system` | `kiran_profiler_record` | 5.4 | `src/profiler.cyr:174` |
| `src/profiler.rs` | `FrameProfiler::time_system` | `kiran_profiler_time` | 5.4 | `src/profiler.cyr:196` |
| `src/profiler.rs` | `FrameProfiler::end_frame` | `kiran_profiler_end` | 5.4 | `src/profiler.cyr:205` |
| `src/profiler.rs` | `FrameProfiler::average_frame_time` | `kiran_profiler_average` | 5.4 | `src/profiler.cyr:266` |
| `src/profiler.rs` | `FrameProfiler::average_fps` | `kiran_profiler_fps` | 5.4 | `src/profiler.cyr:274` |
| `src/profiler.rs` | `FrameProfiler::worst_frame_time` | `kiran_profiler_worst` | 5.4 | `src/profiler.cyr:287` |
| `src/profiler.rs` | `FrameProfiler::system_averages` | `kiran_profiler_system` | 5.4 | `src/profiler.cyr:303` |
| `src/profiler.rs` | `FrameProfiler::current_frame_timings` | `kiran_profiler_timing` | 5.4 | `src/profiler.cyr:326` |
| `src/profiler.rs` | `FrameProfiler::slow_threshold` | `kiran_profiler_slow_limit` | 5.4 | `src/profiler.cyr:334` |
| `src/profiler.rs` | `FrameProfiler::slow_frame_percentage` | `kiran_profiler_slow_percent` | 5.4 | `src/profiler.cyr:339` |
| `src/profiler.rs` | `FrameProfiler::overlay_text` | `kiran_profiler_text` | 5.4 | `src/profiler.cyr:369` |
| `src/profiler.rs` | `FrameProfiler::default` | `kiran_profiler_init` | 5.4 | `src/profiler.cyr:37` |
| `src/reload.rs` | `FileWatcher` | `KiranWatcher` | 4.3 | `src/watch.cyr:15` |
| `src/reload.rs` | `FileWatcher::default` | `kiran_watcher_init` | 4.3 | `src/watch.cyr:23` |
| `src/reload.rs` | `FileWatcher::new` | `kiran_watcher_init` | 4.3 | `src/watch.cyr:23` |
| `src/reload.rs` | `FileWatcher::watch` | `kiran_watcher_watch` | 4.3 | `src/watch.cyr:94` |
| `src/reload.rs` | `FileWatcher::unwatch` | `kiran_watcher_unwatch` | 4.3 | `src/watch.cyr:121` |
| `src/reload.rs` | `FileWatcher::poll_changes` | `kiran_watcher_poll` | 4.3 | `src/watch.cyr:135` |
| `src/reload.rs` | `FileWatcher::watch_count` | `kiran_watcher_count` | 4.3 | `src/watch.cyr:151` |
| `src/reload.rs` | `SceneReloader` | `KiranSceneReloader` | 4.3 | `src/reload.cyr:19` |
| `src/reload.rs` | `SceneReloader::default` | `kiran_scene_reloader_init` | 4.3 | `src/reload.cyr:35` |
| `src/reload.rs` | `SceneReloader::new` | `kiran_scene_reloader_init` | 4.3 | `src/reload.cyr:35` |
| `src/reload.rs` | `SceneReloader::load_and_watch` | `kiran_scene_reloader_load` | 4.3 | `src/reload.cyr:119` |
| `src/reload.rs` | `SceneReloader::poll_and_reload` | `kiran_scene_reloader_poll` | 4.3 | `src/reload.cyr:162` |
| `src/reload.rs` | `SceneReloader::watcher` | `kiran_scene_reloader_watcher` | 4.3 | `src/reload.cyr:27` |
| `src/reload.rs` | `SceneReloader::is_watching` | `kiran_scene_reloader_has` | 4.3 | `src/reload.cyr:82` |
| `src/reload.rs` | `ShaderChanged` | `KiranShaderChanged` | 4.3 | `src/reload.cyr:190` |
| `src/reload.rs` | `ShaderReloader` | `KiranShaderReloader` | 4.3 | `src/reload.cyr:204` |
| `src/reload.rs` | `ShaderReloader::default` | `kiran_shader_reloader_init` | 4.3 | `src/reload.cyr:212` |
| `src/reload.rs` | `ShaderReloader::new` | `kiran_shader_reloader_init` | 4.3 | `src/reload.cyr:212` |
| `src/reload.rs` | `ShaderReloader::watch` | `kiran_shader_reloader_watch` | 4.3 | `src/reload.cyr:228` |
| `src/reload.rs` | `ShaderReloader::watch_directory` | `kiran_shader_reloader_watch_folder` | 4.3 | `src/reload.cyr:236` |
| `src/reload.rs` | `ShaderReloader::poll_changes` | `kiran_shader_reloader_poll` | 4.3 | `src/reload.cyr:269` |
| `src/reload.rs` | `ShaderReloader::poll_and_notify` | `kiran_shader_reloader_notify` | 4.3 | `src/reload.cyr:275` |
| `src/reload.rs` | `ShaderReloader::watch_count` | `kiran_shader_reloader_count` | 4.3 | `src/reload.cyr:304` |
| `src/reload.rs` | `apply_scene_diff` | `kiran_scene_update` | 4.3 | `src/scene_update.cyr:692` |
| `src/render.rs` | `RenderConfig` | `KiranRenderConfig` | 5.2 | `src/render.cyr:12` |
| `src/render.rs` | `RenderConfig::json` | `KiranRenderConfig` | 5.2 | `src/render.cyr:12` |
| `src/render.rs` | `RenderConfig::default` | `kiran_render_config_init` | 5.2 | `src/render.cyr:17` |
| `src/render.rs` | `Camera` | `KiranCamera` | 5.2 | `src/camera.cyr:17` |
| `src/render.rs` | `Camera::default` | `kiran_camera_init` | 5.2 | `src/camera.cyr:30` |
| `src/render.rs` | `Camera::view_matrix` | `kiran_camera_view` | 5.2 | `src/camera.cyr:467` |
| `src/render.rs` | `Camera::projection_matrix` | `kiran_camera_projection` | 5.2 | `src/camera.cyr:480` |
| `src/render.rs` | `Camera::view_projection` | `kiran_camera_view_projection` | 5.2 | `src/camera.cyr:472` |
| `src/render.rs` | `OrthoCamera` | `KiranOrthoCamera` | 5.2 | `src/camera.cyr:21` |
| `src/render.rs` | `OrthoCamera::from_screen` | `kiran_ortho_screen` | 5.2 | `src/camera.cyr:501` |
| `src/render.rs` | `OrthoCamera::centered` | `kiran_ortho_centered` | 5.2 | `src/camera.cyr:513` |
| `src/render.rs` | `OrthoCamera::projection_matrix` | `kiran_ortho_projection` | 5.2 | `src/camera.cyr:525` |
| `src/render.rs` | `OrthoCamera::default` | `kiran_ortho_init` | 5.2 | `src/camera.cyr:497` |
| `src/render.rs` | `AABB` | `KiranBox` | 5.2 | `src/frustum.cyr:16` |
| `src/render.rs` | `AABB::new` | `kiran_box_set` | 5.2 | `src/frustum.cyr:27` |
| `src/render.rs` | `AABB::from_center` | `kiran_box_around` | 5.2 | `src/frustum.cyr:35` |
| `src/render.rs` | `AABB::contains_point` | `kiran_box_contains` | 5.2 | `src/frustum.cyr:50` |
| `src/render.rs` | `AABB::intersects` | `kiran_box_intersects` | 5.2 | `src/frustum.cyr:58` |
| `src/render.rs` | `AABB::center` | `kiran_box_center` | 5.2 | `src/frustum.cyr:70` |
| `src/render.rs` | `AABB::is_visible` | `kiran_box_is_visible` | 5.2 | `src/frustum.cyr:339` |
| `src/render.rs` | `OrbitController` | `KiranOrbit` | 5.2 | `src/controllers.cyr:68` |
| `src/render.rs` | `OrbitController::default` | `kiran_orbit_init` | 5.2 | `src/controllers.cyr:87` |
| `src/render.rs` | `OrbitController::rotate` | `kiran_orbit_rotate` | 5.2 | `src/controllers.cyr:100` |
| `src/render.rs` | `OrbitController::zoom` | `kiran_orbit_zoom` | 5.2 | `src/controllers.cyr:109` |
| `src/render.rs` | `OrbitController::apply` | `kiran_orbit_apply` | 5.2 | `src/controllers.cyr:117` |
| `src/render.rs` | `FlyController` | `KiranFly` | 5.2 | `src/controllers.cyr:141` |
| `src/render.rs` | `FlyController::default` | `kiran_fly_init` | 5.2 | `src/controllers.cyr:162` |
| `src/render.rs` | `FlyController::rotate` | `kiran_fly_rotate` | 5.2 | `src/controllers.cyr:171` |
| `src/render.rs` | `FlyController::forward` | `kiran_fly_forward` | 5.2 | `src/controllers.cyr:180` |
| `src/render.rs` | `FlyController::right` | `kiran_fly_right` | 5.2 | `src/controllers.cyr:190` |
| `src/render.rs` | `FlyController::fly` | `kiran_fly_move` | 5.2 | `src/controllers.cyr:221` |
| `src/render.rs` | `FollowController` | `KiranFollow` | 5.2 | `src/controllers.cyr:263` |
| `src/render.rs` | `FollowController::default` | `kiran_follow_init` | 5.2 | `src/controllers.cyr:277` |
| `src/render.rs` | `FollowController::follow` | `kiran_follow_move` | 5.2 | `src/controllers.cyr:288` |
| `src/render.rs` | `SpriteDesc` | `KiranSprite` | 5.2 | `src/render.cyr:29` |
| `src/render.rs` | `SpriteDesc::json` | `KiranSprite` | 5.2 | `src/render.cyr:29` |
| `src/render.rs` | `MeshDesc` | `KiranMesh` | 5.2 | `src/render.cyr:36` |
| `src/render.rs` | `MeshDesc::json` | `KiranMesh` | 5.2 | `src/render.cyr:36` |
| `src/render.rs` | `DrawCommand` | `KiranDraw` | 5.2 | `src/render.cyr:64` |
| `src/render.rs` | `Renderer` | `KiranRenderer` | 5.2 | `src/render.cyr:93` |
| `src/render.rs` | `Renderer::init` | `renderer_start` | 5.2 | `src/render.cyr:96` |
| `src/render.rs` | `Renderer::begin_frame` | `renderer_begin` | 5.2 | `src/render.cyr:99` |
| `src/render.rs` | `Renderer::submit` | `renderer_submit` | 5.2 | `src/render.cyr:102` |
| `src/render.rs` | `Renderer::end_frame` | `renderer_end` | 5.2 | `src/render.cyr:105` |
| `src/render.rs` | `Renderer::shutdown` | `renderer_stop` | 5.2 | `src/render.cyr:108` |
| `src/render.rs` | `NullRenderer` | `KiranNullRenderer` | 5.2 | `src/render.cyr:114` |
| `src/render.rs` | `NullRenderer::default` | `kiran_null_renderer_init` | 5.2 | `src/render.cyr:118` |
| `src/render.rs` | `NullRenderer::new` | `kiran_null_renderer_init` | 5.2 | `src/render.cyr:118` |
| `src/render.rs` | `NullRenderer::last_frame_command_count` | `kiran_null_renderer_draw` | 5.2 | `src/render.cyr:128` |
| `src/scene.rs` | `SceneDefinition` | `KiranSceneDef` | 4.2 | `src/scene.cyr:88` |
| `src/scene.rs` | `SceneDefinition::json` | | 4.2 | not carried |
| `src/scene.rs` | `EntityDef` | `KiranEntityDef` | 4.2 | `src/scene.cyr:72` |
| `src/scene.rs` | `EntityDef::json` | | 4.2 | not carried |
| `src/scene.rs` | `PhysicsDef` | `KiranPhysicsDef` | 4.2 | `src/scene.cyr:51` |
| `src/scene.rs` | `PhysicsDef::json` | | 4.2 | not carried |
| `src/scene.rs` | `ColliderDef` | `KiranPhysicsDef` | 4.2 | `src/scene.cyr:51` |
| `src/scene.rs` | `ColliderDef::json` | | 4.2 | not carried |
| `src/scene.rs` | `SoundDef` | `KiranSoundDef` | 4.2 | `src/scene.cyr:35` |
| `src/scene.rs` | `SoundDef::json` | | 4.2 | not carried |
| `src/scene.rs` | `PrefabDef` | `KiranEntityDef` | 4.2 | `src/scene.cyr:72` |
| `src/scene.rs` | `PrefabDef::json` | | 4.2 | not carried |
| `src/scene.rs` | `Position` | | 4.2 | not carried |
| `src/scene.rs` | `Transform` | `KiranTransform` | 4.1 | `src/transform.cyr:18` |
| `src/scene.rs` | `Transform::default` | `kiran_transform_init` | 4.1 | `src/transform.cyr:31` |
| `src/scene.rs` | `Transform::from_position` | `kiran_transform_move` | 4.1 | `src/transform.cyr:39` |
| `src/scene.rs` | `Transform::with_rotation` | `kiran_transform_turn` | 4.1 | `src/transform.cyr:48` |
| `src/scene.rs` | `Transform::with_scale` | `kiran_transform_size` | 4.1 | `src/transform.cyr:58` |
| `src/scene.rs` | `Transform::matrix` | `kiran_transform_matrix` | 4.1 | `src/transform.cyr:318` |
| `src/scene.rs` | `GlobalTransform` | `KiranGlobalTransform` | 4.1 | `src/transform.cyr:22` |
| `src/scene.rs` | `GlobalTransform::default` | `kiran_global_transform_init` | 4.1 | `src/transform.cyr:67` |
| `src/scene.rs` | `propagate_transforms` | `kiran_propagate_transforms` | 4.1 | `src/transform.cyr:591` |
| `src/scene.rs` | `Name` | `KiranName` | 4.2 | `src/parts.cyr:12` |
| `src/scene.rs` | `LightComponent` | `KiranLight` | 4.2 | `src/parts.cyr:37` |
| `src/scene.rs` | `Tags` | `KiranTags` | 4.2 | `src/parts.cyr:19` |
| `src/scene.rs` | `Parent` | `KiranParent` | 4.1 | `src/hierarchy.cyr:11` |
| `src/scene.rs` | `Children` | `KiranChildren` | 4.1 | `src/hierarchy.cyr:16` |
| `src/scene.rs` | `Material` | `KiranMaterial` | 4.2 | `src/scene.cyr:30` |
| `src/scene.rs` | `Material::json` | `KiranMaterial` | 4.2 | `src/scene.cyr:30` |
| `src/scene.rs` | `Material::default` | `kiran_material_default` | 4.2 | `src/scene.cyr:122` |
| `src/scene.rs` | `Material::to_material_uniforms` | `kiran_material_uniforms` | 8.1 | `src/soorat.cyr:187` |
| `src/scene.rs` | `set_parent` | `kiran_set_parent` | 4.1 | `src/hierarchy.cyr:128` |
| `src/scene.rs` | `despawn_recursive` | `kiran_despawn_tree` | 4.1 | `src/hierarchy.cyr:164` |
| `src/scene.rs` | `remove_parent` | `kiran_remove_parent` | 4.1 | `src/hierarchy.cyr:152` |
| `src/scene.rs` | `load_scene` | `kiran_scene_load` | 4.2 | `src/scene.cyr:612` |
| `src/scene.rs` | `load_scene_file` | `kiran_scene_load_file` | 4.2 | `src/scene.cyr:638` |
| `src/scene.rs` | `validate_scene` | `kiran_scene_check` | 4.2 | `src/scene_check.cyr:238` |
| `src/scene.rs` | `save_scene` | `kiran_scene_save` | 4.3 | `src/scene_save.cyr:415` |
| `src/scene.rs` | `instance_scene` | `kiran_scene_spawn` | 4.2 | `src/spawn.cyr:593` |
| `src/scene.rs` | `spawn_scene` | `kiran_scene_spawn` | 4.2 | `src/spawn.cyr:593` |
| `src/script.rs` | `Script` | `KiranScript` | 9.2 | `src/script.cyr:30` |
| `src/script.rs` | `Script::json` | `kiran_script_to_json` | 9.2 | `src/script.cyr:498` |
| `src/script.rs` | `Script::new` | `kiran_script_init` | 9.2 | `src/script.cyr:47` |
| `src/script.rs` | `Script::disabled` | `kiran_script_disable` | 9.2 | `src/script.cyr:62` |
| `src/script.rs` | `Script::with_state` | `kiran_script_set_state` | 9.2 | `src/script.cyr:68` |
| `src/script.rs` | `ScriptMessage` | `KiranScriptMessage` | 9.2 | `src/script.cyr:82` |
| `src/script.rs` | `ScriptMessage::json` | `kiran_script_message_to_json` | 9.2 | `src/script.cyr:542` |
| `src/script.rs` | `ScriptMessage::new` | `kiran_script_message_init` | 9.2 | `src/script.cyr:93` |
| `src/script.rs` | `ScriptMessage::from_entity` | `kiran_script_message_from` | 9.2 | `src/script.cyr:106` |
| `src/script.rs` | `ScriptMessage::to_entity` | `kiran_script_message_to` | 9.2 | `src/script.cyr:111` |
| `src/script.rs` | `ScriptConfig` | `KiranScriptConfig` | 9.2 | `src/script.cyr:189` |
| `src/script.rs` | `ScriptConfig::json` | `kiran_script_config_to_json` | 9.2 | `src/script.cyr:596` |
| `src/script.rs` | `ScriptConfig::default` | `kiran_script_config_init` | 9.2 | `src/script.cyr:193` |
| `src/script.rs` | `ScriptEngine` | `KiranScriptEngine` | 9.2 | `src/script.cyr:228` |
| `src/script.rs` | `ScriptEngine::new` | `kiran_script_engine_init` | 9.2 | `src/script.cyr:255` |
| `src/script.rs` | `ScriptEngine::wasm_available` | `kiran_wasm_available` | 9.2 | `src/script_run.cyr:160` |
| `src/script.rs` | `ScriptEngine::exec_wasm` | `kiran_script_exec` | 9.2 | `src/script_run.cyr:351` |
| `src/script.rs` | `ScriptEngine::send` | `kiran_script_send` | 9.2 | `src/script.cyr:419` |
| `src/script.rs` | `ScriptEngine::drain_outbox` | `kiran_script_drain_outbox` | 9.2 | `src/script.cyr:439` |
| `src/script.rs` | `ScriptEngine::drain_inbox` | `kiran_script_drain_inbox` | 9.2 | `src/script.cyr:451` |
| `src/script.rs` | `ScriptEngine::exec_count` | `kiran_script_exec_count` | 9.2 | `src/script.cyr:464` |
| `src/script.rs` | `ScriptEngine::begin_frame` | `kiran_script_begin_frame` | 9.2 | `src/script.cyr:468` |
| `src/script.rs` | `ScriptEngine::config` | `kiran_script_engine_config` | 9.2 | `src/script.cyr:320` |
| `src/script.rs` | `ScriptEngine::record_exec` | `kiran_script_record_exec` | 9.2 | `src/script.cyr:474` |
| `src/script.rs` | `ScriptEngine::push_outbox` | `kiran_script_push_outbox` | 9.2 | `src/script.cyr:434` |
| `src/script.rs` | `ScriptEngine::default` | `kiran_script_engine_init` | 9.2 | `src/script.cyr:255` |
| `src/script.rs` | `run_scripts` | `kiran_scripts_run` | 9.2 | `src/script_run.cyr:647` |
| `src/state.rs` | `GameState` | `KiranState` | 2.3 | `src/states.cyr:13` |
| `src/state.rs` | `GameState::name` | | 2.3 | `src/states.cyr:16` |
| `src/state.rs` | `GameState::on_enter` | | 2.3 | `src/states.cyr:19` |
| `src/state.rs` | `GameState::on_exit` | | 2.3 | `src/states.cyr:22` |
| `src/state.rs` | `GameState::update` | | 2.3 | `src/states.cyr:25` |
| `src/state.rs` | `StateMachine` | `KiranStates` | 2.3 | `src/states.cyr:44` |
| `src/state.rs` | `StateMachine::new` | `kiran_states_init` | 2.3 | `src/states.cyr:60` |
| `src/state.rs` | `StateMachine::add_state` | `kiran_states_add` | 2.3 | `src/states.cyr:90` |
| `src/state.rs` | `StateMachine::transition_to` | `kiran_states_go` | 2.3 | `src/states.cyr:111` |
| `src/state.rs` | `StateMachine::apply_transition` | `kiran_states_apply` | 2.3 | `src/states.cyr:131` |
| `src/state.rs` | `StateMachine::update` | `kiran_states_update` | 2.3 | `src/states.cyr:152` |
| `src/state.rs` | `StateMachine::current_name` | `kiran_states_name` | 2.3 | `src/states.cyr:164` |
| `src/state.rs` | `StateMachine::current_index` | `kiran_states_current` | 2.3 | `src/states.cyr:173` |
| `src/state.rs` | `StateMachine::state_count` | `kiran_states_count` | 2.3 | `src/states.cyr:178` |
| `src/state.rs` | `NamedState` | `KiranNamedState` | 2.3 | `src/states.cyr:30` |
| `src/state.rs` | `NamedState::json` | `KiranNamedState` | 2.3 | `src/states.cyr:30` |
| `src/voice.rs` | `VoiceSource` | `KiranVoiceSource` | 7.3 | `src/voices.cyr:28` |
| `src/voice.rs` | `VoiceSource::json` | `kiran_voice_to_json` | 7.3 | `src/voices.cyr:330` |
| `src/voice.rs` | `VoiceSource::new` | `kiran_voice_init` | 7.3 | `src/voices.cyr:48` |
| `src/voice.rs` | `VoiceSource::with_rate` | `kiran_voice_rate` | 7.3 | `src/voices.cyr:76` |
| `src/voice.rs` | `VoiceSource::with_pitch_shift` | `kiran_voice_pitch` | 7.3 | `src/voices.cyr:82` |
| `src/voice.rs` | `VoiceSource::with_volume` | `kiran_voice_volume` | 7.3 | `src/voices.cyr:88` |
| `src/voice.rs` | `VoiceSource::default` | `kiran_voice_init` | 7.3 | `src/voices.cyr:48` |
| `src/voice.rs` | `CreatureVoiceSource` | `KiranCreatureVoiceSource` | 7.3 | `src/voices.cyr:99` |
| `src/voice.rs` | `CreatureVoiceSource::json` | `kiran_creature_voice_to_json` | 7.3 | `src/voices.cyr:380` |
| `src/voice.rs` | `CreatureVoiceSource::new` | `kiran_creature_voice_init` | 7.3 | `src/voices.cyr:116` |
| `src/voice.rs` | `CreatureVoiceSource::with_arousal` | `kiran_creature_voice_arousal` | 7.3 | `src/voices.cyr:134` |
| `src/voice.rs` | `CreatureVoiceSource::with_fatigue` | `kiran_creature_voice_fatigue` | 7.3 | `src/voices.cyr:140` |
| `src/voice.rs` | `CreatureVoiceSource::with_volume` | `kiran_creature_voice_volume` | 7.3 | `src/voices.cyr:146` |
| `src/voice.rs` | `SpeechRequest` | `KiranSpeechRequest` | 7.3 | `src/voices.cyr:158` |
| `src/voice.rs` | `SpeechRequest::new` | `kiran_speak` | 7.3 | `src/voices.cyr:190` |
| `src/voice.rs` | `VocalizeRequest` | `KiranVocalizeRequest` | 7.3 | `src/voices.cyr:171` |
| `src/voice.rs` | `VocalizeRequest::new` | `kiran_vocalize` | 7.3 | `src/voices.cyr:214` |
| `src/voice.rs` | `process_speech_requests` | `kiran_process_speech_requests` | 7.3 | `src/voices.cyr:261` |
| `src/voice.rs` | `process_vocalize_requests` | `kiran_process_vocalize_requests` | 7.3 | `src/voices.cyr:298` |
| `src/world.rs` | `KiranError` | `KiranErrorCode` | 1.1 | `src/error.cyr:14` |
| `src/world.rs` | `Result` | `KiranErrorCode` | 1.1 | `src/error.cyr:14` |
| `src/world.rs` | `Entity` | `kiran_entity` | 2.1 | `src/world.cyr:25` |
| `src/world.rs` | `Entity::new` | `kiran_entity` | 2.1 | `src/world.cyr:25` |
| `src/world.rs` | `Entity::index` | `kiran_entity_index` | 2.1 | `src/world.cyr:32` |
| `src/world.rs` | `Entity::generation` | `kiran_entity_generation` | 2.1 | `src/world.cyr:39` |
| `src/world.rs` | `Entity::id` | `kiran_entity` | 2.1 | `src/world.cyr:25` |
| `src/world.rs` | `Entity::from_id` | `kiran_entity` | 2.1 | `src/world.cyr:25` |
| `src/world.rs` | `Entity::display` | `kiran_entity_text` | 2.1 | `src/world.cyr:49` |
| `src/world.rs` | `EntityAllocator` | `KiranEntities` | 2.1 | `src/world.cyr:62` |
| `src/world.rs` | `EntityAllocator::default` | `kiran_entities_init` | 2.1 | `src/world.cyr:70` |
| `src/world.rs` | `EntityAllocator::spawn` | `kiran_entities_spawn` | 2.1 | `src/world.cyr:92` |
| `src/world.rs` | `EntityAllocator::despawn` | `kiran_entities_despawn` | 2.1 | `src/world.cyr:131` |
| `src/world.rs` | `EntityAllocator::is_alive` | `kiran_entities_alive` | 2.1 | `src/world.cyr:111` |
| `src/world.rs` | `EntityAllocator::alive_count` | `kiran_entities_count` | 2.1 | `src/world.cyr:143` |
| `src/world.rs` | `World` | `KiranWorld` | 2.1 | `src/world.cyr:150` |
| `src/world.rs` | `World::default` | `kiran_world_new` | 2.1 | `src/world.cyr:178` |
| `src/world.rs` | `World::new` | `kiran_world_new` | 2.1 | `src/world.cyr:178` |
| `src/world.rs` | `World::spawn` | `kiran_spawn` | 2.1 | `src/world.cyr:215` |
| `src/world.rs` | `World::despawn` | `kiran_despawn` | 2.1 | `src/world.cyr:219` |
| `src/world.rs` | `World::is_alive` | `kiran_is_alive` | 2.1 | `src/world.cyr:230` |
| `src/world.rs` | `World::insert_component` | `kiran_set` | 2.1 | `src/world.cyr:270` |
| `src/world.rs` | `World::has_component` | `kiran_has` | 2.1 | `src/world.cyr:297` |
| `src/world.rs` | `World::get_component` | `kiran_get` | 2.1 | `src/world.cyr:289` |
| `src/world.rs` | `World::get_component_mut` | `kiran_get` | 2.1 | `src/world.cyr:289` |
| `src/world.rs` | `World::remove_component` | `kiran_remove` | 2.1 | `src/world.cyr:315` |
| `src/world.rs` | `World::insert_resource` | `kiran_set_resource` | 2.2 | `src/world.cyr:336` |
| `src/world.rs` | `World::get_resource` | `kiran_resource` | 2.2 | `src/world.cyr:371` |
| `src/world.rs` | `World::get_resource_mut` | `kiran_resource_mut` | 2.2 | `src/world.cyr:379` |
| `src/world.rs` | `World::is_resource_changed` | `kiran_is_resource_changed` | 2.2 | `src/world.cyr:387` |
| `src/world.rs` | `World::clear_resource_changed` | `kiran_resource_seen` | 2.2 | `src/world.cyr:396` |
| `src/world.rs` | `World::increment_tick` | `kiran_world_step` | 2.1 | `src/world.cyr:241` |
| `src/world.rs` | `World::tick` | `kiran_world_tick` | 2.1 | `src/world.cyr:248` |
| `src/world.rs` | `World::entity_count` | `kiran_entity_count` | 2.1 | `src/world.cyr:236` |
| `src/world.rs` | `World::query` | `kiran_query` | 2.1 | `src/world.cyr:434` |
| `src/world.rs` | `World::query2` | `kiran_query_with` | 2.1 | `src/world.cyr:446` |
| `src/world.rs` | `World::query3` | `kiran_query_with` | 2.1 | `src/world.cyr:446` |
| `src/world.rs` | `Commands` | `KiranCommands` | 2.2 | `src/commands.cyr:103` |
| `src/world.rs` | `Commands::default` | `kiran_commands_init` | 2.2 | `src/commands.cyr:129` |
| `src/world.rs` | `Commands::new` | `kiran_commands_init` | 2.2 | `src/commands.cyr:129` |
| `src/world.rs` | `Commands::spawn` | `kiran_commands_spawn` | 2.2 | `src/commands.cyr:175` |
| `src/world.rs` | `Commands::despawn` | `kiran_commands_despawn` | 2.2 | `src/commands.cyr:182` |
| `src/world.rs` | `Commands::insert` | `kiran_commands_set` | 2.2 | `src/commands.cyr:199` |
| `src/world.rs` | `Commands::remove` | `kiran_commands_remove` | 2.2 | `src/commands.cyr:205` |
| `src/world.rs` | `Commands::len` | `kiran_commands_count` | 2.2 | `src/commands.cyr:212` |
| `src/world.rs` | `Commands::is_empty` | `kiran_commands_count` | 2.2 | `src/commands.cyr:212` |
| `src/world.rs` | `Commands::apply` | `kiran_commands_apply` | 2.2 | `src/commands.cyr:252` |
| `src/world.rs` | `CommandEntityBuilder` | `KiranBundle` | 2.2 | `src/commands.cyr:12` |
| `src/world.rs` | `CommandEntityBuilder::with` | `kiran_bundle_with` | 2.2 | `src/commands.cyr:71` |
| `src/world.rs` | `ChangeTracker` | `KiranChanges` | 2.1 | `src/changes.cyr:9` |
| `src/world.rs` | `ChangeTracker::default` | `kiran_changes_init` | 2.1 | `src/changes.cyr:32` |
| `src/world.rs` | `ChangeTracker::new` | `kiran_changes_init` | 2.1 | `src/changes.cyr:32` |
| `src/world.rs` | `ChangeTracker::mark_changed` | `kiran_mark_changed` | 2.1 | `src/changes.cyr:83` |
| `src/world.rs` | `ChangeTracker::mark_added` | `kiran_mark_added` | 2.1 | `src/changes.cyr:90` |
| `src/world.rs` | `ChangeTracker::is_changed` | `kiran_is_changed` | 2.1 | `src/changes.cyr:97` |
| `src/world.rs` | `ChangeTracker::is_added` | `kiran_is_added` | 2.1 | `src/changes.cyr:106` |
| `src/world.rs` | `ChangeTracker::clear_entity` | `kiran_changes_forget` | 2.1 | `src/changes.cyr:115` |
| `src/world.rs` | `SystemStage` | `KiranSystemStage` | 2.3 | `src/scheduler.cyr:14` |
| `src/world.rs` | `System` | `KiranSystem` | 2.3 | `src/scheduler.cyr:29` |
| `src/world.rs` | `System::run` | | 2.3 | `src/scheduler.cyr:38` |
| `src/world.rs` | `System::stage` | | 2.3 | `src/scheduler.cyr:35` |
| `src/world.rs` | `System::name` | | 2.3 | `src/scheduler.cyr:32` |
| `src/world.rs` | `System::after` | `kiran_scheduler_after` | 2.3 | `src/scheduler.cyr:193` |
| `src/world.rs` | `System::before` | `kiran_scheduler_before` | 2.3 | `src/scheduler.cyr:199` |
| `src/world.rs` | `insert_bundle` | `kiran_bundle_apply` | 2.2 | `src/commands.cyr:78` |
| `src/world.rs` | `Bundle` | `KiranBundle` | 2.2 | `src/commands.cyr:12` |
| `src/world.rs` | `Bundle::new` | `kiran_bundle_init` | 2.2 | `src/commands.cyr:34` |
| `src/world.rs` | `Bundle::with` | `kiran_bundle_with` | 2.2 | `src/commands.cyr:71` |
| `src/world.rs` | `Bundle::apply` | `kiran_bundle_apply` | 2.2 | `src/commands.cyr:78` |
| `src/world.rs` | `Bundle::default` | `kiran_bundle_init` | 2.2 | `src/commands.cyr:34` |
| `src/world.rs` | `Scheduler` | `KiranScheduler` | 2.3 | `src/scheduler.cyr:69` |
| `src/world.rs` | `Scheduler::default` | `kiran_scheduler_init` | 2.3 | `src/scheduler.cyr:95` |
| `src/world.rs` | `Scheduler::new` | `kiran_scheduler_init` | 2.3 | `src/scheduler.cyr:95` |
| `src/world.rs` | `Scheduler::add_system` | `kiran_scheduler_add` | 2.3 | `src/scheduler.cyr:152` |
| `src/world.rs` | `Scheduler::run` | `kiran_scheduler_run` | 2.3 | `src/scheduler.cyr:351` |
| `src/world.rs` | `Scheduler::system_count` | `kiran_scheduler_count` | 2.3 | `src/scheduler.cyr:378` |
| `src/world.rs` | `Scheduler::system_names` | `kiran_scheduler_name` | 2.3 | `src/scheduler.cyr:384` |
| `src/world.rs` | `FnSystem` | `KiranFnSystem` | 2.3 | `src/scheduler.cyr:44` |
| `src/world.rs` | `FnSystem::new` | `kiran_scheduler_add_fn` | 2.3 | `src/scheduler.cyr:161` |
| `src/world.rs` | `GameClock` | `KiranClock` | 2.4 | `src/clock.cyr:23` |
| `src/world.rs` | `GameClock::default` | `kiran_clock_init` | 2.4 | `src/clock.cyr:53` |
| `src/world.rs` | `GameClock::with_timestep` | `kiran_clock_set_timestep` | 2.4 | `src/clock.cyr:94` |
| `src/world.rs` | `GameClock::tick` | `kiran_clock_tick` | 2.4 | `src/clock.cyr:162` |
| `src/world.rs` | `GameClock::consume_fixed` | `kiran_clock_consume` | 2.4 | `src/clock.cyr:179` |
| `src/world.rs` | `GameClock::pending_fixed_steps` | `kiran_clock_pending` | 2.4 | `src/clock.cyr:187` |
| `src/world.rs` | `EventBus` | `KiranEvents` | 2.2 | `src/events.cyr:28` |
| `src/world.rs` | `EventBus::default` | `kiran_events_init` | 2.2 | `src/events.cyr:69` |
| `src/world.rs` | `EventBus::new` | `kiran_events_init` | 2.2 | `src/events.cyr:69` |
| `src/world.rs` | `EventBus::publish` | `kiran_publish` | 2.2 | `src/events.cyr:115` |
| `src/world.rs` | `EventBus::drain` | `kiran_drain` | 2.2 | `src/events.cyr:149` |
| `src/world.rs` | `EventBus::count` | `kiran_event_count` | 2.2 | `src/events.cyr:230` |
| `src/world.rs` | `EventBus::clear` | `kiran_events_clear` | 2.2 | `src/events.cyr:250` |

## Benches

| File | Name | Phase | Ported by |
|---|---|---|---|
| `benches/biology.rs` | `biology/physiology/create` | 11.1 | `tests/biology/biology.bcyr:3` |
| `benches/biology.rs` | `biology/physiology/with_gait` | 11.1 | `tests/biology/biology.bcyr:3` |
| `benches/biology.rs` | `biology/physiology/insert_component` | 11.1 | `tests/biology/biology.bcyr:3` |
| `benches/biology.rs` | `biology/microbe/create` | 11.1 | `tests/biology/biology.bcyr:4` |
| `benches/biology.rs` | `biology/microbe/with_growth_rate` | 11.1 | `tests/biology/biology.bcyr:4` |
| `benches/biology.rs` | `biology/metabolic/create` | 11.1 | `tests/biology/biology.bcyr:4` |
| `benches/biology.rs` | `biology/metabolic/is_energy_crisis` | 11.1 | `tests/biology/biology.bcyr:5` |
| `benches/biology.rs` | `biology/metabolic/is_anaerobic` | 11.1 | `tests/biology/biology.bcyr:5` |
| `benches/biology.rs` | `biology/plant/seed` | 11.1 | `tests/biology/biology.bcyr:5` |
| `benches/biology.rs` | `biology/plant/mature` | 11.1 | `tests/biology/biology.bcyr:6` |
| `benches/biology.rs` | `biology/plant/total_mass` | 11.1 | `tests/biology/biology.bcyr:6` |
| `benches/dynamics.rs` | `dynamics/em_field/create` | 11.1 | `tests/dynamics/dynamics.bcyr:8` |
| `benches/dynamics.rs` | `dynamics/em_field/create_electric_only` | 11.1 | `tests/dynamics/dynamics.bcyr:15` |
| `benches/dynamics.rs` | `dynamics/em_field/insert_component` | 11.1 | `tests/dynamics/dynamics.bcyr:21` |
| `benches/dynamics.rs` | `dynamics/material/create_steel` | 11.1 | `tests/dynamics/dynamics.bcyr:29` |
| `benches/dynamics.rs` | `dynamics/material/create_aluminum` | 11.1 | `tests/dynamics/dynamics.bcyr:34` |
| `benches/dynamics.rs` | `dynamics/material/is_yielded` | 11.1 | `tests/dynamics/dynamics.bcyr:39` |
| `benches/dynamics.rs` | `dynamics/thermal/create` | 11.1 | `tests/dynamics/dynamics.bcyr:44` |
| `benches/dynamics.rs` | `dynamics/thermal/apply_heat` | 11.1 | `tests/dynamics/dynamics.bcyr:49` |
| `benches/dynamics.rs` | `dynamics/thermal/with_phase` | 11.1 | `tests/dynamics/dynamics.bcyr:51` |
| `benches/dynamics.rs` | `dynamics/aero/create` | 11.1 | `tests/dynamics/dynamics.bcyr:57` |
| `benches/engine.rs` | `world/spawn_entity` | 11.1 | `tests/world.bcyr:2` |
| `benches/engine.rs` | `world/spawn_despawn` | 11.1 | `tests/world.bcyr:2` |
| `benches/engine.rs` | `world/insert_component` | 11.1 | `tests/world.bcyr:2` |
| `benches/engine.rs` | `world/get_component` | 11.1 | `tests/world.bcyr:2` |
| `benches/engine.rs` | `world/has_component` | 11.1 | `tests/world.bcyr:3` |
| `benches/engine.rs` | `world/remove_component` | 11.1 | `tests/world.bcyr:3` |
| `benches/engine.rs` | `world/entity_count` | 11.1 | `tests/world.bcyr:3` |
| `benches/engine.rs` | `world/spawn_100_entities` | 11.1 | `tests/world.bcyr:3` |
| `benches/engine.rs` | `world/despawn_with_components` | 11.1 | `tests/world.bcyr:4` |
| `benches/engine.rs` | `world/iterate_components` | 11.1 | `tests/world.bcyr:4` |
| `benches/engine.rs` | `scene/load_10_entities` | 11.1 | `tests/scene.bcyr:2` |
| `benches/engine.rs` | `scene/load_100_entities` | 11.1 | `tests/scene.bcyr:2` |
| `benches/engine.rs` | `scene/spawn_10_entities` | 11.1 | `tests/spawn.bcyr:3` |
| `benches/engine.rs` | `scene/spawn_100_entities` | 11.1 | `tests/spawn.bcyr:3` |
| `benches/engine.rs` | `scene/scene_serialize` | 11.1 | `tests/scene.bcyr:2` |
| `benches/engine.rs` | `input/process_key_event` | 11.1 | `tests/input.bcyr:2` |
| `benches/engine.rs` | `input/query_key_state` | 11.1 | `tests/input.bcyr:2` |
| `benches/engine.rs` | `input/clear_frame` | 11.1 | `tests/input.bcyr:2` |
| `benches/engine.rs` | `input/process_10_keys` | 11.1 | `tests/input.bcyr:2` |
| `benches/engine.rs` | `input/mouse_button_edge` | 11.1 | `tests/input.bcyr:3` |
| `benches/engine.rs` | `render/camera_view_projection` | 11.1 | `tests/camera.bcyr:3` |
| `benches/engine.rs` | `render/null_renderer_frame` | 11.1 | `tests/camera.bcyr:4` |
| `benches/engine.rs` | `render/orbit_controller_apply` | 11.1 | `tests/camera.bcyr:3` |
| `benches/engine.rs` | `render/fly_controller_move` | 11.1 | `tests/camera.bcyr:4` |
| `benches/engine.rs` | `render/follow_controller` | 11.1 | `tests/camera.bcyr:4` |
| `benches/engine.rs` | `render/aabb_is_visible_100` | 11.1 | `tests/camera.bcyr:3` |
| `benches/engine.rs` | `render/null_renderer_10_commands` | 11.1 | `tests/camera.bcyr:5` |
| `benches/engine.rs` | `clock/tick` | 11.1 | `tests/clock.bcyr:2` |
| `benches/engine.rs` | `clock/consume_fixed` | 11.1 | `tests/clock.bcyr:2` |
| `benches/engine.rs` | `events/publish_100` | 11.1 | `tests/events.bcyr:2` |
| `benches/engine.rs` | `events/publish_drain_100` | 11.1 | `tests/events.bcyr:2` |
| `benches/engine.rs` | `events/multi_type_publish_drain` | 11.1 | `tests/events.bcyr:2` |
| `benches/engine.rs` | `game_loop/tick_10_entities` | 11.1 | `tests/clock.bcyr:2` |
| `benches/engine.rs` | `scheduler/run_4_systems` | 11.1 | `tests/scheduler.bcyr:2` |
| `benches/engine.rs` | `scheduler/run_10_systems` | 11.1 | `tests/scheduler.bcyr:2` |
| `benches/engine.rs` | `hierarchy/spawn_10_with_children` | 11.1 | `tests/spawn.bcyr:3` |
| `benches/engine.rs` | `hierarchy/propagate_1000_transforms` | 11.1 | `tests/hierarchy.bcyr:2` |
| `benches/engine.rs` | `resources/get_resource` | 11.1 | `tests/events.bcyr:3` |
| `benches/engine.rs` | `resources/get_resource_mut` | 11.1 | `tests/events.bcyr:3` |
| `benches/engine.rs` | `reload/diff_update_10` | 11.1 | `tests/scene_update.bcyr:3` |
| `benches/engine.rs` | `script/send_100_messages` | 11.1 | `tests/scripts/scripts.bcyr:3` |
| `benches/engine.rs` | `script/run_10_scripted_entities` | 11.1 | `tests/scripts/scripts.bcyr:3` |
| `benches/engine.rs` | `soorat/frame_empty` | 11.1 | `tests/rendering/frames.bcyr:3` |
| `benches/engine.rs` | `soorat/frame_10_sprites` | 11.1 | `tests/rendering/frames.bcyr:3` |
| `benches/engine.rs` | `soorat/frame_100_sprites` | 11.1 | `tests/rendering/frames.bcyr:3` |
| `benches/engine.rs` | `net/build_snapshot_100` | 11.1 | `tests/net/net.bcyr:3` |
| `benches/engine.rs` | `net/build_delta_100` | 11.1 | `tests/net/net.bcyr:3` |
| `benches/engine.rs` | `net/apply_snapshot_100` | 11.1 | `tests/net/net.bcyr:3` |
| `benches/engine.rs` | `net/snapshot_serde_100` | 11.1 | `tests/net/net.bcyr:3` |
| `benches/engine.rs` | `net/net_state_messaging` | 11.1 | `tests/net/net.bcyr:4` |
| `benches/engine.rs` | `animation/tick_no_transition` | 11.1 | `tests/animation.bcyr:3` |
| `benches/engine.rs` | `animation/tick_with_blend` | 11.1 | `tests/animation.bcyr:3` |
| `benches/engine.rs` | `animation/evaluate_10_transitions` | 11.1 | `tests/animation.bcyr:3` |
| `benches/engine.rs` | `navigation/grid_astar_20x20` | 11.1 | `tests/nav/nav.bcyr:3` |
| `benches/engine.rs` | `navigation/grid_astar_50x50` | 11.1 | `tests/nav/nav.bcyr:3` |
| `benches/engine.rs` | `navigation/flow_field_20x20` | 11.1 | `tests/nav/nav.bcyr:3` |
| `benches/engine.rs` | `navigation/nav_agent_step` | 11.1 | `tests/nav/nav.bcyr:4` |
| `benches/engine.rs` | `asset/register_100_assets` | 11.1 | `tests/assets.bcyr:2` |
| `benches/engine.rs` | `asset/lookup_by_path` | 11.1 | `tests/assets.bcyr:2` |
| `benches/engine.rs` | `asset/preprocess_pipeline_steps_for` | 11.1 | `tests/assets.bcyr:2` |
| `benches/engine.rs` | `scheduler_ordering/run_10_systems_ordered` | 11.1 | `tests/scheduler.bcyr:3` |
| `benches/engine.rs` | `scheduler_ordering/run_50_systems_4_stages` | 11.1 | `tests/scheduler.bcyr:3` |
| `benches/engine.rs` | `pool/acquire_release_100` | 11.1 | `tests/pool.bcyr:2` |
| `benches/engine.rs` | `pool/arena_alloc_reset` | 11.1 | `tests/pool.bcyr:3` |
| `benches/engine.rs` | `pool/simd_vec_apply_1000` | 11.1 | `tests/pool.bcyr:2` |
| `benches/engine.rs` | `pool/simd_vec_add_assign_1000` | 11.1 | `tests/pool.bcyr:2` |
| `benches/engine.rs` | `pool/soa3d_translate_1000` | 11.1 | `tests/pool.bcyr:3` |
| `benches/engine.rs` | `pool/soa3d_add_velocities_1000` | 11.1 | `tests/pool.bcyr:3` |
| `benches/engine.rs` | `archetype/insert_1000` | 11.1 | `tests/archetypes.bcyr:2` |
| `benches/engine.rs` | `archetype/query_1000` | 11.1 | `tests/archetypes.bcyr:2` |
| `benches/engine.rs` | `archetype/query2_1000` | 11.1 | `tests/archetypes.bcyr:2` |
| `benches/engine.rs` | `archetype/get_component` | 11.1 | `tests/archetypes.bcyr:2` |
| `benches/engine.rs` | `job/scope_100_jobs` | 11.1 | `tests/jobs.bcyr:2` |
| `benches/engine.rs` | `job/scope_1000_jobs` | 11.1 | `tests/jobs.bcyr:2` |
| `benches/engine.rs` | `physics/step_100_bodies` | 11.1 | `tests/physics/physics.bcyr:2` |
| `benches/personality.rs` | `personality/create` | 11.1 | `tests/behavior/behavior.bcyr:11` |
| `benches/personality.rs` | `personality/stimulate` | 11.1 | `tests/behavior/behavior.bcyr:17` |
| `benches/personality.rs` | `personality/decay` | 11.1 | `tests/behavior/behavior.bcyr:19` |
| `benches/personality.rs` | `personality/compose_prompt` | 11.1 | `tests/behavior/behavior.bcyr:23` |
| `benches/personality.rs` | `personality/process_stimuli_100` | 11.1 | `tests/behavior/behavior.bcyr:29` |
| `benches/personality.rs` | `personality/decay_all_100` | 11.1 | `tests/behavior/behavior.bcyr:37` |
| `benches/science.rs` | `science/chemistry/chemical_body_create` | 11.1 | `tests/chemistry/chemistry.bcyr:2` |
| `benches/science.rs` | `science/chemistry/chemical_body_builder` | 11.1 | `tests/chemistry/chemistry.bcyr:2` |
| `benches/science.rs` | `science/chemistry/geological_body_create` | 11.1 | `tests/chemistry/chemistry.bcyr:3` |
| `benches/science.rs` | `science/chemistry/radioactive_source_create` | 11.1 | `tests/chemistry/chemistry.bcyr:3` |
| `benches/science.rs` | `science/astronomy/celestial_circular` | 11.1 | `tests/astronomy/astronomy.bcyr:2` |
| `benches/science.rs` | `science/astronomy/celestial_elliptical` | 11.1 | `tests/astronomy/astronomy.bcyr:2` |
| `benches/science.rs` | `science/astronomy/weather_standard` | 11.1 | `tests/astronomy/astronomy.bcyr:3` |
| `benches/science.rs` | `science/astronomy/weather_builder` | 11.1 | `tests/astronomy/astronomy.bcyr:3` |
| `benches/science.rs` | `science/lore/culture_profile_create` | 11.1 | `tests/lore/lore.bcyr:2` |
| `benches/science.rs` | `science/lore/culture_profile_builder` | 11.1 | `tests/lore/lore.bcyr:2` |
| `benches/science.rs` | `science/lore/stochastic_uniform` | 11.1 | `tests/lore/lore.bcyr:3` |
| `benches/science.rs` | `science/lore/stochastic_normal` | 11.1 | `tests/lore/lore.bcyr:3` |
| `benches/voice_bench.rs` | `voice/voice_source_create` | 11.1 | `tests/voice/talk.bcyr:3` |
| `benches/voice_bench.rs` | `voice/voice_source_builder` | 11.1 | `tests/voice/talk.bcyr:3` |
| `benches/voice_bench.rs` | `voice/creature_voice_create` | 11.1 | `tests/voice/talk.bcyr:3` |
| `benches/voice_bench.rs` | `voice/creature_voice_builder` | 11.1 | `tests/voice/talk.bcyr:4` |
| `benches/voice_bench.rs` | `voice/voice_insert_component` | 11.1 | `tests/voice/talk.bcyr:4` |

## Examples

| File | Name | Phase | Ported by |
|---|---|---|---|
| `examples/audio_demo.rs` | `audio_demo` | 11.1 | `docs/examples/audio_demo.cyr` |
| `examples/behavior_demo.rs` | `behavior_demo` | 11.1 | `docs/examples/behavior_demo.cyr` |
| `examples/dynamics_demo.rs` | `dynamics_demo` | 11.1 | `docs/examples/dynamics_demo.cyr` |
| `examples/game_loop.rs` | `game_loop` | 11.1 | `docs/examples/game_loop.cyr` |
| `examples/multiplayer_demo.rs` | `multiplayer_demo` | 11.1 | `docs/examples/multiplayer_demo.cyr` |
| `examples/physics_demo.rs` | `physics_demo` | 11.1 | `docs/examples/physics_demo.cyr` |
| `examples/scene_loader.rs` | `scene_loader` | 11.1 | `docs/examples/scene_loader.cyr` |
| `examples/scripting_demo.rs` | `scripting_demo` | 11.1 | `docs/examples/scripting_demo.cyr` |

## Fuzz targets

| File | Name | Phase | Ported by |
|---|---|---|---|
| `fuzz/fuzz_targets/fuzz_asset_path.rs` | `fuzz_asset_path` | 4.2 | `tests/files.fcyr:4` |
| `fuzz/fuzz_targets/fuzz_input.rs` | `fuzz_input` | 5.1 | `tests/input.fcyr:4` |
| `fuzz/fuzz_targets/fuzz_scene_load.rs` | `fuzz_scene_load` | 4.3 | `tests/scene.fcyr:4` |
| `fuzz/fuzz_targets/fuzz_world.rs` | `fuzz_world` | 2.3 | `tests/world.fcyr:2` |
