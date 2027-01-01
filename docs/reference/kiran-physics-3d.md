# kiran-physics-3d.cyr

dist/kiran-physics-3d.cyr: the same for three dimensions, behind impetus's other bundle. A program has one of the two.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## bodies

What an entity says of its body: how it moves, and what it collides with. Where it is and how fast is in
motion_2d.cyr or motion_3d.cyr.

```cyrius
var body: KiranBody;
var ball: KiranCollider;
kiran_body_dynamic(&body);
kiran_collider_ball(&ball, 0.5);
kiran_physics_register(physics, entity, &body, &place, &ball, &err)?;
```

Lengths are metres, times seconds, masses kilograms and angles radians, all as f64s. Kinds of bodies, shapes and
materials are impetus's own. This and most of what follows is in both bundles for physics, the one for two dimensions
and the one for three.

```cyrius
# How a body moves. `kind` is an ImBodyType. `linear_damping` and `angular_damping` are how much of its speed it loses,
# and `fixed_rotation` is 1 when nothing that hits it turns it. `gravity_scale` is how many times the world's gravity
# pulls it, and counts when `has_gravity_scale` is 1.
struct KiranBody {
    kind; linear_damping: f64; angular_damping: f64; fixed_rotation; has_gravity_scale; gravity_scale: f64;
}

# What a body collides with, as impetus describes it: `desc.shape`, `desc.offset` from the body's middle, what it is
# made of, and which layers it is on and collides with. `size` is how many times as large it is along each of its axes,
# and below 0 it is mirrored. A ball takes the largest of the three; a capsule is as long as y says, and as thick as the
# larger of the others. The points of a hull belong to the collider.
struct KiranCollider { desc: ImColliderDesc; size: f64[3]; }

# A body that falls, and is moved by forces and by what hits it.
fn kiran_body_dynamic(b: *KiranBody): i64

# A body that nothing moves.
fn kiran_body_fixed(b: *KiranBody): i64

# A body that the game moves and no force does, by its KiranBodyPlace or its KiranVelocity.
fn kiran_body_kinematic(b: *KiranBody): i64

# Lets it lose speed, along its way and when it turns.
fn kiran_body_damp(b: *KiranBody, linear: f64, angular: f64): i64

# Lets nothing turn it that hits it or pushes it, only the game.
fn kiran_body_upright(b: *KiranBody): i64

# Lets gravity pull it so many times as much as others.
fn kiran_body_gravity(b: *KiranBody, scale: f64): i64

# A ball.
fn kiran_collider_ball(c: *KiranCollider, radius: f64): i64

# A box that reaches so far from its middle to each side.
fn kiran_collider_box(c: *KiranCollider, x: f64, y: f64, z: f64): i64

# A capsule that stands upright: a cylinder that reaches `half_height` up and down, with half a ball at both ends.
fn kiran_collider_capsule(c: *KiranCollider, half_height: f64, radius: f64): i64

# A line from a to b.
fn kiran_collider_segment(c: *KiranCollider, a: ImVec3, b: ImVec3): i64

# What a band around `count` points encloses, each three f64s at `points`, which are copied. Returns 1, or 0 without
# memory, or for less than one point; then it has none.
fn kiran_collider_hull(c: *KiranCollider, points: *f64, count): i64

# Gives back the points of a hull. A collider that the world has got is the world's.
fn kiran_collider_drop(c: *KiranCollider): i64

# Makes it of this material: ImPhysicsMaterial_rubber() and others, or one of the game's own.
fn kiran_collider_material(c: *KiranCollider, m: ImPhysicsMaterial): i64

# Puts it elsewhere on its body, seen from the body's middle.
fn kiran_collider_offset(c: *KiranCollider, x: f64, y: f64, z: f64): i64

# Lets it only notice what is in it, and stop nobody.
fn kiran_collider_sensor(c: *KiranCollider): i64

# Gives it this mass, whatever its size and its material would make of it.
fn kiran_collider_mass(c: *KiranCollider, mass: f64): i64

# Puts it on these layers, a bit for each of 32.
fn kiran_collider_layer(c: *KiranCollider, layer): i64

# Lets it collide with those on these layers only.
fn kiran_collider_mask(c: *KiranCollider, mask): i64

# Makes it so many times as large along each of its axes as its shape says.
fn kiran_collider_size(c: *KiranCollider, x: f64, y: f64, z: f64): i64
```

