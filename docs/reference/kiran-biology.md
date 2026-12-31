# kiran-biology.cyr

dist/kiran-biology.cyr: what lives, germs that multiply, and who gets tired by running. It goes behind the core.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## biology

What lives: plants, germs, somebody's legs, and what goes on in a cell. Here are their numbers. Germs
that multiply are in germs.cyr, who gets tired in runners.cyr, and plants that grow in plants.cyr, which is in a
bundle of its own, behind vanaspati. What more there is to know of all this is in sharira, jivanu, rasayan and
vanaspati, which a game lists itself.

```cyrius
var oak: KiranPlantState;
if (kiran_plant_mature(&oak, str_from("oak"), 10.0) == 1) { kiran_set(world, tree, &oak, &err)?; }
```

```cyrius
# How somebody moves. Append-only.
enum KiranGait {
    KIRAN_GAIT_WALK = 0; KIRAN_GAIT_RUN = 1; KIRAN_GAIT_TROT = 2; KIRAN_GAIT_GALLOP = 3; KIRAN_GAIT_CRAWL = 4;
    KIRAN_GAIT_SWIM = 5; KIRAN_GAIT_FLY = 6;
}

# What the JSON of a KiranPhysiology says, and the first fields of one.
struct KiranPhysiologyDef { gait_type: KiranGait; speed: f32; fatigue: f32; mass: f32; active: bool; }

# How somebody moves, how fast, in m/s along the ground, how tired they are, from 0 to 1, and their mass in kg.
#
# runners.cyr works out all of that but the gait and the mass. `effort` is how many times as much they use up as at
# rest, and `breathless` whether that is more than their breath can give for long. The two reserves behind it are
# `quick`, which a sprint empties and half a minute fills by half again, and `long`, which lasts for an hour or two and
# takes a night to come back; `seen` is what was said of them last. `place` is where they were, if `placed` is 1.
# `costs` are those of going, standing up and climbing for somebody of the mass `weighed`, see _kiran_runner_costs.
struct KiranPhysiology {
    gait_type: KiranGait; speed: f32; fatigue: f32; mass: f32; active: bool;
    effort: f64; breathless: bool; quick: KiranWide; long: KiranWide; seen: f32; place: f32[3]; placed;
    weighed: f32; costs: i64[9];
}

# Somebody of so many kg, who stands still and isn't tired.
fn kiran_physiology_init(p: *KiranPhysiology, mass: f32): i64

# Lets them move like this.
fn kiran_physiology_gait(p: *KiranPhysiology, gait: KiranGait): i64

# Says how fast they are.
fn kiran_physiology_speed(p: *KiranPhysiology, speed: f32): i64

# How far a crowd of germs has got: it hasn't begun, it multiplies, it has filled its room, or it gets less.
# Append-only.
enum KiranMicrobePhase {
    KIRAN_MICROBES_LAG = 0; KIRAN_MICROBES_EXPONENTIAL = 1; KIRAN_MICROBES_STATIONARY = 2; KIRAN_MICROBES_DEATH = 3;
}

# What the JSON of a KiranMicrobe says, and the first fields of one.
struct KiranMicrobeDef {
    species: Str; population: f64; carrying_capacity: f64; growth_rate: f64; phase: KiranMicrobePhase; active: bool;
}

# Germs of one kind, a text of its own: how many there are, how many there is room for, and how fast they multiply in
# an hour of the world, as long as there is room: by e^growth_rate. Below 0 they die.
#
# germs.cyr goes by the rest: `begins` is how many there were when the count began, `grown` how far they have come
# since, as the power of e, `seen` and `room` what was said last, and `known` whether the count has begun.
struct KiranMicrobe {
    species: Str; population: f64; carrying_capacity: f64; growth_rate: f64; phase: KiranMicrobePhase; active: bool;
    begins: f64; grown: KiranWide; seen: f64; room: f64; known;
}

# Gives its text back, of one that no world has taken.
fn kiran_microbe_drop(m: *KiranMicrobe): i64

# So many germs of this kind, with room for so many. They multiply by 0.5 an hour, and are twice as many after 83
# minutes. Returns 1, or 0 without memory.
fn kiran_microbe_init(m: *KiranMicrobe, species: Str, population: f64, carrying_capacity: f64): i64

# Lets them multiply so fast.
fn kiran_microbe_rate(m: *KiranMicrobe, rate: f64): i64

# What a cell has, each from 0 to 1: energy, sugar and oxygen, and the acid that comes from working without oxygen.
# kiran does nothing with these.
struct KiranMetabolicProfile { atp: f64; glucose: f64; oxygen: f64; lactate: f64; active: bool; }

# One that has all it needs.
fn kiran_metabolism_init(m: *KiranMetabolicProfile): i64

# Whether it has hardly any energy left: less than 0.2.
fn kiran_metabolism_in_crisis(m: *KiranMetabolicProfile): i64

# Whether it has to do without oxygen: less than 0.1.
fn kiran_metabolism_is_anaerobic(m: *KiranMetabolicProfile): i64

# How far a plant has got, in the order of vanaspati's. Append-only.
enum KiranPlantStage {
    KIRAN_PLANT_SEED = 0; KIRAN_PLANT_GERMINATION = 1; KIRAN_PLANT_SEEDLING = 2; KIRAN_PLANT_VEGETATIVE = 3;
    KIRAN_PLANT_FLOWERING = 4; KIRAN_PLANT_FRUITING = 5; KIRAN_PLANT_SENESCENCE = 6; KIRAN_PLANT_DORMANT = 7;
}

# What the JSON of a KiranPlantState says, and the first fields of one.
struct KiranPlantStateDef {
    species: Str; height: f64; stage: KiranPlantStage; leaf_mass: f64; stem_mass: f64; root_mass: f64;
    soil_water: f64; active: bool;
}

# A plant of a kind, a text of its own: how tall it is, in m, how far it has got, what its leaves, its stem and its
# roots weigh, in kg, and how much water the soil has for it, from 0 for none that it can take to 1 for all that the
# soil can hold.
#
# plants.cyr goes by the rest: it gets `grows_to` m tall, and is at 95 % of that after `grown_after` years, or with 0 as
# its kind has it. `begins` is how tall it was when the count began, `grown` how far it has come since, as the power of
# e, `seen` and `top` what was said last, and `known` whether the count has begun. `full` is the size of the entity when
# the plant is grown, and `shown` the one that it was given last. `rained` is the water in its soil with all the rain
# that weather_plants.cyr has let fall on it.
struct KiranPlantState {
    species: Str; height: f64; stage: KiranPlantStage; leaf_mass: f64; stem_mass: f64; root_mass: f64;
    soil_water: f64; active: bool; grows_to: f64; grown_after: f64;
    begins: f64; grown: KiranWide; seen: f64; top: f64; known; full: f32[3]; shown: f32[3]; sized; rained: KiranKept;
}

# Gives its text back, of one that no world has taken.
fn kiran_plant_drop(p: *KiranPlantState): i64

# A seed of this kind, in soil that has half the water that it can hold. Returns 1, or 0 without memory.
fn kiran_plant_seed(p: *KiranPlantState, species: Str): i64

# A plant that is so many metres tall and still grows. Returns 1, or 0 without memory.
fn kiran_plant_mature(p: *KiranPlantState, species: Str, height: f64): i64

# What it weighs above the ground, in kg.
fn kiran_plant_above_ground_mass(p: *KiranPlantState): f64

# What all of it weighs, in kg, rounded once (C72).
fn kiran_plant_total_mass(p: *KiranPlantState): f64
```

