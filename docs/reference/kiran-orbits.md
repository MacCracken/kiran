# kiran-orbits.cyr

dist/kiran-orbits.cyr: planets and moons that go round. It goes behind that and falak.cyr.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## orbits

Planets and moons that go round, by Kepler's laws and the time of the world: each on its ellipse, faster
where it is near. Kepler's equation is falak's to solve.

```cyrius
kiran_orbits_start(world, &err)?;                          # before any level is loaded
...
kiran_world_time_pass(world, 1.0 / 60.0, &err)?;           # once in a frame
kiran_orbits_step(world, &err)?;
```

```cyrius
orbit = { radius = 40, period = 27.3 }                     # in a level: in m, and in days of the world
```

It goes round the entity that it hangs on, or round the middle of the world, and that is where kiran puts it: its
KiranTransform says where. Seen from above it goes round as the planets do seen from the north, against the clock, and
begins on the side of x.

```cyrius
# What the steps need. A resource.
struct KiranOrbits { seen: KiranWorldSeen; }

# In how many seconds of the world an entity is round what it goes round, or 0 for one that stays where it is.
fn kiran_orbit_period(w: *KiranWorld, entity): f64

# Lets all that goes round and is active go on for as long as the world's time has gone on since the last step. `Ok`
# with how many these are, or `Err` in a world without kiran_orbits_start.
fn kiran_orbits_step(w: *KiranWorld, err: *KiranError): Result

# Lets planets and moons go round in a world from now on, and levels say which do. So it comes before any level is
# spawned. `Err` without memory.
fn kiran_orbits_start(w: *KiranWorld, err: *KiranError): Result
```
