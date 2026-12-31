# kiran-navigation.cyr

dist/kiran-navigation.cyr: ways, and people who walk them. A program lists it behind the core and raasta's bundle.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## nav

Who goes somewhere: a path, how near is near enough, and the way to go from here. The ways themselves are
raasta's, over a RaastaNavGrid or a RaastaNavMesh. walk.cyr lets everybody walk.

```cyrius
var guard: KiranNavAgent;
kiran_nav_agent_init(&guard, 1.5);
kiran_set(world, e, &guard, &err)?;
kiran_nav_start(world, KIRAN_GROUND_XZ, &err)?;
kiran_nav_go_over_grid(world, e, &grid, 12.0, 4.5, &err)?;           # 1 when there is a way
...
while (kiran_clock_consume(clock) == 1) { kiran_nav_walk(world, 1.0 / 60.0, &err)?; }
```

```cyrius
# Somebody who goes along `path`, HVec2f records on the ground, at `max_speed` metres a second at the most. A point of
# it is reached within `arrival_radius`, and `path_index` is the one that comes next. `arrived` says that there is
# nowhere to go.
#
# `radius` is half as wide as they are: others who have one step aside for them, and they for others. With 0, as at
# first, nobody does. `grip` is for a body: how quickly it can change its speed, in metres a second for each second.
# `velocity` is how fast they went over the ground in the last kiran_nav_walk, and which way: for whoever turns them
# that way, or lets them swing their legs.
#
# `aside` says that they have stepped aside from where they had arrived, and `stuck` for how many seconds they have
# hardly moved although they want to. `kept` and `place` are where a walk has left
# them, `place` without any error.
struct KiranNavAgent {
    max_speed: f32; arrival_radius: f32; radius: f32; grip: f32; velocity: HVec2f;
    path: RaastaBuf; path_index; arrived: bool; aside: bool; stuck: f64; kept: HVec2f; place: i64[70];
}

# Gives the path back.
fn kiran_nav_agent_drop(a: *KiranNavAgent): i64

# Somebody who stands, and can go this fast.
fn kiran_nav_agent_init(a: *KiranNavAgent, max_speed: f32): i64

# Sends them along the n points at `points`, HVec2f records, in place of the path that they had. Without a point they
# stand. `Err` for a point that is nowhere, at which nobody can arrive, or without memory; then nothing has changed.
fn kiran_nav_agent_set_path(a: *KiranNavAgent, points: *HVec2f, n, err: *KiranError): Result

# Lets them stand where they are, without a path.
fn kiran_nav_agent_stop(a: *KiranNavAgent): i64

# The point that they go to, into `out`. Returns 1, or 0 when there is none.
fn kiran_nav_agent_target(a: *KiranNavAgent, out: *HVec2f): i64

# How many points are still to come.
fn kiran_nav_agent_remaining(a: *KiranNavAgent): i64

# Says how fast to go and which way from `at`, into `out`, and takes note of each point of the path that is reached:
# also of several at once. It is no velocity for whoever has arrived, and for a place that is no number, which reaches
# nothing. Returns whether they are still on their way. kiran_nav_walk asks this for everybody; it is for a game that
# moves somebody itself.
fn kiran_nav_agent_step(a: *KiranNavAgent, at: *HVec2f, out: *RaastaSteerOutput): i64

# Sends an entity over a grid, from the cell `start` to the cell `goal`, by the middles of the cells between. `Ok`
# with 1; or with 0 when there is no way, or when it has no KiranNavAgent, and then it goes on as before. `Err`
# without memory. kiran_nav_go_over_grid begins where the entity is.
fn kiran_nav_request_grid(w: *KiranWorld, entity, grid: *RaastaNavGrid, start: *RaastaGridPos, goal: *RaastaGridPos,
  err: *KiranError): Result
```

## walk

Lets everybody who has a KiranNavAgent and somewhere to go walk there, and step aside for each other.

Who has a KiranTransform is moved along. With walk_bodies.cyr, a bundle of its own behind the one for physics, who
has a body walks as a body: it is pushed along, stops at a wall and is knocked about.

Two who come near each other each take half the trouble, by raasta's group (ORCA). It knows of people and not of
walls: those are what the path goes around. In a narrow place somebody can be asked to step into a wall, and only a
body is stopped by it.

```cyrius
# Which numbers of a place are the ground: x and y, in a game that is seen from above; or x and z, where y is up.
# Append-only: these are never renumbered.
enum KiranGround {
    KIRAN_GROUND_XY = 0;
    KIRAN_GROUND_XZ = 1;
}

# How a world is walked in, a resource. `horizon` is how many seconds ahead people look for others.
#
# `group` and `walkers` are what a walk works in. `find` and `go` are functions for whoever knows of bodies, or 0.
struct KiranNav { ground; horizon: f32; group: RaastaRvoSimulation; walkers: RaastaBuf; find; go; }

# Somebody during a walk: where on the ground and how fast, and how fast they want to go and then do. `with` is whom
# they hang on, which is whose place theirs is seen from; `body` is not 0 when they have a body. `index` is their
# number in the group, or -1, and `done` that the group has said how they go.
struct KiranWalker {
    entity; agent: *KiranNavAgent; at: *KiranTransform; body; with; index;
    x: f64; y: f64; vx: f64; vy: f64; wish: HVec2f; goes: HVec2f; done;
}

# Gives the memory back.
fn kiran_nav_drop(n: *KiranNav): i64

# Lets people walk in a world, whose ground this is. They look two seconds ahead for each other: `horizon` of the
# world's KiranNav. `Err` for another ground, or without memory.
fn kiran_nav_start(w: *KiranWorld, ground, err: *KiranError): Result

# Sends an entity from where it is to the place (x, y) on the ground, over a grid. A grid begins at (0, 0), and its
# way goes by the middles of its cells, which keeps half a cell from every wall. Whoever has been pushed into a closed
# cell begins at the nearest open one.
#
# `Ok` with 1; or with 0 when there is no way, or when the entity has no KiranNavAgent or is nowhere, and then it goes
# on as before. `Err` without kiran_nav_start or without memory.
fn kiran_nav_go_over_grid(w: *KiranWorld, entity, grid: *RaastaNavGrid, x: f32, y: f32, err: *KiranError): Result

# The same over a mesh: straight from corner to corner, as far from the walls as the `radius` of the KiranNavAgent.
fn kiran_nav_go_over_mesh(w: *KiranWorld, entity, mesh: *RaastaNavMesh, x: f32, y: f32, err: *KiranError): Result

# Lets everybody in the world walk for so many seconds, those with a KiranNavAgent, in the order of their entities.
# Call it once in a frame; or for people with bodies with the length of a step, before each kiran_physics_step.
#
# A path is in the numbers of the KiranTransform: for somebody who hangs on something else, such as a ship, these are
# places on the ship. People step aside only for those who hang on the same. One who has arrived makes way as well,
# and goes back when the others are past, unless somebody has come to stand there. Of several who are sent to the same
# place one gets there, and the others stop around them.
#
# `Ok` with how many are still on their way. `Err` without kiran_nav_start, or without memory, and then nobody has
# moved.
fn kiran_nav_walk(w: *KiranWorld, seconds: f64, err: *KiranError): Result
```