## motion_3d

Where a body is and how fast, in three dimensions, where it turns freely. See motion_2d.cyr.

```cyrius
# How fast a body is, along each axis, and around each: a spin of (0, 2, 0) turns it around y by 2 radians a second.
# What the game writes there counts from the next step on.
struct KiranVelocity { linear: f64[3]; angular: f64[3]; }

# Where a body is, in the world and not seen from any parent, and how it is turned, as a quaternion: impetus has some
# to begin with, such as ImQuat_from_rotation_y(angle), and kiran_body_place_turn takes an axis and degrees. One of
# another length than 1 counts as the turn it stands for. What the game writes there counts from the next step on.
struct KiranBodyPlace { position: f64[3]; rotation: ImQuat; }

# At rest.
fn kiran_velocity_init(v: *KiranVelocity): i64

# At this place, and not turned. `kiran_body_place_init(p, 0.0, 0.0, 0.0)` is in the middle.
fn kiran_body_place_init(p: *KiranBodyPlace, x: f64, y: f64, z: f64): i64
```

## physics

Bodies that fall, collide and rest: impetus's world, and which entity has which body in it.

```cyrius
var physics: KiranPhysics;
kiran_physics_init(&physics, 0, &err)?;
kiran_set_resource(world, &physics, &err)?;
...
while (kiran_clock_consume(clock) == 1) { kiran_physics_step(world, &err)?; }
```

Between two steps the game may write where a body is and how fast (KiranBodyPlace, KiranVelocity), number by number:
what it leaves alone goes on. After a step both say what has become of it, and KiranCollision events who has met whom.
Bodies are gone through in the order of their entities, so a game goes the same way every time and everywhere.

