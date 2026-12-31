# kiran-behavior.cyr

dist/kiran-behavior.cyr: who somebody is, how they feel, and how they think. It goes behind the core and bhava-f64.cyr.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## behavior

Who somebody is and how they feel, on bhava: 15 traits that stay, and six feelings that come with
what happens to them and go by themselves.

```cyrius
kiran_behavior_start(world, &err)?;
var p: KiranPersonality;
if (kiran_personality_init(&p, str_from("Tilda")) == 1) {
    kiran_personality_trait(&p, BHV_TRAIT_KIND_PATIENCE, BHV_TRAIT_LEVEL_LOW);
    kiran_set(world, guard, &p, &err)?;
}
var rude = KiranMoodStimulus { guard, BHV_EMOTION_FRUSTRATION, 0.3 };
kiran_publish(events, &rude, &err)?;
kiran_moods_step(world, 1.0 / 60.0);                 # once in a frame
```

None of this moves anybody. A game asks how somebody feels, and with ask_moods.cyr a language model is told.

UPSTREAM(L15) — a mood is bhava's in f64 (bhava-f64.cyr), as the one in f32 drifts away from frame to frame (C69,
C70).

```cyrius
# Who somebody is: their traits, how they feel by now, each feeling from -1 to 1, after how many seconds that is half as
# strong, or 0 for never, and whether anything gets to them.
struct KiranPersonality { profile: BhvPersonalityProfile; mood: Bhv64MoodVector; half_life: f64; active: bool; }

# How they feel, for bhava's calls.
fn kiran_personality_mood(p: *KiranPersonality): *Bhv64MoodVector

# Gives its texts back, of one that no world has taken.
fn kiran_personality_drop(p: *KiranPersonality): i64

# Somebody of this name with nothing special about them, who feels nothing in particular. A feeling is half as strong
# after five minutes, as bhava has it. Returns 1, or 0 without memory.
fn kiran_personality_init(p: *KiranPersonality, name: Str): i64

# Gives them a trait, a BHV_TRAIT_KIND_*, to this extent, a BHV_TRAIT_LEVEL_*.
fn kiran_personality_trait(p: *KiranPersonality, kind, level): i64

# To which extent they have it.
fn kiran_personality_trait_of(p: *KiranPersonality, kind): i64

# How strong a feeling is, a BHV_EMOTION_*, from -1 to 1.
fn kiran_personality_feels(p: *KiranPersonality, emotion): f32

# Which feeling is the strongest, or its opposite: with a joy of -0.8 it is joy. kiran_personality_state tells the two
# apart.
fn kiran_personality_dominant(p: *KiranPersonality): i64

# How strongly they feel, whatever it is: how far away they are from feeling nothing.
fn kiran_personality_intensity(p: *KiranPersonality): f32

# In which of bhava's twelve moods they are, a BHV_MOOD_STATE_*: calm, content, melancholy, frustrated and so on.
fn kiran_personality_state(p: *KiranPersonality): i64

# Adds to a feeling, or takes from it below 0: so much, but no more than 1 at once, and never past 1 or -1.
fn kiran_personality_stimulate(p: *KiranPersonality, emotion, intensity: f32): i64

# Takes this part of each feeling away, from 0 to 1.
fn kiran_personality_decay(p: *KiranPersonality, factor: f32): i64

# Lets `dt` seconds go by for them.
fn kiran_personality_calm(p: *KiranPersonality, dt: f64): i64

# An event: something gets to `entity`, and makes this feeling of theirs so much stronger, or weaker below 0.
struct KiranMoodStimulus { entity; emotion; intensity: f32; }

# Lets all that has happened get to those whom it is for. It is over then, also for whoever isn't active or is gone.
# Returns how many it did get to.
fn kiran_moods_stir(w: *KiranWorld): i64

# Takes this part of each feeling away from everybody who is active, whatever their half-life is.
fn kiran_moods_decay(w: *KiranWorld, factor: f32): i64

# Does both in a step of `dt` seconds of the game: what has happened gets to them, and what they felt before that has
# calmed down, at any number of frames a second alike. Returns how many something got to.
fn kiran_moods_step(w: *KiranWorld, dt: f64): i64

# How somebody like this talks, for a language model: a line for each trait that is something special, their mood, and
# how somebody in it talks (C107). A text in the memory of `al`: `Ok` with the Str, or `Err` without memory.
#
#     ## Personality
#
#     - Move quickly. Don't linger on explanations — assume the user keeps up.
#
#     Current mood: frustrated (intensity: 0.75)
#     Be terse and impatient. Cut to the point. Tolerate no fluff.
fn kiran_personality_prompt(p: *KiranPersonality, al, err: *KiranError): Result

# Lets levels say who somebody is from now on, so it comes before any level is spawned; and gives a world without
# KiranEvents some. `Err` without memory.
fn kiran_behavior_start(w: *KiranWorld, err: *KiranError): Result
```

## cognition

How somebody thinks: how full their head is, how well they listen, how much weighs on them, and how
fast they learn; and three laws of psychology for how long it takes them to decide, how hard something is to hit, and
how much they still know of what they have learnt. kiran only keeps the numbers: a game sets them and goes by them.

There is much more of it in bodh, which a game lists itself.

bodh has these three laws as well, since 2.1.1 within 1 ulp too. kiran needs nothing else of it, so they are worked
out here, by the arithmetic that is there.

```cyrius
# How somebody thinks: how full their memory is, how well they pay attention and how much stress they have, each from 0
# to 1, how fast they learn, with 1 for the usual, and whether they think at all.
struct KiranCognition { memory_load: f32; attention: f32; stress: f32; learning_rate: f32; active: bool; }

# Somebody who is rested and pays attention.
fn kiran_cognition_init(c: *KiranCognition): i64

# How long it takes to choose among so many things that are alike, by Hick's law: `b` for each time that there are twice
# as many, some 0.155 seconds with people. NaN for less than one, or a `b` that is no number.
fn kiran_decision_time(choices, b: f64): f64

# How hard something is to hit that is `distance` away and `width` wide, both in the same unit, by Fitts' law: in bits,
# each of which takes people some 0.1 seconds. It is below 0 for what is nearer than half of its width. NaN when one of
# them isn't above 0.
fn kiran_movement_time(distance: f64, width: f64): f64

# How much is still known of something after a time, from 1 for all of it to 0, by Ebbinghaus' curve: e^(-time /
# stability), both in the same unit, such as hours. NaN for a time below 0, or a stability that isn't above 0.
fn kiran_retention(time: f64, stability: f64): f64
```
