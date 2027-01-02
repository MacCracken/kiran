# kiran-audio.cyr

dist/kiran-audio.cyr: sounds, and what is heard of them. A program lists it behind the core, abaco's bundle and dhvani-core.cyr.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## sounds

What a game says of its sounds: which file an entity plays and how loud, which weather or machine it
is, what sets a sound off, and how loud music, effects and speech are. mix.cyr makes the sound.

```cyrius
var hum: KiranSoundSource;
if (kiran_sound_init(&hum, str_from("sounds/hum.wav")) == 0) { return 1; }
kiran_sound_looping(&hum, true);
kiran_sound_play(&hum);
kiran_set(world, machine, &hum, &err)?;
```

```cyrius
# What a sound belongs to, each with a volume of its own. The master volume scales all others. Append-only: these are
# never renumbered.
enum KiranMixBus {
    KIRAN_BUS_MASTER = 0;
    KIRAN_BUS_MUSIC = 1;
    # Effects, which every sound is at first.
    KIRAN_BUS_SFX = 2;
    KIRAN_BUS_AMBIENT = 3;
    KIRAN_BUS_DIALOGUE = 4;
    KIRAN_BUS_UI = 5;
}

# A sound that an entity makes, from the file `source`, whose text is the component's own. `volume` is 1 for as loud
# as the file is, and `pitch` 2 for twice as fast and an octave higher. A `spatial` one is heard from where the entity
# is, and not at all from `max_distance` metres on; others are the same everywhere.
#
# `playing` says that it is to be heard, and goes off at the end of one that doesn't loop. `fade` is how far it is
# faded in, 0 for silent, and `fading_out` which way that goes: by itself in `fade_time` seconds, which are 1 at
# first. `again` lets it begin from its start. `level` and `seen` are the fade without any error, and what it was
# rounded to.
struct KiranSoundSource {
    source: Str; volume: f32; pitch: f32; spatial: bool; looping: bool; max_distance: f32; bus: KiranMixBus;
    playing: bool; fade: f32; fading_out: bool; fade_time: f32; again: bool; level: f64[3]; seen: f32;
}

# Gives its text back, of one that no world has taken.
fn kiran_sound_drop(s: *KiranSoundSource): i64

# A sound from this file that isn't playing yet: as loud as it is, heard from where the entity is, up to 50 m. Returns
# 1, or 0 without memory.
fn kiran_sound_init(s: *KiranSoundSource, source: Str): i64

# Lets it be from another file, from its beginning on. Returns 1, or 0 without memory, and then nothing has changed.
fn kiran_sound_source(s: *KiranSoundSource, source: Str): i64

# How loud it is.
fn kiran_sound_volume(s: *KiranSoundSource, volume: f32): i64

# Whether it begins again at its end.
fn kiran_sound_looping(s: *KiranSoundSource, looping: bool): i64

# Lets it be the same everywhere, as music is.
fn kiran_sound_flat(s: *KiranSoundSource): i64

# From how many metres on it isn't heard any more.
fn kiran_sound_reach(s: *KiranSoundSource, distance: f32): i64

# How many times as fast it is played.
fn kiran_sound_pitch(s: *KiranSoundSource, pitch: f32): i64

# What it belongs to.
fn kiran_sound_bus(s: *KiranSoundSource, bus): i64

# Plays it from its beginning, at its full volume.
fn kiran_sound_play(s: *KiranSoundSource): i64

# Lets it be silent. What plays next begins from the start.
fn kiran_sound_stop(s: *KiranSoundSource): i64

# Lets it get louder from silence on, in its `fade_time`. One that isn't playing begins from its start.
fn kiran_sound_fade_in(s: *KiranSoundSource): i64

# Lets it get quieter from where it is, and stop once it is silent.
fn kiran_sound_fade_out(s: *KiranSoundSource): i64

# Lets the fade go on by dt seconds, when a whole one takes `duration`; one that takes no time is over at once. At 0
# the sound stops. Returns how loud it is then: `volume` times the fade. A sound fades by itself while it is mixed;
# this is for a game that does without that. A time that is none, or below 0, changes nothing.
fn kiran_sound_step_fade(s: *KiranSoundSource, dt: f32, duration: f32): f32

# How many sounds of a kind may be heard at once, and how many are: a game asks before it plays one, and says when one
# is over.
struct KiranSoundPool { max_voices; active; }

# So many at once.
fn kiran_sound_pool_init(p: *KiranSoundPool, most): i64

# Whether another one may be played, which is counted then.
fn kiran_sound_pool_play(p: *KiranSoundPool): i64

# One of them is over.
fn kiran_sound_pool_release(p: *KiranSoundPool): i64

# Whether no other one may be played.
fn kiran_sound_pool_is_full(p: *KiranSoundPool): i64

# How loud music, effects and the others are, from 0 to 1, by KiranMixBus. A resource of the world; without it each is
# as in a new one.
struct KiranMixBusVolumes { volumes: f32[_KIRAN_BUSES]; }

# Music at 0.7, surroundings at 0.5, the sounds of menus at 0.8, and all else at 1.
fn kiran_bus_init(v: *KiranMixBusVolumes): i64

# Sets a volume: 0 for less than that, and 1 for more. One that is no number changes nothing.
fn kiran_bus_set(v: *KiranMixBusVolumes, bus, volume: f32): i64

# A volume; 1 for a bus that there isn't.
fn kiran_bus_get(v: *KiranMixBusVolumes, bus): f32

# How loud what belongs to it is in the end: its volume times the master's.
fn kiran_bus_effective(v: *KiranMixBusVolumes, bus): f32

# Turns one off.
fn kiran_bus_mute(v: *KiranMixBusVolumes, bus): i64

# A sound that is made and not read from a file: `kind` is what makes it, `of` what that is of, such as snow for
# footsteps, `intensity` how strong it is, from 0 to 1, and `variation` any number: another one sounds a little
# different. While it is `active` it is heard, from where the entity is and as far as `max_distance` metres, or
# everywhere if the entity has no place or this isn't `spatial`, as rain does. A thunder and an impact are heard once,
# and `active` goes off.
struct KiranEnvironmentSound {
    kind: KiranEnvironmentKind; of; intensity: f32; variation: u64; volume: f32; active: bool; max_distance: f32;
    spatial: bool;
}

# One of this kind, of the first that it can be of, that is heard at once and as strong as it can be.
fn kiran_environment_init(s: *KiranEnvironmentSound, kind): i64

# What it is of, by its name: "Snow". Returns 1, or 0 when this kind can't be of that.
fn kiran_environment_of(s: *KiranEnvironmentSound, name: cstring): i64

# How strong it is.
fn kiran_environment_intensity(s: *KiranEnvironmentSound, intensity: f32): i64

# Which of its variations it is.
fn kiran_environment_variation(s: *KiranEnvironmentSound, variation): i64

# How loud it is.
fn kiran_environment_volume(s: *KiranEnvironmentSound, volume: f32): i64

# A machine that is heard: how many times a minute it turns, and how much it has to pull, from 0 to 1. The rest is as
# for a KiranEnvironmentSound.
struct KiranMechanicalSound {
    kind: KiranMechanicalKind; of; rpm: f32; load: f32; volume: f32; active: bool; max_distance: f32;
}

# One of this kind that stands still.
fn kiran_mechanical_init(s: *KiranMechanicalSound, kind): i64

# What it is of, by its name: "Diesel". Returns 1, or 0 when this kind can't be of that.
fn kiran_mechanical_of(s: *KiranMechanicalSound, name: cstring): i64

# How many times a minute it turns.
fn kiran_mechanical_rpm(s: *KiranMechanicalSound, rpm: f32): i64

# How much it has to pull.
fn kiran_mechanical_load(s: *KiranMechanicalSound, load: f32): i64

# How loud it is.
fn kiran_mechanical_volume(s: *KiranMechanicalSound, volume: f32): i64

# That sound is heard from where this entity is. Only one of them counts, the one with the smallest index.
struct KiranAudioListener { nothing; }

# How loud a sound is at this distance: less and less in a straight line, and silent from `most` on.
fn kiran_audio_gain(distance: f32, most: f32): f32

# How far to the side a sound is by 1.1.0's measure, from -1 for left to 1 for right: by how many metres, in shares of
# `most`. kiran_audio_render doesn't use it: it goes by the direction (ADR 016).
fn kiran_audio_pan(x: f32, most: f32): f32

# When a KiranSoundTrigger acts. Append-only.
enum KiranTriggerKind {
    # When the entity meets somebody.
    KIRAN_TRIGGER_COLLISION_START = 0;
    # When they part.
    KIRAN_TRIGGER_COLLISION_STOP = 1;
    # When the game says the word: kiran_sound_action.
    KIRAN_TRIGGER_ACTION = 2;
}

# Lets the entity's KiranSoundSource play the file `source` at this volume when something happens. `action` is the
# word for it, or 0.
struct KiranSoundTrigger { kind: KiranTriggerKind; action: Str; source: Str; volume: f32; }

# Gives its texts back, of one that no world has taken.
fn kiran_trigger_drop(t: *KiranSoundTrigger): i64

# Plays the file when the entity meets somebody. Returns 1, or 0 without memory.
fn kiran_trigger_on_collision(t: *KiranSoundTrigger, source: Str): i64

# Plays it when the entity and somebody part.
fn kiran_trigger_on_parting(t: *KiranSoundTrigger, source: Str): i64

# Plays it when the game says this word.
fn kiran_trigger_on_action(t: *KiranSoundTrigger, action: Str, source: Str): i64

# How loud.
fn kiran_trigger_volume(t: *KiranSoundTrigger, volume: f32): i64

# That an entity does something: an event. Its text goes with it.
struct KiranSoundAction { action: Str; entity; }

# Publishes that an entity does something, such as "jump". `Ok` with 1, or with 0 in a world without KiranEvents.
fn kiran_sound_action(w: *KiranWorld, entity, action: Str, err: *KiranError): Result

# Sets off every sound for which something has happened: it takes the KiranSoundActions, and with audio_bodies.cyr the
# KiranCollisions, which others can still see with kiran_drained. Call it once in a frame. `Ok` with how many sounds
# were set off; `Err` without memory, for the one that it happened to, and the others play.
fn kiran_sound_triggers(w: *KiranWorld, err: *KiranError): Result

# What other bundles do for sounds, a resource: `collided` is a function that sets off the sounds of those who have
# met, and `met` how far it has read the collisions.
struct KiranSoundHooks { collided; met: KiranReader; }

# A sound as JSON: `Ok` with a Str in the memory of `al`, `Err` without memory. Whether it plays isn't in it.
fn kiran_sound_to_json(s: *KiranSoundSource, al, err: *KiranError): Result

# Makes `s` the sound that a JSON text says. `Err` for what is none, with where, or
# without memory; then `s` is nothing that has to be given back.
fn kiran_sound_from_json(s: *KiranSoundSource, text: Str, err: *KiranError): Result

# A sound that is made as JSON.
fn kiran_environment_to_json(s: *KiranEnvironmentSound, al, err: *KiranError): Result

# Makes `s` the one that a JSON text says. See kiran_sound_from_json.
fn kiran_environment_from_json(s: *KiranEnvironmentSound, text: Str, err: *KiranError): Result

# A machine as JSON.
fn kiran_mechanical_to_json(s: *KiranMechanicalSound, al, err: *KiranError): Result

# Makes `s` the one that a JSON text says. See kiran_sound_from_json.
fn kiran_mechanical_from_json(s: *KiranMechanicalSound, text: Str, err: *KiranError): Result

# A trigger as JSON: its kind is `"CollisionStart"`, `"CollisionStop"` or `{"Action":"jump"}`.
fn kiran_trigger_to_json(t: *KiranSoundTrigger, al, err: *KiranError): Result

# Makes `t` the trigger that a JSON text says. See kiran_sound_from_json.
fn kiran_trigger_from_json(t: *KiranSoundTrigger, text: Str, err: *KiranError): Result
```

