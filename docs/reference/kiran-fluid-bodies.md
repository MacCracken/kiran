# kiran-fluid-bodies.cyr

dist/kiran-fluid-bodies.cyr: things that float. It goes behind kiran-fluids.cyr and one of the bundles for physics.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## fluid_bodies

Bodies in the water: they float or sink, are slowed, and push the water out of their way. A
program lists it behind the core, one of the bundles for physics, and the one for fluids.

```cyrius
kiran_physics_start(world, 0, &err)?;
kiran_fluid_carry(world, &err)?;                     # once there is a KiranFluid
...
while (kiran_clock_consume(clock) == 1) {
    kiran_fluid_flow(world, 1.0 / 60.0, &err)?;      # as long as a step of physics
    kiran_physics_step(world, &err)?;
}
```

Whoever has a body and a KiranFluidBody takes part. The walls of a KiranFluid hold only the water: what floats needs
a floor and walls in physics, or it is washed away over the edge. How water carries a body is worked out simply (ADR
014):

- The water around it has a level, the mean of the highest drops to each side. The body is cut into small equal
parts,
  and each is lifted by as much as the water weighs that it takes the place of, as far as it is below that level
  (Archimedes). So a crate that has tipped is righted again.
- Each part that is under water is slowed by the speed at which it goes through it: by the square of that
(Rayleigh),
  and at the surface also by the speed itself, for what goes away in waves.
- Drops that would be inside of the body are put to its surface, and go along with it there. What that costs in
momentum
  the body pays, but for what comes all the time: that is water which leans against it, and has been counted already.

```cyrius
# A body in the water during a flow. `middle` is where its collider is, `origin` where the body itself is, and both go
# on by its `speed`. `paid` is what it owes to the drops it has pushed, `hits` of them. `axes` are the collider's as
# the world sees them, `half` how far it reaches along each, and `bound` how far at the most. `tops` are the levels
# found to eight sides, those with a bit in `sides`.
struct KiranFloater {
    entity; says: *KiranFluidBody; body; kind;
    middle: f64[3]; origin: f64[3]; axes: f64[9]; half: f64[3]; bound: f64;
    speed: f64[3]; paid: f64[3]; hits; light: f64;
    tops: f64[8]; sides; current: f64[3]; near;
}

# Lets the water of the world's KiranFluid carry bodies from now on: those of entities that have a KiranFluidBody.
# `Ok`, or `Err` when there is no KiranFluid yet.
fn kiran_fluid_carry(w: *KiranWorld, err: *KiranError): Result
```
