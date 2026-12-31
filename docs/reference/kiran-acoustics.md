# kiran-acoustics.cyr

dist/kiran-acoustics.cyr: rooms, walls and doors, and what is heard of them. It goes behind kiran-audio.cyr and goonj's bundle.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## acoustics

Rooms, walls, doors and what a sound does in them, by goonj: how long a room echoes, what a wall
lets through at which pitch, how much gets through an opening, and how a sound changes that moves. A program lists
it behind the bundle for audio and goonj's. rooms.cyr lets all of it be heard.

```cyrius
var hall: KiranRoom;
var stone: KiranSurface;
kiran_surface_of(&stone, "concrete");
kiran_room_shoebox(&hall, 10.0, 8.0, 3.0, &stone);
fmt_float(f32_to(hall.rt60), 1);                     # 14.4 seconds until an echo is gone
```

Numbers for each of goonj's eight bands stand for 63, 125, 250, 500, 1000, 2000, 4000 and 8000 hertz.

```cyrius
# How many bands there are.
const KIRAN_BANDS = 8;

# What a wall is covered with: how much of a sound it swallows at each pitch, from 0 to 1, and how much it scatters.
# `name` isn't its own: a room that gets such a wall copies it.
struct KiranSurface { name: Str; absorption: f32[KIRAN_BANDS]; scattering: f32; }

# One of goonj's: concrete, carpet, glass, wood, curtain, drywall or tile. Returns 1, or 0 when there is no such one,
# or no memory.
fn kiran_surface_of(s: *KiranSurface, of: cstring): i64

# One of the game's own. `Err` for a number that isn't from 0 to 1.
fn kiran_surface_init(s: *KiranSurface, name: Str, absorption: *f32, scattering: f32, err: *KiranError): Result

# A wall of a room: a flat piece with at least three corners, that is nowhere hollow, seen from the room's entity.
# `normal` points out of the room. The rest is its surface.
struct KiranRoomWall {
    points: *f32; many; normal: f32[3]; name: Str; absorption: f32[KIRAN_BANDS]; scattering: f32;
}

# A room: its walls, the air in it, in degrees Celsius and percent, and how long an echo takes until a millionth of it
# is left, in seconds. `whole` is 1 when they leave no hole. `density`, `critical` and `damping` are what its walls
# are built of, as for a KiranWall; with a density of 0 a sound bends around them. It is a component.
struct KiranRoom {
    walls: *KiranRoomWall; many; temperature: f32; humidity: f32; rt60: f32; volume: f32; whole;
    density: f32; critical: f32; damping: f32;
}

# A room without walls, at 20 degrees and 50 percent.
fn kiran_room_init(r: *KiranRoom): i64

# Gives its walls back.
fn kiran_room_drop(r: *KiranRoom): i64

# Adds a wall with these corners, three f32s each, one after the other around it. `normal` points out of the room; 0
# for it when the corners go round against the clock, seen from outside. Call kiran_room_update after the last one.
# Returns 1, or 0 for less than three corners or without memory.
fn kiran_room_add(r: *KiranRoom, points: *f32, many, normal: *f32, s: *KiranSurface): i64

# A room with six walls from (0, 0, 0) on: `length` along x, `width` along z and `height` along y, all of one kind.
# Returns 1, or 0 without memory.
fn kiran_room_shoebox(r: *KiranRoom, length: f32, width: f32, height: f32, s: *KiranSurface): i64

# A room this large along x, y and z with its entity in the middle, as a scene has it. Its floor and its ceiling can
# be of something else than its walls. Returns 1, or 0 without memory.
fn kiran_room_box(r: *KiranRoom, x: f32, y: f32, z: f32, s: *KiranSurface, floor: *KiranSurface,
  ceiling: *KiranSurface): i64

# A room of its own with the same walls, for another entity. Returns 1, or 0 without memory.
fn kiran_room_copy(to: *KiranRoom, from: *KiranRoom): i64

# Works out how much air there is in a room and how long it echoes, by Sabine: call it after its walls have changed.
# The air is what the walls enclose, whatever shape that has (C3). When they leave a hole there is no telling, and it
# is the air of the box around them, as goonj has it. Returns 1, or 0 without memory, and then nothing has changed.
fn kiran_room_update(r: *KiranRoom): i64

# How loud a source is in each direction. `KIRAN_DIRECTIVITY_MEASURED` is by a table.
enum KiranDirectivity {
    KIRAN_DIRECTIVITY_OMNIDIRECTIONAL = 0;
    KIRAN_DIRECTIVITY_CARDIOID = 1;
    KIRAN_DIRECTIVITY_SUBCARDIOID = 2;
    KIRAN_DIRECTIVITY_SUPERCARDIOID = 3;
    KIRAN_DIRECTIVITY_FIGURE8 = 4;
    KIRAN_DIRECTIVITY_MEASURED = 5;
}

# What was measured of a source: `gains` for each band has how loud it is at each of the angles, in radians, all
# `azimuths` for the first of the `elevations`, then for the next. A gain that isn't there is 1.
struct KiranMeasured {
    azimuths: *f32; many_azimuths; elevations: *f32; many_elevations; gains: i64[KIRAN_BANDS];
    many_gains: i64[KIRAN_BANDS];
}

# How an entity sends out its sound: in which way, with its front along `front` seen from the entity, and how loud it
# is at one metre, in decibels: 85 is what is as loud as its file. `measured` is its table, which goes with it, or 0.
struct KiranAcousticSource {
    directivity: KiranDirectivity; measured: *KiranMeasured; front: f32[3]; power_db: f32;
}

# Gives its table back.
fn kiran_source_drop(s: *KiranAcousticSource): i64

# One that is as loud on all sides, with so many decibels.
fn kiran_source_init(s: *KiranAcousticSource, power_db: f32): i64

# One that is loudest in front and silent behind, as somebody who speaks.
fn kiran_source_cardioid(s: *KiranAcousticSource, x: f32, y: f32, z: f32, power_db: f32): i64

# Says in which way it is loud, a KIRAN_DIRECTIVITY_*.
fn kiran_source_directivity(s: *KiranAcousticSource, directivity): i64

# Says where its front is.
fn kiran_source_front(s: *KiranAcousticSource, x: f32, y: f32, z: f32): i64

# Lets a source be as loud as somebody has measured it: at `many_azimuths` times `many_elevations` angles in radians,
# with `gains` for all of them in the first band, then in the next. All of it is copied. Returns 1, or 0 without
# memory.
fn kiran_source_measured(s: *KiranAcousticSource, azimuths: *f32, many_azimuths, elevations: *f32, many_elevations,
  gains: *f32): i64

# How loud it is toward `direction`, in shares of how loud it is in front, in each band: eight f32s at `out`. Neither
# direction has to have the length 1 (C56). Only a table has other shares for other bands.
fn kiran_source_gains(s: *KiranAcousticSource, x: f32, y: f32, z: f32, out: *f32): i64

# How loud it is toward `direction` on the whole.
fn kiran_source_gain(s: *KiranAcousticSource, x: f32, y: f32, z: f32): f32

# An opening between two rooms, a door or a window: its middle and where it leads, seen from its entity, how wide and
# high it is, and how far it is open, from 0 to 1. `room_a` and `room_b` are the entities of its rooms, or
# KIRAN_ENTITY_NONE for whoever is there. It is a component.
struct KiranDoor {
    position: f32[3]; normal: f32[3]; width: f32; height: f32; open: f32; room_a; room_b;
}

# One where its entity is, wide open, that leads along z.
fn kiran_door_init(d: *KiranDoor, width: f32, height: f32): i64

# One between two rooms, at `position` and through to `normal`, three f32s each.
fn kiran_door_between(d: *KiranDoor, position: *f32, normal: *f32, width: f32, height: f32, a, b): i64

# How large its opening is, in square metres.
fn kiran_door_area(d: *KiranDoor): f32

# How much of the energy of a sound at `source` gets through a door to `listener`, three f32s each and seen from where
# the door is, in each band: eight f32s at `out`. What is higher gets through more easily, and what goes straight
# through. The door's `normal` doesn't have to have the length 1 (C56).
fn kiran_door_energy(d: *KiranDoor, source: *f32, listener: *f32, celsius: f32, out: *f32): i64

# A wall that isn't a room's: as large as `size` along x, y and z, with its entity in the middle. It is built of so
# many kilograms in a square metre, and lets through more around `critical` hertz, less so with more `damping`. It is
# a component.
struct KiranWall { size: f32[3]; density: f32; critical: f32; damping: f32; }

# One that is built of this, a metre wide and high.
fn kiran_wall_init(w: *KiranWall, density: f32, critical: f32, damping: f32): i64

# One of goonj's: concrete 15 cm thick, glass of 6 mm, drywall or double drywall. Returns 1, or 0 when there is no
# such one, and then it is concrete.
fn kiran_wall_of(w: *KiranWall, of: cstring): i64

# How large it is.
fn kiran_wall_size(w: *KiranWall, x: f32, y: f32, z: f32): i64

# How many decibels a wall takes from a sound of so many hertz.
fn kiran_wall_loss(w: *KiranWall, hz: f32): f32

# Which share of its energy gets through.
fn kiran_wall_coefficient(w: *KiranWall, hz: f32): f32

# Eight sounds that go round and into each other, which is what a room's echo is in the end: goonj's Fdn. `lengths` are
# how many samples each goes, and `gains` what is left of it each time.
struct KiranReverb { fdn; lengths: i64[8]; gains: f64[8]; many; rt60: f32; sample_rate; }

# How long a way round can be, in samples: that there and back in a room of 15 km at 48,000 in a second. All eight
# take 268 MB then.
const KIRAN_REVERB_MOST = 4194304;

# One of so many ways round, at most 8, each so many samples long. What is left each time is in `gains`, f64s, or for
# 0 as much as lets it fade to a millionth in `rt60` seconds. `Err` for none, for too many or too long ones, or
# without memory.
fn kiran_reverb_init(r: *KiranReverb, lengths: *i64, many, gains: *f64, rt60: f32, sample_rate, err: *KiranError)
: Result

# One for a room this large, by goonj's rule: the ways there and back along each side, and some between them. `Err`
# is kiran_reverb_init's.
fn kiran_reverb_for_room(r: *KiranReverb, length: f32, width: f32, height: f32, rt60: f32, sample_rate,
  err: *KiranError)
: Result

# Gives its memory back.
fn kiran_reverb_drop(r: *KiranReverb): i64

# What comes out when this sample goes in.
fn kiran_reverb_sample(r: *KiranReverb, x: f32): f32

# The same for `many` samples at `from`, into `out`, which may be the same place.
fn kiran_reverb_samples(r: *KiranReverb, from: *f32, out: *f32, many): i64

# Lets it be silent.
fn kiran_reverb_reset(r: *KiranReverb): i64

# How strong a sound of so many watts is at a distance, in watts for a square metre.
fn kiran_sound_intensity(power: f32, distance: f32): f32

# How high a sound of so many hertz is heard at 20 degrees when its source goes away with so many metres in a second,
# and who hears it comes nearer with so many.
fn kiran_sound_shifted(hz: f32, source: f32, listener: f32): f32

# The same at another temperature.
fn kiran_sound_shifted_at(hz: f32, source: f32, listener: f32, celsius: f32): f32

# What a wall takes from a sound that has to go around it: whether there is one in the way, and how many decibels are
# left out, 0 or below, on the whole and in each band.
struct KiranOcclusion { occluded; loss_db: f32; bands: f32[KIRAN_BANDS]; }

# How a world sounds where it is described: a resource. `room` is one that the game asks about, and `temperature` that
# of its air. `echo` is how loud rooms echo, 1 for as they would and 0 for not at all. Walls and doors count while
# `walls` is true, and how fast things move while `shifts` is, once kiran_acoustics_start was called.
struct KiranAcoustics {
    room: KiranRoom; temperature: f32; echo: f32; walls: bool; shifts: bool;
}

# The room of an engine.
fn kiran_acoustics_room(a: *KiranAcoustics): *KiranRoom

# One for this room, which it copies, or for none with 0. Returns 1, or 0 without memory.
fn kiran_acoustics_init(a: *KiranAcoustics, room: *KiranRoom): i64

# Gives it back.
fn kiran_acoustics_drop(a: *KiranAcoustics): i64

# Whether a wall of its room is between two places, three f32s each, and what that takes away: a sound bends around
# edges, the less the higher it is. Returns whether there is one.
fn kiran_acoustics_query(a: *KiranAcoustics, source: *f32, listener: *f32, out: *KiranOcclusion): i64

# How many decibels the air of its room takes from a sound of so many hertz on each metre, at this humidity in
# percent, by ISO 9613-1 (C23).
fn kiran_acoustics_absorption(a: *KiranAcoustics, hz: f32, humidity: f32): f32

# Gives the world's engine the first room there is, and the world an engine if it has none. Without a room nothing
# changes. `Ok` with whether there was one, or `Err` without memory.
fn kiran_acoustics_rebuild(w: *KiranWorld, err: *KiranError): Result

# A room as JSON, as 1.1.0 writes one, and with a `construction` when its walls are built of something. `Ok` with a
# Str in the memory of `al`.
fn kiran_room_to_json(r: *KiranRoom, al, err: *KiranError): Result

# A room from such a text. `Err` with what is wrong, and then there is none.
fn kiran_room_from_json(r: *KiranRoom, text: Str, err: *KiranError): Result

# A source as JSON, as 1.1.0 writes one. `Ok` with a Str in the memory of `al`.
fn kiran_source_to_json(s: *KiranAcousticSource, al, err: *KiranError): Result

# A source from such a text. `Err` with what is wrong, and then it is none.
fn kiran_source_from_json(s: *KiranAcousticSource, text: Str, err: *KiranError): Result

# What a wall is built of as JSON, as 1.1.0 writes it, and its `size`. `Ok` with a Str in the memory of `al`.
fn kiran_wall_to_json(w: *KiranWall, al, err: *KiranError): Result

# A wall from such a text, or from 1.1.0's, a metre wide and high then. `Err` with what is wrong.
fn kiran_wall_from_json(w: *KiranWall, text: Str, err: *KiranError): Result
```