## mix

Makes the sound of a world: all that plays, each as loud as it is where the listener stands and from the
side on which it is, mixed into finished stereo. dhvani does the mixing.

```cyrius
kiran_audio_start(world, 48000, &err)?;
...
var out: f32[1600];                                  # 800 frames of left and right: a 60th of a second
kiran_audio_render(world, &out, 800, &err)?;
```

Sounds come from files with sound_files.cyr, and weather and machines with sound_made.cyr, each a bundle of its own.
A game can also hand in a sound itself: kiran_audio_give.

It is worked out in blocks of `buffer_size` frames. What changes from one to the next, how loud a sound is and on
which side, goes over a whole block and doesn't jump; a sound that stops, or whose entity is gone, is silent after
one more.

```cyrius
# A sound that was read: `samples`, f32s for the engine's rate, each frame one after the other. `bad` is what went
# wrong with it, and then it has none. Of one that is made while it is heard only the last frames are there, so many
# that `mask` has a bit for each of them: frame i is at i & mask. For one that is there as a whole that is -1. `rest`
# is 0 when all `samples` are finished, and else what the others are made of. `job` is the KiranSoundJob that reads it
# (sound_later.cyr), or 0.
struct KiranSoundData { path: Str; samples: *f32; frames; channels; bad; mask; rest: *KiranSoundRest; job; }

# What there is of a sound that came at another rate than the engine's, until all of it was brought to that: `total`
# frames of f64s in `each` channels at `from`, in the memory of `arena`, as this is itself. `by` is what makes the
# engine's rate of theirs. That is done page by page: `pages` has a bit for each that is finished, and `left` of them
# aren't.
struct KiranSoundRest { arena; from: *f64; total; each; by: *KiranSoundRate; pages: *i64; left; }

# What makes the engine's rate of `rate`, for one channel or two: dhvani's `maker`, for the `users` sounds that aren't
# finished. It takes `piece` frames at a time from `some`, gives them in `made`, and looks `ahead` frames ahead.
struct KiranSoundRate { rate; channels; users; arena; maker; some; made; piece; ahead; }

# A sound that is heard. `key` is what it is and of whom, and all are in its order. `data` is what it plays, `place`
# how many frames of that are over, without any error, `pitch` how fast, and `left` and `right` how loud it was at the
# end of the last block; `begun` that there was one, and `flat` that a stereo sound keeps its two sides.
#
# The rest is for a sound that is made. `synth` makes it, in the memory of `arena`: what it is, what of, how strong
# and which variation. One that is heard `once` goes on until `length` frames are over, or its data, whatever becomes
# of its entity: as loud as `loud`, and no farther than `most` metres.
#
# `shift` is how many times as high it is heard because it moves, 1 when it doesn't, and `shifted` how many at the end
# of the last block. `hall` is what rooms.cyr keeps of it, or 0.
#
# Speech is made while it is heard: `feed(audio, voice)` sees to it that `data` has what the next block needs, `work`
# is what that goes by, and `drop(voice)` gives it back.
struct KiranVoice {
    entity; key; data: *KiranSoundData; place: i64[35]; pitch: f64; looping: bool; begun; left: f64; right: f64; flat;
    synth; arena; kind; of; strength; variation: u64; once; length; loud: f64; most: f64;
    shift: f64; shifted: f64; hall; feed; work; drop;
}

# What changes a sound on its way to the ears: functions of the bundle for acoustics.
#
# `note(world, audio, frames)` is called whenever sound is fetched, `enter(world, audio, ears)` before a block and
# `leave(world, audio)` after it. `hear(world, audio, ears, voice, call)` changes how loud a voice is on both sides,
# by a KiranHeard, and `pass(audio, voice)` its block in the engine's `one`. `free(voice)` gives back what it kept of
# one, and `drop(hall)` all of it, which is the engine's.
struct KiranHall { note; enter; hear; pass; leave; free; drop; }

# How a voice is heard: `placed` is 1 when it comes from a place, which is not farther than `most` metres then, `loud`
# how loud it is close by, and `to` what it is on the left and on the right.
struct KiranHeard { placed; most: f64; loud: f64; to: f64[2]; }

# Makes the sound of a world, a resource. `master_volume` is for all of it, `sample_rate` how many frames there are in
# a second, and `buffer_size` how many in a block. `listener` is whose ears these are, once `has_listener` is 1.
#
# `clock` and `graph` are dhvani's. `files` has the sounds, `voices` those that are heard and `tails` those that end.
# `ready` has the last block, of which `waiting` frames are still to be fetched, and `heard` how many sounds were in
# it. `read`, see KiranSoundCame, and `play` are functions of the other bundles, or 0, `makers` what they add to a
# block, and `hall` a KiranHall of theirs. `rates` are the KiranSoundRate that there are. `behind` is 1 when files are
# read while the game goes on.
struct KiranAudio {
    master_volume: f32; sample_rate; buffer_size; listener; has_listener;
    clock; graph; input; processor; left; right; both; one; limiter; arena;
    files; voices; tails; ready: *f32; waiting; heard; read; play; makers: i64[_KIRAN_MAKERS]; hall: *KiranHall; rates;
    behind;
}

# Makes an engine for so many frames in a second, 1,024 to a block. `Err` for a rate that dhvani doesn't know, from 1
# to 768,000, or without memory.
fn kiran_audio_init(a: *KiranAudio, sample_rate, err: *KiranError): Result

# Makes the blocks this long, from 16 frames to 65,536. A sound begins with a block, so with shorter ones it comes
# sooner after it was started, and there is a little more to do. Call it before a graph is put to use: that is another
# one afterwards. `Err` for another length or without memory, and then nothing has changed.
fn kiran_audio_set_buffer_size(a: *KiranAudio, frames, err: *KiranError): Result

# Gives the memory back.
fn kiran_audio_drop(a: *KiranAudio): i64

# Says whose ears these are. Until then they are those of the entity with a KiranAudioListener.
fn kiran_audio_set_listener(a: *KiranAudio, entity): i64

# Whose they are, by kiran_audio_set_listener, or KIRAN_ENTITY_NONE.
fn kiran_audio_listener(a: *KiranAudio): i64

# How many frames there are in a second.
fn kiran_audio_sample_rate(a: *KiranAudio): i64

# How many there are in a block.
fn kiran_audio_buffer_size(a: *KiranAudio): i64

# How many seconds of sound have been made.
fn kiran_audio_position(a: *KiranAudio): f64

# Lets a block's time go by without making its sound.
fn kiran_audio_advance(a: *KiranAudio): i64

# dhvani's graph, for a game that changes the finished sound: an echo, or how things are heard under water. Its node 0
# is what kiran has mixed, once kiran_audio_graph_ready was called; what comes out of the last node is heard.
fn kiran_audio_graph(a: *KiranAudio): i64

# Puts the graph to use as it is now: call it after each change of its nodes or of what goes where. The game adds its
# nodes with dhvani_graph_add_node, from number 1 on, and leads 0 into them with dhvani_graph_connect. `Err` when it
# goes in a circle or leads nowhere, or without memory; then what was heard before still is.
fn kiran_audio_graph_ready(a: *KiranAudio, err: *KiranError): Result

# How many samples a sound can have at the engine's rate, all channels together: 512 MB, or 23 minutes in stereo at
# 48,000 frames a second.
const KIRAN_SOUND_MOST = 134217728;

# Hands a sound to the engine that isn't in a file, under the name `path`: `frames` times `channels` f32s, each frame
# one after the other, at this rate. They are copied, and take the place of what had this name; one that is no number,
# or has no end, is silence. At another rate than the engine's they are brought to that while they are heard, or by
# kiran_audio_load all at once. `Err` for less than one channel or more than 32, for a rate that there isn't, for more
# than KIRAN_SOUND_MOST samples, or without memory.
fn kiran_audio_give(a: *KiranAudio, path: Str, samples: *f32, frames, channels, rate, err: *KiranError): Result

# Reads a sound before it is needed, so that no frame waits for it: `Ok` with how many frames it has, also when it was
# read before. `Err` with what is wrong with the file; it is read again the next time that somebody calls this.
fn kiran_audio_load(a: *KiranAudio, path: Str, err: *KiranError): Result

# Gives the memory of a sound back. Where it is still heard it is silent from now on. Returns whether there was one.
fn kiran_audio_forget(a: *KiranAudio, path: Str): i64

# Where the ears of the entity `who` are, and which way is right for them, of any length: three KiranWides each. `above`
# is on whom all that is heard hangs, for as long as these ears are looked at: _kiran_ears_forget gives it back. `on`
# is 0 when nobody listens: then every sound is as if it were everywhere.
struct KiranEars { on; who; at: f64[9]; right: f64[9]; above: KiranAboves; }

# How many sounds that are heard once play at a time.
const KIRAN_SOUNDS_ONCE = 128;

# Makes the next `frames` frames of a world's sound: two f32s for each at `out`, left and right, from -1 to 1. Call it
# as often as sound is needed; how many frames one asks for at a time changes nothing in them. Whatever plays goes on
# meanwhile, fades fade, and `playing` goes off at the end of a sound.
#
# `Ok` with how many sounds are heard at the end of it, or `Err` without kiran_audio_start. A file that can't be read
# is told in the log, and its sound stops; kiran_audio_load says why. Without memory a sound begins later.
fn kiran_audio_render(w: *KiranWorld, out: *f32, frames, err: *KiranError): Result

# Lets a world be heard, with so many frames in a second: it gets a KiranAudio, and the sounds of scenes that are
# spawned from now on become KiranSoundSources, of which those that loop play at once. `Ok` with the KiranAudio.
fn kiran_audio_start(w: *KiranWorld, sample_rate, err: *KiranError): Result
```

