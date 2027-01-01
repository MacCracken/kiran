# kiran-voice.cyr

dist/kiran-voice.cyr: figures that speak and animals that call. It goes behind kiran-audio.cyr and the bundles of goonj, naad, svara, varna, shabdakosh, shabda and prani.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## voices

Who has a voice: figures that speak and animals that call, and what a game gives them to say. talk.cyr
lets them be heard, with speech.cyr and calls.cyr. A program lists them behind the bundle for audio, with naad,
goonj, svara, varna, shabdakosh, shabda and prani before them.

```cyrius
var voice: KiranVoiceSource;
if (kiran_voice_init(&voice, str_from("guard")) == 0) { return 1; }
kiran_set(world, guard, &voice, &err)?;
...
kiran_speak(world, guard, str_from("Halt! Who goes there?"), &err)?;
```

```cyrius
# Who speaks. Append-only.
enum KiranSpeaker {
    KIRAN_SPEAKER_MALE = 0;
    KIRAN_SPEAKER_FEMALE = 1;
    KIRAN_SPEAKER_CHILD = 2;
}

# The voice of a figure. `profile_name` is whose it is, a text of the component's own: each name varies the voice of a
# man, a woman or a child, whichever `of` is, a little and always in the same way. A game can have voices of its own
# under a name: kiran_voices_profile.
#
# `rate` is how many times as fast somebody speaks, and `pitch_shift` how many semitones higher. A `spatial` voice is
# heard from where the entity is and as far as `max_distance` metres, and others are the same everywhere, as that of a
# narrator. While somebody is `speaking` they are heard; it goes off when they have said all that they were given. To
# cut them off, set it to false: what they were still going to say is forgotten.
struct KiranVoiceSource {
    profile_name: Str; of: KiranSpeaker; rate: f32; pitch_shift: f32; volume: f32; max_distance: f32; spatial: bool;
    speaking: bool;
}

# Gives its text back, of one that no world has taken.
fn kiran_voice_drop(s: *KiranVoiceSource): i64

# A voice of this name, as fast, as high and as loud as it is by itself, that is heard from where the entity is, up to
# 50 m. "male", "female" and "child" are the plain ones, and so is "default", which is a man's. Returns 1, or 0
# without memory.
fn kiran_voice_init(s: *KiranVoiceSource, profile: Str): i64

# Who speaks: "male", "female" or "child". Returns 1, or 0 for another word.
fn kiran_voice_of(s: *KiranVoiceSource, name: cstring): i64

# How many times as fast as by themselves they speak.
fn kiran_voice_rate(s: *KiranVoiceSource, rate: f32): i64

# How many semitones higher.
fn kiran_voice_pitch(s: *KiranVoiceSource, semitones: f32): i64

# How loud.
fn kiran_voice_volume(s: *KiranVoiceSource, volume: f32): i64

# The voice of an animal. `species_name` is what it is, a text of the component's own: "wolf", or a single one such as
# "wolf pup". `arousal` is how agitated it is, from 0 to 1, by which it gets louder and hoarser, and `fatigue` how
# tired its voice, by which it gets lower and quieter. `vocalizing` is what `speaking` is for a figure.
struct KiranCreatureVoiceSource {
    species_name: Str; arousal: f32; fatigue: f32; volume: f32; max_distance: f32; spatial: bool; vocalizing: bool;
}

# Gives its text back, of one that no world has taken.
fn kiran_creature_voice_drop(s: *KiranCreatureVoiceSource): i64

# The voice of one that is calm and rested. Returns 1, or 0 without memory.
fn kiran_creature_voice_init(s: *KiranCreatureVoiceSource, species: Str): i64

# How agitated it is.
fn kiran_creature_voice_arousal(s: *KiranCreatureVoiceSource, arousal: f32): i64

# How tired its voice is.
fn kiran_creature_voice_fatigue(s: *KiranCreatureVoiceSource, fatigue: f32): i64

# How loud it is.
fn kiran_creature_voice_volume(s: *KiranCreatureVoiceSource, volume: f32): i64

# How long a text can be that is spoken, in bytes: some three minutes. One that is longer is given in parts.
const KIRAN_SPEECH_MOST = 4096;

# That an entity is to speak: an event. Its text goes with it.
struct KiranSpeechRequest { entity; text: Str; }

# That an animal is to call: an event. `intent` is a call, such as "howl", or what it is about, such as "alarm".
struct KiranVocalizeRequest { entity; intent: Str; }

# How many texts can wait until an entity has said what it is saying, and how many calls. It may be given another one
# once it has begun with the next.
const KIRAN_SPEECH_WAITS = 64;

# Lets an entity with a KiranVoiceSource say this, behind what it was given before. `Ok` with 1, or with 0 when nobody
# will say it: in a world without KiranEvents, or when KIRAN_SPEECH_WAITS others wait for the entity already, which the
# log tells once. `Err` for more than KIRAN_SPEECH_MOST bytes, or without memory.
fn kiran_speak(w: *KiranWorld, entity, text: Str, err: *KiranError): Result

# Lets an animal with a KiranCreatureVoiceSource call, behind the calls that it was given before. `intent` is a call:
# howl, bark, growl, roar, hiss, chirp, trill, whine, rumble, purr, yelp, screech, stridulate or buzz. Or it is what
# the call is about: alarm, territorial, mating, distress, idle, threat or social; each species has a call for each of
# these. `Ok` and `Err` are as those of kiran_speak.
fn kiran_vocalize(w: *KiranWorld, entity, intent: Str, err: *KiranError): Result

# Takes the KiranSpeechRequests that wait, and marks those who are to speak as `speaking`. `Ok` with how many there
# are: kiran_drained<KiranSpeechRequest> has them, number 0 first, for a game that shows them as text or speaks them
# itself. One for an entity without a KiranVoiceSource is told in the log, and comes behind them. `Err` without
# memory.
#
# With kiran_voices_start one comes behind them as well for which KIRAN_SPEECH_WAITS others wait already. The log tells
# that once, and again only after all of these were said.
#
# With kiran_voices_start what they say is heard, and kiran_audio_render calls this by itself for all that wait then.
fn kiran_process_speech_requests(w: *KiranWorld, err: *KiranError): Result

# The same for the KiranVocalizeRequests of animals, which are `vocalizing` then.
fn kiran_process_vocalize_requests(w: *KiranWorld, err: *KiranError): Result

# A voice as JSON: `Ok` with a Str in the memory of `al`, `Err` without memory. Whether it speaks isn't in it. What
# 1.1.0 doesn't have is only there when it isn't what it is at first.
fn kiran_voice_to_json(s: *KiranVoiceSource, al, err: *KiranError): Result

# Makes `s` the voice that a JSON text says. `Err` for what is none, with where, or without memory; then `s` is
# nothing that has to be given back.
fn kiran_voice_from_json(s: *KiranVoiceSource, text: Str, err: *KiranError): Result

# An animal's voice as JSON.
fn kiran_creature_voice_to_json(s: *KiranCreatureVoiceSource, al, err: *KiranError): Result

# Makes `s` the one that a JSON text says. See kiran_voice_from_json.
fn kiran_creature_voice_from_json(s: *KiranCreatureVoiceSource, text: Str, err: *KiranError): Result
```

