# kiran-fluids.cyr

dist/kiran-fluids.cyr: water as drops, and taps. A program lists it behind the core and pravash's bundle.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## fluids

Water as drops that push each other, on pravash, and what a game says of taps and of things in the
water.

```cyrius
var water: KiranFluid;
kiran_fluid_pool(&water, PvVec3_new(0.0, 0.0, 0.0), PvVec3_new(4.0, 2.0, 0.0), 0.05, 0, &err)?;
kiran_fluid_fill(&water, PvVec3_new(0.0, 0.0, 0.0), PvVec3_new(4.0, 1.0, 0.0), &err)?;
kiran_set_resource(world, &water, &err)?;
...
while (kiran_clock_consume(clock) == 1) { kiran_fluid_flow(world, 1.0 / 60.0, &err)?; }
```

kiran_fluid_flow (taps.cyr) lets taps pour and the water flow for as long as it is told. With fluid_bodies.cyr, a
bundle of its own behind the ones for physics and for fluids, things float as well.

```cyrius
# A liquid: how dense it is in kg/m³, how thick in Pa·s, its surface tension in N/m, and how fast sound goes in it, in
# m/s. pravash has some: kiran_fluid_material(&m, &PV_FLUID_MATERIAL_OIL).
struct KiranFluidMaterial { density: f64; viscosity: f64; surface_tension: f64; speed_of_sound: f64; }

# What the JSON of a KiranFluidEmitter says. These are also the first fields of one.
struct KiranFluidEmitterDef {
    material: KiranFluidMaterial; rate: f32; velocity: f32[3]; spread: f32; max_particles: u64; active: bool;
}

# A tap: so many drops a second come out where its entity is, with this velocity in metres a second as seen from the
# entity, so that a tap which is turned pours another way. `spread` is how wide the jet opens, in radians: 0 for a
# straight one, and π for half a ball. At most `max_particles` of its drops are there at a time; then it waits. What
# comes out is the water that is there: `material` is for the game, for a colour or a sound.
#
# `waiting` is the part of a drop that is due but not whole yet, without any error, `poured` how many have come out
# since it began, and `alive` how many of them are there.
struct KiranFluidEmitter {
    material: KiranFluidMaterial; rate: f32; velocity: f32[3]; spread: f32; max_particles: u64; active: bool;
    waiting: KiranSum64; poured; alive;
}

# What the JSON of a KiranFluidBody says, and the first fields of one.
struct KiranFluidBodyDef { volume: f32; drag_coefficient: f32; calm: bool; }

# Something that water lifts and slows: how many m³ it takes up, and how much water slows it, from 0 for not at all to
# about 1. It pushes the water out of its way, unless it is `calm`.
#
# After a kiran_fluid_flow with fluid_bodies.cyr, `submerged` says whether some of it is under water, `under` how
# much, from 0 to 1, and `buoyancy_force` how strongly it was lifted, in newtons. `leaned` is that file's own.
struct KiranFluidBody {
    volume: f32; drag_coefficient: f32; calm: bool;
    submerged: bool; under: f32; buoyancy_force: f32[3]; leaned: f64[3];
}

# The water of a world, a resource. `config` is pravash's: how long a step is, gravity, how far drops feel each other,
# and the walls. `count` drops are at `particles`; kiran_fluid_particle has one. A drop that a tap makes weighs `drop`
# kilograms, and drops are about `distance` apart when they lie still. When `active` is false nothing flows.
# `free` is for water with air above it, whose drops never pull at each other.
#
# `from` has the entity of the tap for each drop, and `room` is for how many there is room. `clock` adds up what is
# left of the time between two steps. `begin`, `touch` and `end` are functions for whoever takes part in a flow, or 0.
# `arena` is for what a flow needs until it is over, see _kiran_arena_again.
struct KiranFluid {
    solver: PvSphSolver; config: PvFluidConfig;
    particles: *PvFluidParticle; from: *i64; count; room;
    viscosity: f64; drop: f64; distance: f64; active: bool; free: bool;
    clock: KiranClock; begin; touch; end; floaters; arena: i64[1];
}

# One of pravash's materials, or one that the game has made with PvFluidMaterial_custom.
fn kiran_fluid_material(m: *KiranFluidMaterial, from: *PvFluidMaterial): i64

# A tap that pours 100 drops a second straight down, a metre a second fast, and up to 1,000 of them.
fn kiran_fluid_emitter_init(e: *KiranFluidEmitter, material: *KiranFluidMaterial): i64

# A tap that is what `def` says, such as one from JSON, at its beginning.
fn kiran_fluid_emitter_from(e: *KiranFluidEmitter, def: *KiranFluidEmitterDef): i64

# So many drops a second.
fn kiran_fluid_emitter_rate(e: *KiranFluidEmitter, rate: f32): i64

# How fast they come out and in which direction, as seen from the entity.
fn kiran_fluid_emitter_velocity(e: *KiranFluidEmitter, x: f32, y: f32, z: f32): i64

# How wide the jet opens, in radians.
fn kiran_fluid_emitter_spread(e: *KiranFluidEmitter, spread: f32): i64

# How many of its drops there may be at a time.
fn kiran_fluid_emitter_most(e: *KiranFluidEmitter, many): i64

# How many drops a tap has to make when dt seconds have gone by, at most `max_particles`. What is less than a drop
# waits for the next time, without any error. A time or a rate below 0, or one that is no number, adds nothing.
# kiran_fluid_flow asks and makes them by itself; this is for a game that does without it.
fn kiran_fluid_emitter_due(e: *KiranFluidEmitter, dt: f32): i64

# Something of so many m³, which water slows a little.
fn kiran_fluid_body_init(b: *KiranFluidBody, volume: f32): i64

# One that is what `def` says.
fn kiran_fluid_body_from(b: *KiranFluidBody, def: *KiranFluidBodyDef): i64

# How much water slows it.
fn kiran_fluid_body_drag(b: *KiranFluidBody, drag: f32): i64

# Whether it leaves the water alone, and only gets lifted and slowed.
fn kiran_fluid_body_calm(b: *KiranFluidBody, calm: bool): i64

# How strongly a liquid of this density lifts it (Archimedes) when `part` of it, from 0 to 1, is under water: against
# gravity (x, y, z) in m/s², into the three f32s at `out`, in newtons. Each is the f32 nearest to the exact one.
fn kiran_fluid_body_buoyancy(b: *KiranFluidBody, density: f64, x: f64, y: f64, z: f64, part: f32, out: *f32): i64

# Begins without a drop, by settings of pravash's and for a liquid that is so thick, in Pa·s. `Err` when it can't work
# with these. How to choose them so that water lies still is no small matter: kiran_fluid_pool does it.
fn kiran_fluid_init(f: *KiranFluid, config: *PvFluidConfig, viscosity: f64, err: *KiranError): Result

# 1.1.0's water: a square of a metre, with pravash's PvFluidConfig_water_2d. A few drops fall and splash in it. A pool
# of them boils, since each step is too long for how stiff that water is.
fn kiran_fluid_water_2d(f: *KiranFluid, err: *KiranError): Result

# A pool from the corner `low` to the corner `high`, for water that lies still, or for another liquid if `material`
# isn't 0. Drops are about `distance` apart: half as far is four times as many of them, or eight times in depth. With
# the same z for both corners all is in the plane of x and y.
#
# At this distance drops can't be as thin as real water, or they would never come to rest. They are as thick as it
# takes: 5 cm apart in a pool of 1 m they flow like cold honey (36 Pa·s), and the finer the drops the thinner they are.
# And they give way a little, at the bottom of a full pool by about 3 %.
fn kiran_fluid_pool(f: *KiranFluid, low: PvVec3, high: PvVec3, distance: f64, material: *KiranFluidMaterial,
  err: *KiranError): Result

# Gives the memory back.
fn kiran_fluid_free(f: *KiranFluid): i64

# How many drops there are.
fn kiran_fluid_count(f: *KiranFluid): i64

# Drop i, to read and to write, or 0. It is another one after a drop is removed, and elsewhere after one is added.
fn kiran_fluid_particle(f: *KiranFluid, i): *PvFluidParticle

# Adds a drop, PvFluidParticle_new_2d(x, y, water.drop) or another one. `Ok` with its number.
fn kiran_fluid_add(f: *KiranFluid, p: *PvFluidParticle, err: *KiranError): Result

# Takes drop i away. The last one gets its number. Returns whether there was one.
fn kiran_fluid_remove(f: *KiranFluid, i): i64

# Takes all drops away.
fn kiran_fluid_clear(f: *KiranFluid): i64

# Fills the box from the corner `low` to the corner `high` with drops that lie still, in rows. `Ok` with how many.
fn kiran_fluid_fill(f: *KiranFluid, low: PvVec3, high: PvVec3, err: *KiranError): Result

# One step of the water, as long as `config.dt` says, by itself: no tap pours and nothing floats. `Ok` with how many
# drops have moved, 0 when it isn't active. `Err` when pravash can't go on: some drop is faster than a number can say,
# as with settings that are too stiff, or there is no memory.
fn kiran_fluid_advance(f: *KiranFluid, err: *KiranError): Result

# The same for the world's KiranFluid. `Ok` with 0 when it has none.
fn kiran_fluid_step(w: *KiranWorld, err: *KiranError): Result
```