## sound_steps

The sound of a game that runs in kiran's loop: each step makes as much of it as it lasts.

```cyrius
kiran_audio_start(world, 48000, &err)?;
kiran_audio_play(world, &keep, file, &err)?;         # keep(file, samples, frames) after each step
```

Making sound changes the world: a sound that is over has stopped playing, and the game may wait for that. So it is
made in the steps and never when a loudspeaker asks for it, and a game goes the same way with one and without, on
every machine. Who brings it to a loudspeaker is in loudspeaker.cyr.

```cyrius
# What goes along with the loop. `owed` is how much sound the steps so far have still to make, in frames times `steps`
# of the KiranClock: at 48,000 in a second and 60 steps each makes 800, and at 44,100 735, but at 22,050 every second
# one has one more. `made` has room for `room` frames. Each step's goes to take(with, made, frames), unless `take` is 0.
struct KiranSoundSteps { made: *f32; room; take; with; owed: KiranSum64; }

# Lets each step of kiran's loop make its sound, and hands it on: take(with, samples, frames), with two f32s for each
# frame, left and right, which are only there until it returns. `take` may be 0, when nobody is to hear it: what plays
# goes on and ends all the same. Nobody else calls kiran_audio_render then. In a pause there are no steps, and no sound.
#
# `Ok` with 1, or with 0 when it was so already and only goes to somebody else from now on. `Err` without
# kiran_game_start or kiran_audio_start, or without memory.
fn kiran_audio_play(w: *KiranWorld, take, with, err: *KiranError): Result
```