## speech

Says a text: shabda finds how its words are spoken, and svara makes the sounds of them, one after the
other and only when they are about to be heard. A sentence takes some 10 ms for each second of it, and a frame of a
game has 16 for everything.

UPSTREAM(L42) — how the sounds are put together is kiran's, as svara's own way speaks twice as fast as it plans to,
and hisses 20 dB louder than it speaks; both are on its roadmap. Here a sentence lasts as long as planned, and each
sound is as loud as Fletcher measured it.

```cyrius
# What is said by a voice, or called: what every `work` of a voice begins with. `over` is 1 when it is to be cut off,
# `text` is a copy of what was asked for, and `arena` the memory of what the libraries make of it.
struct KiranSaying { over; text: Str; arena; }

# A text that is being said. `sequence` are svara's sounds for it, `many` of them, of which number `next` comes next,
# `voice` who speaks, and `maker` what makes one after the other, `speed` times as fast and at `rate` frames a second.
# Each goes over into the next: `least` is how many frames that takes unless one of them is shorter, `hold` how many
# at most, and `before` how many it took the last time. `longest` is how many frames one sound has at most. `given`
# frames are finished, and `pending` more are made that may still change.
struct KiranSpeech {
    over; text: Str; arena; sequence; many; next; voice; maker; speed: f64; rate: f64; least; hold; before;
    pending; given; longest;
}
```