```cyrius
# What happened between two entities.
enum KiranCollisionKind {
    # They have begun to touch.
    KIRAN_COLLISION_STARTED = 1;
    # They no longer do, or one of them is gone.
    KIRAN_COLLISION_STOPPED = 2;
}

# An event: `a` and `b` have met, or parted. One of them may be gone since the last step.
struct KiranCollision { kind; a; b; }

# What a ray hits first: who, where, which way that surface looks, and how far from the ray's beginning.
struct KiranRayHit { entity; point: ImVec3; normal: ImVec3; distance: f64; }

# The body of an entity. `synced` is its motion as it was last exchanged with its components, and `has` a sum of
# _KIRAN_MOTION_PLACE and _KIRAN_MOTION_SPEED for those that hold it: not one that was added since. `changed` has a bit
# for each number that the game has written since. `gone` is 1 when its entity is, and while it is being taken away.
#
# The rest is for its picture (bodies_shown.cyr). `free` is 1 when it is dynamic. `round` and `below` are for going
# through all of them from the top down.
struct KiranPhysicsBody {
    entity; body; collider; synced: f64[_KIRAN_MOTION]; has; changed; kinematic; gone; free; round;
    below: *KiranPhysicsBody;
}

# Whose a body or a collider of impetus is. `marked` is the round of the KiranPhysics while those that touch it are
# looked for.
struct KiranPhysicsOwner { handle; entity; marked; }

# A body and its picture, for bodies_shown.cyr: where it was before the last step, and where its KiranBodyPlace has it
# since kiran looked there last. `moves` is 1 when the two differ. `home` is the KiranTransform that says the same as
# `now`, and `picture` the one that kiran has written last, which is another one when it is `between` the two places.
# `up` is how the one on whom it `hangs` is seen from the world in that, the matrix of a KiranBodySpot.
struct KiranBodyShown {
    entity; moves; between; hangs; before: KiranBodyPlace; now: KiranBodyPlace;
    home: KiranTransform; picture: KiranTransform; up: f64[36];
}

# Bodies and who has them, a resource of the world. `world` is impetus's, see kiran_physics_world. `bodies` has the
# KiranPhysicsBody by the entities' numbers, and `by_body` and `by_collider` whose each is by impetus's. `ended` is a
# vec of 2 · n entities, whose touching ended because one was taken away: the next step tells of them. `round` goes up
# each time that those are looked for who touch somebody. `along` is a vec of 2 · n functions, for before and after each
# step. `shown` has the KiranBodyShown by the entities' numbers, once a scene has given them their bodies or somebody
# asks for pictures, and `drawing` is the round in which they are gone through.
struct KiranPhysics {
    world: ImPhysicsWorld; bodies: KiranStore; by_body: KiranStore; by_collider: KiranStore; ended; round; along;
    shown: KiranStore; drawing;
}

# impetus's world, for all that kiran has no call for: joints, emitters, fields of force. Bodies that are added there
# have no entity, and nothing is told of them.
fn kiran_physics_world(p: *KiranPhysics): *ImPhysicsWorld

# Begins without a body, by impetus's settings, or by its defaults for 0: 60 steps a second, and gravity of 9.81
# downwards. `Err` for settings that it can't work with, or without memory.
fn kiran_physics_init(p: *KiranPhysics, config: *ImWorldConfig, err: *KiranError): Result

# Gives the memory back.
fn kiran_physics_drop(p: *KiranPhysics): i64

# How many entities have a body.
fn kiran_physics_count(p: *KiranPhysics): i64

# impetus's number for the body of an entity, or -1.
fn kiran_physics_body(p: *KiranPhysics, entity): i64

# The entity that has this body of impetus's, or KIRAN_ENTITY_NONE.
fn kiran_physics_entity(p: *KiranPhysics, body): i64

# Takes an entity's body away. What it touched is woken, and the next step tells that they have parted. `Ok` with 1, or
# with 0 when it had none. `Err` without memory, and then it still has it. For an entity that is gone the next step does
# it by itself.
fn kiran_physics_unregister(p: *KiranPhysics, entity, err: *KiranError): Result

# Gives an entity a body, in place of the one that it may have. It is at rest there. With the first step it takes over
# what the entity's KiranBodyPlace and KiranVelocity say, if it has them; one that is added later is filled in by the
# step after that, and counts from then on. What the entity's KiranBody and KiranCollider say isn't looked at any more.
#
# `Ok` with impetus's number for it. `Err` when a number is none or has no end, and then nothing has changed, or without
# memory: then it has none.
fn kiran_physics_register(p: *KiranPhysics, entity, body: *KiranBody, place: *KiranBodyPlace, c: *KiranCollider,
  err: *KiranError): Result

# Pushes an entity's body until the next step, as long as that takes: ImForce_new(x, y, z) in newtons. Returns 1, or 0
# when it has none.
fn kiran_physics_push(p: *KiranPhysics, entity, force: ImForce): i64

# Hits an entity's body, which is faster at once: ImImpulse_new(x, y, z) in newton-seconds. Returns 1, or 0 when it has
# none.
fn kiran_physics_hit(p: *KiranPhysics, entity, impulse: ImImpulse): i64

# Whom a ray hits first that begins at `origin`, goes in this direction and `most` metres far. Returns 1 and fills
# `out`, or 0 when that is nobody, or a body without an entity.
fn kiran_physics_raycast(p: *KiranPhysics, origin: ImVec3, direction: ImVec3, most: f64, out: *KiranRayHit): i64

# Adds a particle, ImParticle_new(place, velocity, seconds). Returns impetus's number for it.
fn kiran_physics_particle(p: *KiranPhysics, one: ImParticle): i64

# How many events the last step had, also of those who only go on touching.
fn kiran_physics_event_count(p: *KiranPhysics): i64

# Event i of the last step: returns 1 and fills `out`, or 0 when it is none: there is no such number, two only go on
# touching, or one of them is no entity. Those who have parted because one was taken away are only told by
# kiran_physics_step.
fn kiran_physics_event(p: *KiranPhysics, i, out: *KiranCollision): i64

# Lets something go along with each step of a world's physics: `before` is called right before it, when all that the
# game has written is handed over, and `after` when the bodies say where they have got to, but before anybody is told
# who has met. Each is a function `fn(world: *KiranWorld, err: *KiranError)` that returns 0, or the code that it has put
# into `err`, and either may be 0. They are called in the order in which they came. `Ok`, or `Err` without a
# KiranPhysics or without memory.
fn kiran_physics_along(w: *KiranWorld, before, after, err: *KiranError): Result

# One step of the world's KiranPhysics, as long as its settings say, 1/60 s by default. Bodies of entities that are gone
# go, what the game has written into KiranBodyPlace and KiranVelocity since the last step is handed over, and then all
# goes on. Afterwards the two say what has become of each body, and the world's KiranEvents, if there are any, get a
# KiranCollision for each two that have met or parted.
#
# `Ok` with 1, or with 0 when the world has no KiranPhysics. `Err` without memory: before the step or in it, and then no
# time has passed, or after it, and then not all is told that has happened.
fn kiran_physics_step(w: *KiranWorld, err: *KiranError): Result
```