## taps

Lets the water of a world flow, and its taps pour into it.

A tap is a KiranFluidEmitter on an entity. Its drops come out where the entity is in the world. New drops come side
by side, over an opening that is as wide as the water needs which comes out: so many drops at that speed are then as
far apart as they lie in a pool. Where each comes out follows from how many came before it, by the golden ratio and
the like (Roberts, 2018), so a game pours the same way every time and everywhere.

```cyrius
# A tap that pours in a flow: whose, where in the world and which way, how fast, and how wide its opening is: a width
# in flat water, and else an area. `across` and `over` are two directions square to its jet.
struct KiranPouring {
    entity; tap: *KiranFluidEmitter;
    at: f64[3]; along: f64[3]; across: f64[3]; over: f64[3];
    speed: f64; open: f64; tilt: f64;
}

# Lets the water of the world's KiranFluid flow for so many seconds, in as many steps as that takes; what is left over
# counts the next time. Taps pour meanwhile, and what floats is lifted and slowed if kiran_fluid_carry was called.
# Call it with the length of a step before each kiran_physics_step, or once in a frame.
#
# `Ok` with how many steps the water took, 0 without water or when it isn't active. `Err` without memory, or when the
# water can't flow on, see kiran_fluid_advance: the steps before that are done, the rest of the time counts the next
# time, and what floats gets nothing of it.
fn kiran_fluid_flow(w: *KiranWorld, seconds: f64, err: *KiranError): Result
```