## germs

Germs that multiply, by the time of the world, until there is no more room for them: Verhulst's law.

```cyrius
kiran_germs_start(world, &err)?;
var m: KiranMicrobe;
if (kiran_microbe_init(&m, str_from("E. coli"), 1000.0, 1000000000.0) == 1) {
    kiran_set(world, wound, &m, &err)?;
}
```

```cyrius
# once in a frame, or once in a minute: it comes to the same
kiran_world_time_pass(world, 1.0 / 60.0, &err)?;
kiran_germs_step(world, &err)?;
```

A step looks how much of the world's time has gone by since the last one. So nothing grows in a world whose time
nobody lets pass, and a crowd counts from the first step that sees it.

```cyrius
# An event: the germs of `entity` have got from one KIRAN_MICROBES_* to another.
struct KiranMicrobePhaseChanged { entity; was: KiranMicrobePhase; now: KiranMicrobePhase; }

# How fast germs multiply in an hour that are twice as many after so many hours, or half as many below 0. 0 for 0, and
# they stay as many as they are.
fn kiran_microbe_doubling(hours: f32): f64

# What the steps need. A resource.
struct KiranGerms { seen: KiranWorldSeen; }

# Lets all germs that are active multiply for as long as the world's time has gone on since the last step. For each
# crowd that has got further there is a KiranMicrobePhaseChanged. `Ok` with how many these are, or `Err` without
# memory, and in a world without kiran_germs_start.
fn kiran_germs_step(w: *KiranWorld, err: *KiranError): Result

# Lets the germs of a world multiply from now on, and levels say where some are. So it comes before any level is
# spawned. A world without KiranEvents gets some. `Err` without memory.
fn kiran_germs_start(w: *KiranWorld, err: *KiranError): Result
```