## sound_later

Sound files that are read by another thread, while the game goes on.

```cyrius
kiran_audio_read_files(world, &err)?;
kiran_audio_read_behind(world, &err)?;
...
kiran_audio_ready(world, &err)?;                       # before a level begins: all that somebody in it has
```

A minute of FLAC takes half a second to decode, and the picture stood still for that long when it was first heard.
Read behind, a sound begins as soon as it is there, from its beginning (the maintainer, 2027-01-01). Until then it
plays as far as the game is concerned: `playing` stays on.

When a sound comes late then depends on the machine. So kiran_game_play, which goes as fast as it can and shows
nobody anything, waits for each: it gives the same bits everywhere.

```cyrius
# What was read of a file, for an engine of some rate: `samples`, `frames` and `channels`, as those of KiranSoundData,
# when it came at that rate. Else they are 0, and it is still to be brought to it: dhvani's `buffer`, in the memory of
# `al`. The bundle for files has the function that reads, read(rate, path, came, err): 0, or a code with the reason in
# `err`. It looks at nothing of the world's, as another thread may be the one that calls it.
struct KiranSoundCame { samples: *f32; frames; channels; al; buffer; }

# A file that is read by another thread: `read` is the engine's, and `code` what it returned, with the reason in `why`.
# `state` is a _KiranSoundJobState, for both threads.
struct KiranSoundJob { state; rate; path: Str; read; code; came: KiranSoundCame; why: KiranError; }

# Lets sound files be read by other threads from now on, while the game goes on: a sound that isn't there yet when it is
# to be heard begins when it is. The world gets a KiranJobs unless it has one. `Err` without kiran_audio_start or
# memory.
fn kiran_audio_read_behind(w: *KiranWorld, err: *KiranError): Result

# Reads all sound files that somebody in the world has, or that are to play when something happens, and waits for them:
# before a level begins, so that none comes late. With kiran_audio_read_behind they are read side by side. `Ok` with how
# many are there; one that can't be read is told when it is to be heard. `Err` without kiran_audio_start.
fn kiran_audio_ready(w: *KiranWorld, err: *KiranError): Result
```
