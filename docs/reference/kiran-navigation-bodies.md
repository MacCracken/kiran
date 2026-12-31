# kiran-navigation-bodies.cyr

dist/kiran-navigation-bodies.cyr: people who walk as bodies. It goes behind kiran-navigation.cyr and one of the bundles for physics.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## walk_bodies

People who walk as bodies: kiran_nav_walk says how fast they want to go, and physics moves them,
stops them at walls, lets them push crates and be knocked about. A program lists it behind the bundle for navigation
and one of those for physics.

```cyrius
kiran_physics_start(world, 0, &err)?;
kiran_nav_start(world, KIRAN_GROUND_XZ, &err)?;
kiran_nav_carry(world, &err)?;
...
while (kiran_clock_consume(clock) == 1) {
    kiran_nav_walk(world, 1.0 / 60.0, &err)?;        # as long as a step of physics
    kiran_physics_step(world, &err)?;
}
```

```cyrius
# Makes a body and its collider those of somebody who walks: they don't fall over, and the floor doesn't hold them
# back. With impetus's own friction it would take some 0.08 m/s in each step from whoever slides over it, and people
# slide.
fn kiran_nav_walker(b: *KiranBody, c: *KiranCollider): i64

# Lets those who have a body walk as one from now on. `Ok`, or `Err` without kiran_nav_start, and when bodies in two
# dimensions are to walk on a ground of x and z, which they don't have.
fn kiran_nav_carry(w: *KiranWorld, err: *KiranError): Result
```
