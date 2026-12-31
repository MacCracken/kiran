# kiran-wear.cyr

dist/kiran-wear.cyr: bodies that wear and break. It goes behind kiran-dynamics.cyr, dravya.cyr and one of the bundles for physics.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## wear

Bodies that wear and break: whoever is hit hard takes damage, and many smaller blows add up. The materials
are dravya's, and so is what a blow leaves.

```cyrius
kiran_wear_start(world, &err)?;                           # behind kiran_physics_start, before any level is loaded
...
kiran_physics_step(world, &err)?;
var many = kiran_drain<KiranBroken>(events);               # what has broken; what that looks like is the game's
```

```cyrius
breaks = { of = "wood", strength = 8 }                     # in a level; strength in MPa, for a weak crate
```

How hard a blow is follows from how fast two meet, how heavy and how large they are, and how stiff: by Hertz's theory
for two balls (Popov, Hess and Willert, Handbook of Contact Mechanics, 2019, chapter 2), as in dravya's functions for
it. What counts is the stress in the middle of each, by Boussinesq's formula for a disc that is pressed on (Johnson,
Contact Mechanics, 1985, section 3.4). So a stone breaks a pane, and a bulb doesn't break the floor that it falls on.
Everything counts as a ball there, and where on it is hit doesn't count. Whoever is no material doesn't give at all.

```cyrius
# An event: `entity` has broken when `by` met it.
struct KiranBroken { entity; by; }

# How each body moved right before the step, by the numbers of their entities. A resource.
struct KiranWear { before: KiranStore; }

# Where its middle was, how fast it went, and how fast it turned around the three axes.
struct KiranWearMotion { nine: f64[9]; }

# Makes it one of dravya's materials, by its number in _KIRAN_BREAKS_OF, from 0 for steel on. A blow presses it, so what
# breaks it is what it holds under pressure: ten times its tensile strength for concrete and three times for cast iron,
# half as much for oak along its grain, and for all else its tensile strength. Returns 1, or 0 when there is no such
# material.
fn kiran_material_of(m: *KiranMaterialBody, of): i64

# One of two that meet. `body` is its material, or 0 for one that doesn't give at all. `half` is how far it is from
# where it is thinnest to its middle, and `reach` how far to its sides, in m. `mass` is in kg, or 0 for one that nothing
# moves.
struct KiranSolid { body: *KiranMaterialBody; half: f64; reach: f64; mass: f64; }

# The greatest stress in Pa in the middle of a, when it meets b at so many m/s. 0 for no speed, for one that doesn't
# give, and for two that nothing moves.
#
# The disc in which they touch has the radius (15 m v² R² / (16 E))^(1/5), and the stress on it is 4 E r / (3 pi R),
# where 1 / R, 1 / m and 1 / E are the sums of 1 / reach, 1 / mass and (1 - nu²) / E of both. dravya has these laws as
# well; here all of it is one number that is rounded once, down to what is left of the stress in the middle.
fn kiran_material_blow(a: *KiranSolid, b: *KiranSolid, speed: f64): f64

# Lets a blow of this stress leave its damage: all of its strength breaks it, half of it does a thousandth with a slope
# of 10, as 1,024 of those break it, and less than a tenth of it does nothing. Damage adds up (Miner's rule). Returns 1
# when it breaks by that, and 0 when it doesn't, or has before.
fn kiran_material_wear(m: *KiranMaterialBody, stress: f64): i64

# Lets bodies wear and break in a world from now on, and lets levels say what they are made of. So it comes before any
# level is spawned, and behind kiran_physics_start. A world without KiranEvents isn't told what breaks. `Ok`, or `Err`
# without a KiranPhysics or without memory.
fn kiran_wear_start(w: *KiranWorld, err: *KiranError): Result
```
