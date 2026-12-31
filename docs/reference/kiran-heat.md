# kiran-heat.cyr

dist/kiran-heat.cyr: heat that flows, and melts things. It goes behind kiran-dynamics.cyr and ushma.cyr. dist/kiran-heat-bodies.cyr: bodies that touch give each other heat. It goes behind that and one of the bundles for physics.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## heat

Heat that flows: things cool down to what is around them and glow, warm up what they touch, and melt,
boil and freeze. The materials are ushma's.

```cyrius
kiran_heat_start(world, 293.15, &err)?;                    # 20 °C all around; before any level is loaded
...
kiran_heat_run(world, dt, &err)?;                          # once in a frame, or in a step
var many = kiran_drain<KiranPhaseChange>(events);          # what has melted, boiled or frozen
```

```cyrius
heat = { of = "water", mass = 0.2, temperature = -5 }      # in a level, in °C
```

Something has one temperature all through. That is right for what is small or conducts well, and close enough for a
game. Things that touch are told by kiran_heat_touch; with heat_bodies.cyr, a bundle of its own, bodies that touch
do so by themselves.

```cyrius
# An event: an entity was solid, liquid or a gas, and is something else now.
struct KiranPhaseChange { entity; was: KiranThermalPhase; is: KiranThermalPhase; }

# Two that touch: a and b.
struct KiranHeatTouch { a; b; }

# The heat of a world, a resource. `surroundings` is how warm it is around everything, in K. `touches` are `count`
# KiranHeatTouch with room for `room`, in the order in which they began. `air` says how warm it is around an entity,
# in the place of `surroundings`, or is 0: a function `fn(world: *KiranWorld, entity, out: *f64)` for climates. `many`
# is told before it is asked for all of them, and after that: `fn(world, on)`, or 0.
struct KiranHeat { surroundings: f64; touches; count; room; air; many; }

# Makes it a piece of one of ushma's materials: US_MATERIAL_IRON and so on, `mass` kg and `temperature` K, with the
# area of a cube of that mass. What it is at that temperature it is. Returns 1, or 0 when there is no such material.
fn kiran_thermal_of(b: *KiranThermalBody, material, temperature: f64, mass: f64): i64

# Lets it be in air of so many K for dt seconds: the air takes heat away by `exchange`, and it glows by `emissivity`,
# both by its area. How strongly it glows is as at the beginning of the time, and of each part of it. Returns whether
# it has melted, boiled or frozen.
fn kiran_thermal_air(b: *KiranThermalBody, air: f64, dt: f64): i64

# Lets two touch for dt seconds, with one of their six sides, that of the smaller one: heat goes from the hotter to the
# colder one through half of each. Returns 1 when a has melted, boiled or frozen, 2 for b, and 3 for both.
fn kiran_thermal_touch(a: *KiranThermalBody, b: *KiranThermalBody, dt: f64): i64

# Says that two entities touch from now on, or with 0 that they no longer do. In which order they are named doesn't
# matter, and neither does whether they have a KiranThermalBody yet. `Ok`, or `Err` before kiran_heat_start or without
# memory.
fn kiran_heat_touch(w: *KiranWorld, a, b, touching, err: *KiranError): Result

# Lets heat flow for dt seconds, in the whole world: first between those that touch, in the order in which they began
# to, and then between each and the air around it. What has melted, boiled or frozen is told by a KiranPhaseChange.
# `Ok` with how many have, 0 without kiran_heat_start; `Err` without memory for one of the events, and then all else
# is done.
fn kiran_heat_run(w: *KiranWorld, dt: f64, err: *KiranError): Result

# Lets heat flow in a world from now on, in surroundings of so many K, and lets levels say how hot something is. So it
# comes before any level is spawned. Called again it changes only the surroundings. `Ok`, or `Err` without memory, or
# for no temperature.
fn kiran_heat_start(w: *KiranWorld, surroundings: f64, err: *KiranError): Result
```