## runners

Who gets tired by moving: by how fast they go, how steep it is and how heavy they are. It goes by the
game's own seconds, as it belongs to what a player does right now.

```cyrius
kiran_runners_start(world, &err)?;
var p: KiranPhysiology;
kiran_physiology_init(&p, 70.0);
kiran_set(world, player, &p, &err)?;
```

```cyrius
# once in a frame, when everybody has moved
kiran_runners_step(world, 1.0 / 60.0, &err)?;
if (kiran_get<KiranPhysiology>(world, player).fatigue > 0.8) { slower(player); }
```

kiran sees by itself how far an entity has moved since the last step. It slows nobody down: a game asks how tired
somebody is, and does what it wants with that.

Going takes as much as Taylor, Heglund and Maloiy found for 62 kinds of mammals and birds, on two legs or four (1982):
10.7 M^-0.316 v + 6.03 M^-0.303 watts for each kg of a mass of M kg at v m/s. Climbing takes four times what it lifts
(Margaria, 1968), and rest 70 kcal a day for each kg^0.75 (Kleiber, 1961). What that does to the two reserves is
rasayan's. Somebody who swims or flies is taken to run as fast.

```cyrius
# From how many times as much as at rest on breath isn't enough, as rasayan has it for somebody of average fitness.
const KIRAN_BREATHLESS_FROM = 6.0;

# The same for whoever asks how hard something would be: a path, or a climb.
fn kiran_runner_effort(mass: f32, across: f64, up: f64, seconds: f64): f64

# Lets somebody go on at this effort for so many seconds, at once or bit by bit.
fn kiran_runner_tire(p: *KiranPhysiology, effort: f64, seconds: f64): i64

# Says that somebody was put elsewhere and didn't walk there: the way to where they are doesn't count.
fn kiran_runner_put(p: *KiranPhysiology): i64

# What a world has whose runners get tired. A resource.
struct KiranRunners { steps; }

# Looks how far everybody has moved who can get tired, and lets them go on like that for `dt` seconds of the game.
# Whoever isn't active is carried: nothing counts then. `Ok` with how many are out of breath, or `Err` without memory,
# and in a world without kiran_runners_start.
fn kiran_runners_step(w: *KiranWorld, dt: f64, err: *KiranError): Result

# Lets those get tired from now on who have a KiranPhysiology, and levels say who that is. So it comes before any level
# is spawned. `Err` without memory.
fn kiran_runners_start(w: *KiranWorld, err: *KiranError): Result
```