## physics_shapes

Where the colliders of a world are, for an editor to draw their outlines.

```cyrius
# The outline of an entity's collider. `shape` is impetus's, as large as it is there: its `kind` is an ImShapeKind, and
# the points of a hull belong to the KiranPhysics, as long as the body is there. `place` is where its middle is in the
# world, and how it is turned.
struct KiranOutline { entity; shape: ImColliderShape; place: KiranBodyPlace; }

# The outline of the entity's collider, into `out`. Returns 1, or 0 when it has none: no body, or no KiranCollider.
# Its place is that of the body itself, and each number of it is within 1 ulp of the exact one.
fn kiran_physics_outline(p: *KiranPhysics, w: *KiranWorld, entity, out: *KiranOutline): i64

# All outlines there are, in the order of the entities: `Ok` with a vec of *KiranOutline, in the memory of `al`.
fn kiran_physics_outlines(p: *KiranPhysics, w: *KiranWorld, al, err: *KiranError): Result
```

## body_spot_3d

How a body from a scene is turned in three dimensions: as its entity is in the world, by all the
turns on the way up. A size that isn't the same along each axis would make a slanted box below a turn; a body has
right angles, so there it is turned as if the size were the same all around.

```cyrius
# A turn as a quaternion x, y, z, w in 159 bits, of any length but 0, and how large the sums can have been that each of
# its numbers is what is left of. `flipped` is -1 for each axis along which what is below it is mirrored, else 1.
struct KiranBodyTurn { q: f64[12]; most: f64[4]; flipped: f64[3]; }

# Turns a place around the axis (x, y, z), which may have any length, by so many degrees, as `turn` in a scene does.
# Returns 1, or 0 when that is no turn: without an axis, or when a number is none or has no end. Then it isn't turned.
fn kiran_body_place_turn(p: *KiranBodyPlace, x: f64, y: f64, z: f64, degrees: f64): i64

# How an entity is seen from the world that bodies hang on, and how it is turned there, kept while a scene is spawned
# (KiranSpawnWays). `placed` is 1 when it has a place, or somebody that it hangs on.
struct KiranBodyWay { way: KiranSpawnWay; placed; spot: KiranBodySpot; turn: KiranBodyTurn; }
```