## rooms

Lets rooms, walls, doors and speed be heard: a room echoes, by its size and what it is of; a wall takes
from what is behind it, most from what is high; an open door lets sound through, which then comes from the door; and
what comes nearer is heard higher. It goes behind acoustics.cyr.

```cyrius
kiran_audio_start(world, 48000, &err)?;
kiran_acoustics_start(world, &err)?;
```

From then on whoever has a KiranRoom, a KiranWall or a KiranDoor counts, also from a scene. How all this is worked
out, and where it is simple, is in ADR 017.

```cyrius
# Where something was when it was last seen elsewhere, at which frame, or -1 before that, and how fast it goes since,
# in metres a second.
struct KiranMoved { known; at: f64[3]; when; speed: f64[3]; }

# A room in the world: `m` has where its x, y and z point, `at` where its middle is, and `back` leads from the world
# into it. `ear` is where the listener is, seen from it, and `lets` what its walls let through in each band.
struct KiranHereRoom {
    entity; room: *KiranRoom; m: f64[9]; at: f64[3]; back: f64[9]; volume: f64; low: f64[3]; high: f64[3];
    ear: f64[3]; lets: f64[KIRAN_BANDS];
}

# A wall that isn't a room's: a box, half as large as `half` along x, y and z.
struct KiranHereWall { m: f64[9]; at: f64[3]; back: f64[9]; half: f64[3]; ear: f64[3]; lets: f64[KIRAN_BANDS]; }

# A door: its middle, half its width and half its height as arrows, a normal of length 1, how large its opening is and
# how far it is open. `a` and `b` are the numbers of the rooms on its two sides, or -1 for outside.
struct KiranHereDoor { at: f64[3]; wide: f64[3]; high: f64[3]; normal: f64[3]; area: f64; open: f64; a; b; }

# The echo of a room. `left_scale` and `right_scale` are how loud it is for each ear, `was` the world's `echo` so far,
# `level` how much of that is left when the listener has gone elsewhere, and `since` how many frames ago the last
# sound went into it.
struct KiranEcho {
    entity; volume: f64; rt60: f64; left: KiranReverb; right: KiranReverb; left_scale: f64; right_scale: f64;
    was: f64; level: f64; leaves;
    since; longest;
}

# All of it. `calls` is what the mixer calls and comes first, so that the mixer's address of that is one of this. The
# next three are the world's KiranAcoustics for this block.
struct KiranHalls {
    calls: KiranHall; echoes: f64; muffles; shifts;
    rooms; rooms_many; rooms_most; walls; walls_many; walls_most; doors; doors_many; doors_most;
    echo: *KiranEcho; leaving; feed; other; frames; fed;
    rate; time; made; ear_who; ear: KiranMoved; ear_on; ear_room; celsius: f64; bends: f64[KIRAN_BANDS];
}

# What is kept of a voice: how it moves, how many decibels low and high sounds have more than those between them, now
# and next, dhvani's filters for both, and how much of it goes into the echo.
struct KiranHallVoice {
    moved: KiranMoved; fresh; low: f64; high: f64; next_low: f64; next_high: f64; which; filters: i64[2];
    fed: f64; feeds: f64;
}

# The walls on a straight way, in their order: at which share of the way each is, and what it lets through, eight
# f64s.
struct KiranBetween { many; at: f64[_KIRAN_HALL_WALLS]; lets: i64[_KIRAN_HALL_WALLS]; }

# A way through doors that is looked for: from `x` in room `room` to the listener, who hears what is `loud` close by
# and not farther than `most`. `doors` are those on it, and what arrives is added to `left` and `right`, eight f64s
# each.
struct KiranWay {
    x: *f64; most: f64; loud: f64; ears: *KiranEars; ear: *f64; doors: i64[_KIRAN_HALL_DOORS];
    left: *f64; right: *f64;
}

# Lets the rooms, walls and doors of a world be heard from now on, also those that a scene has from then on, and how
# fast things move. It gets a KiranAcoustics if it has none, by which each of these can be turned off. `Err` without
# kiran_audio_start, or without memory.
fn kiran_acoustics_start(w: *KiranWorld, err: *KiranError): Result
```
