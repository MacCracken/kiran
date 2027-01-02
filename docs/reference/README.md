# All calls

Every public function, record, enum, trait and constant of kiran, by the bundle that has it: 1,093 functions. These pages are written from the comments in the code by `scripts/reference.py`. For a beginning see [making a game](../guides/making-a-game.md).

- **`Result`** is `Ok` or `Err` with a value. The words of an `Err` are in the `KiranError` that the caller has given, see `kiran_error_text`. With 0 in its place nothing is told but the code.
- **A function that says of itself "Returns 1, or 0 …"** has failed with 0, and has changed nothing then.
- **An address that is returned can be 0**, for nothing, where its comment says so.
- **`…_init` and `…_drop`** go together: what owns memory is given back by its `_drop`, unless a world has it by then.

| Bundle | Modules | Functions |
|---|---|---:|
| [`kiran.cyr`](kiran.md) | [text](kiran.md#text), [error](kiran.md#error), [sum](kiran.md#sum), [wide](kiran.md#wide), [exact](kiran.md#exact), [files](kiran.md#files), [table](kiran.md#table), [words](kiran.md#words), [keys](kiran.md#keys), [scene](kiran.md#scene), [scene_make](kiran.md#scene_make), [store](kiran.md#store), [world](kiran.md#world), [clock](kiran.md#clock), [world_time](kiran.md#world_time), [changes](kiran.md#changes), [events](kiran.md#events), [commands](kiran.md#commands), [scheduler](kiran.md#scheduler), [states](kiran.md#states), [archetypes](kiran.md#archetypes), [floats](kiran.md#floats), [pool](kiran.md#pool), [jobs](kiran.md#jobs), [hierarchy](kiran.md#hierarchy), [turn](kiran.md#turn), [transform](kiran.md#transform), [parts](kiran.md#parts), [scene_check](kiran.md#scene_check), [origin](kiran.md#origin), [spawn](kiran.md#spawn), [body_spot](kiran.md#body_spot), [scene_update](kiran.md#scene_update), [scene_save](kiran.md#scene_save), [watch](kiran.md#watch), [reload](kiran.md#reload), [input](kiran.md#input), [actions](kiran.md#actions), [game](kiran.md#game), [camera](kiran.md#camera), [frustum](kiran.md#frustum), [controllers](kiran.md#controllers), [sight](kiran.md#sight), [follow](kiran.md#follow), [player](kiran.md#player), [values](kiran.md#values), [menus](kiran.md#menus), [grading](kiran.md#grading), [render](kiran.md#render), [document](kiran.md#document), [animation](kiran.md#animation), [gizmos](kiran.md#gizmos), [profiler](kiran.md#profiler), [assets](kiran.md#assets), [loader](kiran.md#loader), [preprocess](kiran.md#preprocess), [log](kiran.md#log) | 433 |
| [`kiran-physics.cyr`](kiran-physics.md) | [bodies](kiran-physics.md#bodies), [motion_2d](kiran-physics.md#motion_2d), [physics](kiran-physics.md#physics), [physics_shapes](kiran-physics.md#physics_shapes), [body_spot_2d](kiran-physics.md#body_spot_2d), [physics_scene](kiran-physics.md#physics_scene), [bodies_shown](kiran-physics.md#bodies_shown) | 44 |
| [`kiran-physics-3d.cyr`](kiran-physics-3d.md) | [bodies](kiran-physics-3d.md#bodies), [motion_3d](kiran-physics-3d.md#motion_3d), [physics](kiran-physics-3d.md#physics), [physics_shapes](kiran-physics-3d.md#physics_shapes), [body_spot_3d](kiran-physics-3d.md#body_spot_3d), [physics_scene](kiran-physics-3d.md#physics_scene), [bodies_shown](kiran-physics-3d.md#bodies_shown) | 45 |
| [`kiran-fluids.cyr`](kiran-fluids.md) | [fluids](kiran-fluids.md#fluids), [taps](kiran-fluids.md#taps) | 26 |
| [`kiran-fluid-bodies.cyr`](kiran-fluid-bodies.md) | [fluid_bodies](kiran-fluid-bodies.md#fluid_bodies) | 1 |
| [`kiran-navigation.cyr`](kiran-navigation.md) | [nav](kiran-navigation.md#nav), [walk](kiran-navigation.md#walk) | 13 |
| [`kiran-navigation-bodies.cyr`](kiran-navigation-bodies.md) | [walk_bodies](kiran-navigation-bodies.md#walk_bodies) | 2 |
| [`kiran-audio.cyr`](kiran-audio.md) | [sounds](kiran-audio.md#sounds), [mix](kiran-audio.md#mix), [sound_steps](kiran-audio.md#sound_steps), [sound_later](kiran-audio.md#sound_later) | 69 |
| [`kiran-loudspeaker.cyr`](kiran-loudspeaker.md) | [loudspeaker](kiran-loudspeaker.md#loudspeaker), [sound_card](kiran-loudspeaker.md#sound_card) | 7 |
| [`kiran-audio-files.cyr`](kiran-audio-files.md) | [sound_files](kiran-audio-files.md#sound_files) | 2 |
| [`kiran-audio-made.cyr`](kiran-audio-made.md) | [sound_made](kiran-audio-made.md#sound_made) | 1 |
| [`kiran-acoustics.cyr`](kiran-acoustics.md) | [acoustics](kiran-acoustics.md#acoustics), [rooms](kiran-acoustics.md#rooms) | 48 |
| [`kiran-voice.cyr`](kiran-voice.md) | [voices](kiran-voice.md#voices), [speech](kiran-voice.md#speech), [calls](kiran-voice.md#calls), [talk](kiran-voice.md#talk) | 23 |
| [`kiran-media.cyr`](kiran-media.md) | [media](kiran-media.md#media), [film_sound](kiran-media.md#film_sound), [films](kiran-media.md#films) | 15 |
| [`kiran-models.cyr`](kiran-models.md) | [looks](kiran-models.md#looks), [models](kiran-models.md#models), [figures](kiran-models.md#figures), [shelf](kiran-models.md#shelf), [stage](kiran-models.md#stage) | 46 |
| [`kiran-images.cyr`](kiran-images.md) | [filters](kiran-images.md#filters), [tones](kiran-images.md#tones) | 16 |
| [`kiran-rendering.cyr`](kiran-rendering.md) | [soorat](kiran-rendering.md#soorat), [card](kiran-rendering.md#card) | 18 |
| [`kiran-menus.cyr`](kiran-menus.md) | [letters](kiran-menus.md#letters), [menu_show](kiran-menus.md#menu_show) | 6 |
| [`kiran-window.cyr`](kiran-window.md) | [window](kiran-window.md#window) | 4 |
| [`kiran-net.cyr`](kiran-net.md) | [net](kiran-net.md#net), [net_text](kiran-net.md#net_text), [net_sync](kiran-net.md#net_sync), [net_channel](kiran-net.md#net_channel), [net_wire](kiran-net.md#net_wire), [net_line](kiran-net.md#net_line), [net_share](kiran-net.md#net_share) | 115 |
| [`kiran-script.cyr`](kiran-script.md) | [script](kiran-script.md#script), [script_answer](kiran-script.md#script_answer), [script_run](kiran-script.md#script_run) | 37 |
| [`kiran-script-audio.cyr`](kiran-script-audio.md) | [script_sound](kiran-script-audio.md#script_sound) | 1 |
| [`kiran-script-voice.cyr`](kiran-script-voice.md) | [script_voice](kiran-script-voice.md#script_voice) | 1 |
| [`kiran-ai.cyr`](kiran-ai.md) | [daimon](kiran-ai.md#daimon), [ask](kiran-ai.md#ask) | 27 |
| [`kiran-ai-voice.cyr`](kiran-ai-voice.md) | [ask_voice](kiran-ai-voice.md#ask_voice) | 1 |
| [`kiran-dynamics.cyr`](kiran-dynamics.md) | [dynamics](kiran-dynamics.md#dynamics) | 15 |
| [`kiran-heat.cyr`](kiran-heat.md) | [heat](kiran-heat.md#heat) | 6 |
| [`kiran-heat-bodies.cyr`](kiran-heat-bodies.md) | [heat_bodies](kiran-heat-bodies.md#heat_bodies) | 1 |
| [`kiran-wear.cyr`](kiran-wear.md) | [wear](kiran-wear.md#wear) | 4 |
| [`kiran-wings.cyr`](kiran-wings.md) | [wings](kiran-wings.md#wings) | 3 |
| [`kiran-behavior.cyr`](kiran-behavior.md) | [behavior](kiran-behavior.md#behavior), [cognition](kiran-behavior.md#cognition) | 21 |
| [`kiran-creatures.cyr`](kiran-creatures.md) | [creatures](kiran-creatures.md#creatures) | 8 |
| [`kiran-brain.cyr`](kiran-brain.md) | [brain](kiran-brain.md#brain) | 3 |
| [`kiran-ai-behavior.cyr`](kiran-ai-behavior.md) | [ask_moods](kiran-ai-behavior.md#ask_moods) | 1 |
| [`kiran-biology.cyr`](kiran-biology.md) | [biology](kiran-biology.md#biology), [germs](kiran-biology.md#germs), [runners](kiran-biology.md#runners) | 22 |
| [`kiran-plants.cyr`](kiran-plants.md) | [plants](kiran-plants.md#plants) | 2 |
| [`kiran-chemistry.cyr`](kiran-chemistry.md) | [chemistry](kiran-chemistry.md#chemistry) | 9 |
| [`kiran-decays.cyr`](kiran-decays.md) | [decays](kiran-decays.md#decays) | 3 |
| [`kiran-astronomy.cyr`](kiran-astronomy.md) | [astronomy](kiran-astronomy.md#astronomy) | 11 |
| [`kiran-orbits.cyr`](kiran-orbits.md) | [orbits](kiran-orbits.md#orbits) | 3 |
| [`kiran-weather.cyr`](kiran-weather.md) | [sky](kiran-weather.md#sky), [weather](kiran-weather.md#weather) | 8 |
| [`kiran-weather-heat.cyr`](kiran-weather-heat.md) | [weather_heat](kiran-weather-heat.md#weather_heat) | 1 |
| [`kiran-weather-wings.cyr`](kiran-weather-wings.md) | [weather_wings](kiran-weather-wings.md#weather_wings) | 1 |
| [`kiran-weather-bodies.cyr`](kiran-weather-bodies.md) | [weather_bodies](kiran-weather-bodies.md#weather_bodies) | 1 |
| [`kiran-weather-plants.cyr`](kiran-weather-plants.md) | [weather_plants](kiran-weather-plants.md#weather_plants) | 1 |
| [`kiran-weather-audio.cyr`](kiran-weather-audio.md) | [weather_sound](kiran-weather-audio.md#weather_sound) | 1 |
| [`kiran-lore.cyr`](kiran-lore.md) | [lore](kiran-lore.md#lore) | 7 |
| [`kiran-chance.cyr`](kiran-chance.md) | [chance](kiran-chance.md#chance) | 3 |
| [`kiran-audio-bodies.cyr`](kiran-audio-bodies.md) | [sound_bodies](kiran-audio-bodies.md#sound_bodies) | 1 |
