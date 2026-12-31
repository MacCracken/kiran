# kiran-heat-bodies.cyr

dist/kiran-heat.cyr: heat that flows, and melts things. It goes behind kiran-dynamics.cyr and ushma.cyr. dist/kiran-heat-bodies.cyr: bodies that touch give each other heat. It goes behind that and one of the bundles for physics.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## heat_bodies

Bodies that touch give each other heat: for programs with the bundles for heat and for physics.

```cyrius
kiran_heat_by_bodies(world, &err)?;                        # behind kiran_heat_start and kiran_physics_start
```

```cyrius
# Lets bodies that touch give each other heat from now on, as kiran_heat_run comes to it. `Ok`, or `Err` without
# kiran_heat_start or kiran_physics_start, or without memory.
fn kiran_heat_by_bodies(w: *KiranWorld, err: *KiranError): Result
```
