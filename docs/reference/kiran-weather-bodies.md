# kiran-weather-bodies.cyr

What weather does, each behind that and the bundle that it is for: dist/kiran-weather-heat.cyr warms and cools, dist/kiran-weather-wings.cyr carries wings, dist/kiran-weather-bodies.cyr pushes bodies, dist/kiran-weather-plants.cyr waters plants, and dist/kiran-weather-audio.cyr is heard, behind kiran-audio-made.cyr.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## weather_bodies

Wind that pushes bodies: for programs with the bundles for weather and for physics, in 2D or in
3D.

```cyrius
kiran_physics_by_weather(world, &err)?;                    # behind kiran_weather_start and kiran_physics_start
```

The air takes along whatever goes slower than the wind, and brakes what goes faster, by its size and its mass. That is
for bodies whose mass is said, with `mass` in their `physics` or by kiran_collider_mass: one for which nobody has said
it has 1 kg for each cubic metre, and would fly away like a balloon. What has wings is left to them.

```cyrius
# Lets the wind push bodies from now on. `Ok`, or `Err` without kiran_weather_start or kiran_physics_start, or without
# memory.
fn kiran_physics_by_weather(w: *KiranWorld, err: *KiranError): Result
```
