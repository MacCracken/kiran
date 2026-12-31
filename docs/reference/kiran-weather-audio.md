# kiran-weather-audio.cyr

What weather does, each behind that and the bundle that it is for: dist/kiran-weather-heat.cyr warms and cools, dist/kiran-weather-wings.cyr carries wings, dist/kiran-weather-bodies.cyr pushes bodies, dist/kiran-weather-plants.cyr waters plants, and dist/kiran-weather-audio.cyr is heard, behind kiran-audio-made.cyr.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## weather_sound

Weather that is heard: rain and wind as strong as they are at the ears, and thunder as long after
its lightning as it is away. For programs with the bundles for weather and for sounds that are made.

```cyrius
kiran_audio_hear_weather(world, &err)?;    # behind kiran_weather_start and kiran_audio_make_sounds
```

It comes from all around, and is as loud as the bus for ambient sounds. A `weather` of a level, which is a sound at a
place, is heard besides.

```cyrius
# Lets the weather of a world be heard from now on. `Ok`, or `Err` without kiran_weather_start or
# kiran_audio_make_sounds.
fn kiran_audio_hear_weather(w: *KiranWorld, err: *KiranError): Result
```