## calls

Lets an animal call: prani makes the sound, 5 ms of it at a time and only when it is about to be heard.
A howl of three seconds takes some 25 ms, and a frame of a game has 16 for everything.

```cyrius
# A call that is being made, all `total` frames of it, of which `given` are finished, by prani's `stream`, in pieces of
# `size`, each made in `piece`; and how loud it is on top of that.
struct KiranCall { over; text: Str; arena; stream; piece; size; total; given; loud: f64; }
```

## talk

Lets figures and animals be heard: each says what it was given, one after the other, from where it is.

```cyrius
kiran_audio_start(world, 48000, &err)?;
kiran_voices_start(world, &err)?;
...
kiran_speak(world, guard, str_from("Halt! Who goes there?"), &err)?;
kiran_vocalize(world, wolf, str_from("howl"), &err)?;
```

```cyrius
# Something that waits until an entity has said what it is saying: `kind` is speech or a call. `told` is 1 when the log
# has told that too much waits for this entity, or did so for the one before this.
struct KiranWaiting { kind; entity; text: Str; told; }

# A voice that the game has under a name: svara's.
struct KiranOwnVoice { name: Str; voice: i64[9]; }

# What voices need, a resource. `engine` is shabda's, for texts in one language, `waiting` what is still to be said,
# in its order, `own` the voices of the game, `calls` how many calls there have been, and `begun` how many voices have
# begun in this block.
struct KiranVoices { engine; waiting; own; calls; begun; }

# What an entity is saying at the moment, for a game that shows it as well: a text that is the engine's, until the
# next kiran_audio_render, or 0 when it says nothing. Between two texts it is the one that comes.
fn kiran_voice_text(w: *KiranWorld, entity): Str

# Gives svara's voice `profile` this name: every KiranVoiceSource with it speaks like that, whatever its `of` is. It
# is copied, and takes the place of another one with this name. `Err` without kiran_voices_start or without memory.
#
#     var smith = svara_voice_with_breathiness(svara_voice_new_male(), 0.2);
#     kiran_voices_profile(world, str_from("smith"), smith, &err)?;
fn kiran_voices_profile(w: *KiranWorld, name: Str, profile, err: *KiranError): Result

# Lets all texts be in this language from now on: one of shabda's SHABDA_LANG_*, for English, Spanish, German, Hindi,
# Arabic or Sanskrit. `Err` without kiran_voices_start, for a language that it doesn't know, or without memory.
fn kiran_voices_language(w: *KiranWorld, language, err: *KiranError): Result

# How many frames there have to be in a second. With fewer svara can't make the sounds that hiss.
const KIRAN_VOICE_RATE_MIN = 16000;

# Lets figures and animals be heard from now on, also those that a scene has from then on: what they are given by
# kiran_speak and kiran_vocalize they say one after the other. A world without KiranEvents gets them. After another
# kiran_audio_start it is called again; the voices of the game and what waits to be said are still there then. `Err`
# without kiran_audio_start, when that has fewer than KIRAN_VOICE_RATE_MIN frames in a second, or without memory.
#
# It belongs in front of a program's first thread, and so do the languages that a game speaks. What one needs is made
# ready once, and when there is no memory for that while threads run, a library can still end the program.
fn kiran_voices_start(w: *KiranWorld, err: *KiranError): Result
```
