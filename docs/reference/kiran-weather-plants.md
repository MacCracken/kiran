# kiran-weather-plants.cyr

What weather does, each behind that and the bundle that it is for: dist/kiran-weather-heat.cyr warms and cools, dist/kiran-weather-wings.cyr carries wings, dist/kiran-weather-bodies.cyr pushes bodies, dist/kiran-weather-plants.cyr waters plants, and dist/kiran-weather-audio.cyr is heard, behind kiran-audio-made.cyr.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## weather_plants

Rain that waters plants: for programs with the bundles for weather and for plants.

```cyrius
kiran_plants_by_weather(world, &err)?;                     # behind kiran_weather_start and kiran_plants_start
```

It only gets wetter by that: what a level or a game says of the `water` that a plant has is what it has without rain,
and 150 mm more fill soil that was dry. Snow has to melt first, which is the game's to say.

```cyrius
# Lets rain water plants from now on. `Ok`, or `Err` without kiran_weather_start.
fn kiran_plants_by_weather(w: *KiranWorld, err: *KiranError): Result
```
