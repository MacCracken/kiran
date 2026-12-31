# kiran-creatures.cyr

dist/kiran-creatures.cyr: animals and their drives. It goes behind the core and jantu.cyr.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## creatures

What an animal needs and wants, on jantu: nine drives, of which hunger, thirst and tiredness grow
with the time of the world, and fear comes with what it is afraid of, and goes by itself. kiran says which of them
is the strongest, and tells when that is another one. What the animal does then is the game's.

```cyrius
kiran_creatures_start(world, &err)?;
var deer: KiranCreature;
kiran_creature_init(&deer, KIRAN_CURIOSITY);
if (kiran_creature_afraid_of(&deer, str_from("wolf"), 20.0) == 1) { kiran_set(world, e, &deer, &err)?; }
```

```cyrius
# once in a frame
kiran_creatures_step(world, 1.0 / 60.0, &err)?;
var many = kiran_drain<KiranDriveChanged>(events);
for (var i = 0; i < many; i += 1) {
    var c: *KiranDriveChanged = kiran_drained<KiranDriveChanged>(events, i);
    if (c.now == KIRAN_FEAR) { run(c.entity); }
    if (c.now == KIRAN_HUNGER) { graze(c.entity); }
}
# when it has eaten
kiran_creature_ease(kiran_get<KiranCreature>(world, e), KIRAN_HUNGER, 0.5);
```

```cyrius
# The drives, in the order of jantu's instincts. Append-only.
enum KiranDrive {
    KIRAN_NO_DRIVE = -1;
    KIRAN_HUNGER = 0; KIRAN_THIRST = 1; KIRAN_FEAR = 2; KIRAN_AGGRESSION = 3; KIRAN_REPRODUCTION = 4;
    KIRAN_NURTURING = 5; KIRAN_CURIOSITY = 6; KIRAN_SOCIAL = 7; KIRAN_TIREDNESS = 8;
}

const KIRAN_DRIVES = 9;

# What an animal needs: how strong each drive is, from 0 to 1, and how much each counts; after how many hours of the
# world it is as hungry, as thirsty and as tired as it can be, counted from when it has had enough, or 0 for never; and
# `strongest`, the drive that counts most by now, or KIRAN_NO_DRIVE when it has had enough of everything.
#
# `afraid_of` is the tag of whom it fears, a text of its own, or 0, and `notices` from how many metres on it sees them.
# `asleep` is for the game to say: tiredness goes then, twice as fast as it comes. `survival` is one of jantu's
# JNT_SURVIVAL_STATE_*, and `rank` where it stands among its kind, from 0 to 1; kiran does nothing with these two.
# `kept` has the drives without any error.
struct KiranCreature {
    drives: f32[9]; weights: f32[9]; after: f32[3]; strongest; afraid_of: Str; notices: f32; asleep: bool;
    survival; rank: JntHierarchyPosition; active: bool; kept: i64[36];
}

# Gives its text back, of one that no world has taken.
fn kiran_creature_drop(c: *KiranCreature): i64

# An animal that wants this most, half as much as it can, and has had enough of everything else. It gets hungry in 8
# hours, thirsty in 6 and tired in 16. How much each drive counts is jantu's: fear most, and curiosity least.
fn kiran_creature_init(c: *KiranCreature, drive): i64

# Lets it fear whoever has this tag and comes nearer than so many metres. Returns 1, or 0 without memory.
fn kiran_creature_afraid_of(c: *KiranCreature, tag: Str, notices: f32): i64

# What a drive is called in levels, or "nothing" for KIRAN_NO_DRIVE.
fn kiran_drive_name(drive): cstring

# Takes so much of a drive away, a KIRAN_HUNGER and so on: it has eaten, drunk, slept or found company. 1 takes all.
fn kiran_creature_ease(c: *KiranCreature, drive, much: f32): i64

# Makes a drive so much stronger: a bang frightens it, or a rival makes it angry.
fn kiran_creature_stir(c: *KiranCreature, drive, much: f32): i64

# An event: another drive is the strongest one of `entity` now. `was` and `now` are KIRAN_HUNGER and so on, or
# KIRAN_NO_DRIVE for one that has had enough of everything.
struct KiranDriveChanged { entity; was; now; }

# Somebody whom somebody fears: which of the tags that are feared they have, and where they are.
struct KiranThreat { entity; which; place: f32[3]; }

# What a step needs, kept from one to the next. A resource. `tags` is a vec of the tags that are feared, which are the
# animals' own texts, and `threats` has `count` KiranThreats and room for `room`.
struct KiranCreatures { tags; threats; count; room; }

# Lets `dt` seconds of the game go by for all animals that are active: needs grow by the time of the world, fear fades,
# and whoever comes too near frightens them. For each that has another strongest drive then there is a
# KiranDriveChanged. `Ok` with how many these are, or `Err` without memory, and in a world without
# kiran_creatures_start.
fn kiran_creatures_step(w: *KiranWorld, dt: f64, err: *KiranError): Result

# Lets the animals of a world follow their drives from now on, and levels say what they need. So it comes before any
# level is spawned. A world without KiranEvents gets some. `Err` without memory.
fn kiran_creatures_start(w: *KiranWorld, err: *KiranError): Result
```