## physics_scene

Bodies from a scene, and back into one.

```cyrius
kiran_physics_start(world, 0, &err)?;                # before the scene is spawned
kiran_scene_spawn(world, level, KIRAN_ENTITY_NONE, a, &err)?;
```

An entity whose scene gives it a `physics` gets a KiranBody, a KiranCollider, a KiranBodyPlace and a KiranVelocity,
and is registered. A body is in the world and hangs on nobody, so its place, its turn and its size are worked out
from the whole way up (body_spot.cyr): a crate on a table that is twice as large is twice as large itself.

```cyrius
# Gives a world its KiranPhysics, by impetus's settings or by its defaults for 0, and lets the bodies of scenes come
# and go with their entities, and be saved with them. It takes the place of an earlier one. `Ok` with its address.
fn kiran_physics_start(w: *KiranWorld, config: *ImWorldConfig, err: *KiranError): Result
```

## bodies_shown

A body and its picture in one place: the KiranBodyPlace that impetus moves, and the KiranTransform
that is drawn, heard and hung on.

```cyrius
while (kiran_clock_consume(clock) == 1) {
    ...                                              # the game's own, which may move either of the two
    kiran_bodies_step(world, &err)?;
}
kiran_bodies_show(world, kiran_clock_part(clock), &err)?;
```

This is about entities that have both, and a body. Where a step has brought a body, its KiranTransform says as well,
seen from the entity that it hangs on. And when the game moves that, the body goes there:

  - Whoever has written the KiranTransform of an entity has moved its body, number by number where it hangs on nobody.
```cyrius
What the game has written into its KiranBodyPlace counts before that.
What is dynamic goes its own way, and only is seen from elsewhere then. So does a kinematic one in each step in
which it has a speed.
```

In the steps a KiranTransform always says where the body is. Between two of them, when the next one isn't due yet,
kiran_bodies_show puts what a step has moved a part of the way from where it was before to where it is now, so that it
moves smoothly, however many pictures there are in a second. What the game has moved is there at once. Nothing of this
changes what the steps do: how many pictures there are makes no difference to a game.

A game that only calls kiran_physics_step keeps the two in step by itself, as it likes.

```cyrius
# Brings every body and its entity in step, see above: bodies go where the game has moved their entities, and each
# KiranTransform says where the body is, also when kiran_bodies_show had it between two steps. kiran_bodies_step does
# this by itself. It is for a game that looks at a KiranTransform before that, in a frame in which a step is due, or
# that has moved something and asks for its body.
#
# `Ok` with 1, or with 0 when the world has no KiranPhysics. `Err` without memory, and then it is only done for some.
fn kiran_bodies_settle(w: *KiranWorld, err: *KiranError): Result

# A step of the physics, kiran_physics_step, with the bodies and their entities in step before it and after. `Ok` and
# `Err` are as there.
fn kiran_bodies_step(w: *KiranWorld, err: *KiranError): Result

# Lets every KiranTransform say where its body is to be seen: `part` of the way from where it was before the last step
# to where it is now, from 0 to 1, see kiran_clock_part. Before that it does what kiran_bodies_settle does. Once in each
# frame, after its steps, and before whatever draws.
#
# `Ok` with 1, or with 0 when the world has no KiranPhysics. `Err` without memory, and then it is only done for some.
fn kiran_bodies_show(w: *KiranWorld, part: f64, err: *KiranError): Result

# Lets the loop of the world's game (game.cyr) move its bodies, and keep them and their entities in one place: as the
# system `bodies` in KIRAN_STAGE_PHYSICS, so that others can come before it or after it. A step of the loop is to be as
# long as one of the physics, 1/60 s for both unless somebody says something else. `Ok`, or `Err` without a loop or
# without memory.
fn kiran_bodies_play(w: *KiranWorld, err: *KiranError): Result
```
