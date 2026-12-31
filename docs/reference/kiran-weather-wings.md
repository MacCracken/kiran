# kiran-weather-wings.cyr

What weather does, each behind that and the bundle that it is for: dist/kiran-weather-heat.cyr warms and cools, dist/kiran-weather-wings.cyr carries wings, dist/kiran-weather-bodies.cyr pushes bodies, dist/kiran-weather-plants.cyr waters plants, and dist/kiran-weather-audio.cyr is heard, behind kiran-audio-made.cyr.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## weather_wings

Wind that carries wings: for programs with the bundles for weather and for wings.

```cyrius
kiran_wings_by_weather(world, &err)?;                      # behind kiran_weather_start and kiran_wings_start
```

```cyrius
# Lets the wind carry wings from now on. `Ok`, or `Err` without kiran_weather_start or kiran_wings_start.
fn kiran_wings_by_weather(w: *KiranWorld, err: *KiranError): Result
```
