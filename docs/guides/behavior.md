# Feelings, drives and the time of the world

How figures feel and what animals want. The decision behind it is [ADR 026](../adr/026-feelings-and-drives.md).

## What to list

`cyrius deps --features behavior` brings the libraries. Behind the core:

| For | Bundles, in this order |
|---|---|
| who somebody is, how they feel and think | `bhava-f64`, `kiran-behavior` |
| moods in questions to a language model | besides, `hoosh-client`, `kiran-ai`, `kiran-ai-behavior` |
| animals | `jantu`, `kiran-creatures` |
| a brain | `mastishk`, `kiran-brain` |

`tests/consumer_behavior.cyr` is a program with all of them.

## In a level

```toml
[[entities]]
name = "Tilda"
character = { about = "You are Tilda, who guards the gate. Answer in one or two short sentences." }
personality = { patience = "low", warmth = "high" }

[[entities]]
name = "Deer"
creature = { hunger = 0.4, afraid_of = "wolf", notices = 20 }

[[entities]]
name = "Grey one"
tags = ["wolf"]
```

| Word | What it may say |
|---|---|
| `personality` | 15 traits, each `lowest`, `low`, `balanced`, `high` or `highest`: `formality`, `humor`, `verbosity`, `directness`, `warmth`, `empathy`, `patience`, `confidence`, `creativity`, `risk_tolerance`, `curiosity`, `skepticism`, `autonomy`, `pedagogy`, `precision`. Six feelings from -1 to 1: `joy`, `arousal`, `dominance`, `trust`, `interest`, `frustration`. `half_life`, after how many seconds a feeling is half as strong (300), with 0 for never |
| `creature` | Nine drives from 0 to 1: `hunger`, `thirst`, `fear`, `aggression`, `reproduction`, `nurturing`, `curiosity`, `social`, `tiredness`. `hungry_after` (8), `thirsty_after` (6) and `tired_after` (16), in hours of the world, with 0 for never. `afraid_of`, a tag, and `notices`, in metres (20). `rank` among its kind (0.5), and `asleep` |
| `character` | `about`, who a figure is that a language model speaks for, which has to be there. `model`, `most` tokens in an answer, and `aloud` (true) |

All of it can be left out but for `about`. Prefabs can have it. A saved level has what is true by then.

## In the game

```cyrius
kiran_behavior_start(world, &err)?;                        # these before any level is spawned
kiran_creatures_start(world, &err)?;
kiran_ask_start(world, _kiran_as<KiranDaimonConfig>(0), &err)?;
kiran_answers_feel(world);                                 # moods go along with questions

kiran_world_set_speed(world, 60.0, &err)?;                 # a day of the world in 24 minutes

# once in a frame
kiran_moods_step(world, dt);
kiran_creatures_step(world, dt, &err)?;
```

## Feelings

- **Something happens to somebody**: publish a `KiranMoodStimulus { guard, BHV_EMOTION_FRUSTRATION, 0.3 }`. The next `kiran_moods_step` lets it get to them.
- **How they feel**: `kiran_personality_state(p)` is one of bhava's twelve moods, for a face or a tone of voice; `kiran_personality_feels(p, BHV_EMOTION_JOY)` is one feeling.
- **What a language model would be told**: `kiran_personality_prompt(p, arena, &err)`.
- **Everybody calms down at once**, as in 1.1.0: `kiran_moods_decay(world, 0.5)` takes half of each feeling.

## Animals

```cyrius
var many = kiran_drain<KiranDriveChanged>(events);
for (var i = 0; i < many; i += 1) {
    var c: *KiranDriveChanged = kiran_drained<KiranDriveChanged>(events, i);
    match c.now {
        KIRAN_FEAR => { run(c.entity); }
        KIRAN_HUNGER => { graze(c.entity); }
        KIRAN_TIREDNESS => { lie_down(c.entity); }
        _ => { stroll(c.entity); }
    }
}
```

- **When it has eaten**: `kiran_creature_ease(deer, KIRAN_HUNGER, 0.5)`, a little with each bite or all at once.
- **When it lies down**: `deer.asleep = true`, until it isn't tired any more or something wakes it.
- **A bang**: `kiran_creature_stir(deer, KIRAN_FEAR, 0.8)`.
- **Hunger, thirst, tiredness and fear come by themselves.** The other five are the game's: anger when a rival comes, curiosity when there is something new.
- **How much each drive counts** is in `weights`: a wolf with little fear has `wolf.weights[KIRAN_FEAR] = 0.5`.
- **Who fears whom from where**: whoever has the tag, also those that hang on somebody. Nobody fears themselves.

## The time of the world

At first a second of the game is one of the world. `kiran_world_set_speed(world, 0.0, &err)` lets it stand still, and `kiran_world_time_pass(world, dt, &err)`, once in a frame, counts it for `kiran_world_time`. Heat, wings, blows, feelings and fear go by the game's own seconds, whatever this says.

## How somebody thinks

```cyrius
kiran_decision_time(8, 0.155);                             # seconds to choose one of eight: 0.465
kiran_movement_time(2.0, 0.1);                             # bits to hit 10 cm at 2 m: 5.3, some 0.1 s each
kiran_retention(24.0, 48.0);                               # what is left after a day of what lasts two: 0.61
```

`KiranCognition` has numbers for how full somebody's head is, how well they listen, how stressed they are and how fast they learn. A game sets them and goes by them.
