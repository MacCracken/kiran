# kiran-wings.cyr

dist/kiran-wings.cyr: wings that carry. It goes behind kiran-dynamics.cyr, pavan.cyr and kiran-physics-3d.cyr.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## wings

Wings that carry: air lifts and brakes whatever has a KiranAeroSurface, as fast as it moves through it.
The air is pavan's, thinner the higher it gets.

```cyrius
kiran_wings_start(world, &err)?;                          # behind kiran_physics_start, before any level is loaded
kiran_wings_wind(world, 5.0, 0.0, 0.0);                    # m/s
...
kiran_aero_angle(elevator, 0.05);                          # this is how a game steers
kiran_physics_step(world, &err)?;
```

```cyrius
wing = { area = 2, angle = 5 }                             # in a level, in m² and degrees
```

A wing is a body itself or hangs on one: two wings, a tail and a rudder on a plane each push it where they are, and
that is what turns it. It looks along -z, as cameras do, and y is above it.

Up to its stall it carries by the lifting line for wings with ends (Helmbold's, as pavan has it), and brakes by its
own drag and by what carrying costs. Beyond that it is a plate more and more, by Viterna and Corrigan (Fixed Pitch
Rotor Performance of Large Horizontal Axis Wind Turbines, NASA, 1982), as NREL's programs have it. Air that comes from
behind counts like air from the front, and what goes along the wing doesn't count.

```cyrius
# The air of a world, a resource: `wind` is how fast it goes, in m/s along the axes of the world. `air` says that for a
# place, in the place of `wind`, or is 0: a function `fn(world: *KiranWorld, entity, out: *f64)` for climates. `many`
# is told before it is asked for all wings, and after that: `fn(world, on)`, or 0. `wings` and `bodies` are what a step
# works with: a KiranWingThere for each wing, and a KiranWingBody for each body that carries some.
struct KiranWings { wind: f64[3]; air; many; wings: KiranStore; bodies: KiranStore; }

# The force of the air on a wing that moves through it by `forward` to its front and by `rises` above itself, both in
# m/s: how much of it goes to its front, into out[0], and how much above, into out[1], in N. The air has this density in
# kg/m³. Returns 0 without any force, and both are 0 then. Its `angle_of_attack` doesn't count: that is between it and
# its body.
fn kiran_wing_force(s: *KiranAeroSurface, density: f64, forward: f64, rises: f64, out: *f64): i64

# A wing in a step: along the axes of the world, which way is to its front and above it, where it is from the middle of
# the body that carries it, and how fast that place moves through the air, to its front, into `goes`, and above it, into
# `rises`. `pulls` and `lifts` are the force of the air on it in these two directions at the beginning of the step. As
# so many N for each m/s, `drag` is that force against the way that it goes and `lift` that across it, and `grows` how
# much more that is for each m/s that it rises. `next` is the next wing of the same body, or -1.
struct KiranWingThere {
    wing: *KiranAeroSurface; next; front: ImVec3; above: ImVec3; place: ImVec3; goes: f64; rises: f64;
    pulls: f64; lifts: f64; drag: f64; lift: f64; grows: f64;
}

# A body with wings: whose it is, and the first and the last of them.
struct KiranWingBody { entity; first; last; }

# Six equations for a body: how much faster it gets along the three axes and around them. `rows` are the six factors of
# each, and `right` the other side.
struct KiranWingSums { rows: f64[36]; right: f64[6]; }

# How a body is moved: 1 / its mass, and what turns a force around its middle into how much faster it spins.
struct KiranWingEase { mass: f64; turn: ImMat3; }

# Says how fast the air goes, in m/s along the axes of the world. Returns 1, or 0 before kiran_wings_start.
fn kiran_wings_wind(w: *KiranWorld, x: f64, y: f64, z: f64): i64

# Lets wings carry in a world from now on, in still air, and lets levels say who has one. So it comes before any level
# is spawned, and behind kiran_physics_start. `Ok`, or `Err` without a KiranPhysics or without memory.
fn kiran_wings_start(w: *KiranWorld, err: *KiranError): Result
```
