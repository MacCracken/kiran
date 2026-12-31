# 026 — Moods that go along, and animals that follow their drives

**Status**: Accepted (the maintainer decided on what it does, 2026-12-30)
**Date**: 2026-12-30

## Context

1.1.0 has four components in its `personality`: who somebody is and how they feel, on bhava; how they think, on bodh; a brain, on mastishk; and an animal with one instinct, on jantu. A mood changes by events and fades when the game says so. It can be put into words for a language model, and nothing does it. Nothing makes an animal hungry or afraid.

## Decision

**Two things go by themselves** (the maintainer). None of this moves anybody: it says how somebody feels or what they want, and the game acts on it.

- **Moods go along with questions** (`kiran-behavior`, `kiran-ai-behavior`). After `kiran_answers_feel(world)` a language model is told with each question how the figure is and how it feels just then, behind what its `character` says.
- **Animals follow their drives** (`kiran-creatures`). Hunger, thirst and tiredness grow, fear comes with whoever comes near and goes again, and an event tells when an animal wants something else most.
- **The brain's day stays the game's** (`kiran-brain`): kiran keeps a brain with its entity, and the game lets time go by for it.
- **A level has a word for each** (the maintainer): `personality`, `creature`, and `character` for who is asked (phase 9.3). A saved level has what is true by then.
- **The world has one speed of time** (the maintainer), which a game sets, changes or stops: `kiran_world_set_speed`. Needs go by it, and with the next phases plants, planets, germs and decay. Feelings and fear go by the game's own seconds.

### How somebody feels

- **A mood gets its right name** (C107, the maintainer). 1.1.0 names the strongest feeling and drops whether it is there or missing, so somebody very sad is told as "Joy (intensity: 0.80)". kiran says which of bhava's twelve moods it is, and bhava's sentence on how somebody in it talks.
- **Feelings are f64s**, by bhava's bundle for that. In f32 a mood drifts from frame to frame (C69, C70).
- **They go by themselves**, half in five minutes, as bhava has it for its own emotional state, or in as long as `half_life` says. What comes of it is the same for any number of frames a second. 1.1.0's calls that take a part of all feelings are there as well.

### How somebody thinks

Three laws of psychology for a game to ask: how long it takes to choose (Hick), how hard something is to hit (Fitts), how much is still known (Ebbinghaus). bodh has them too, but up to hundreds of ulps off, so kiran works them out itself (L66), and doesn't need bodh. A game that wants more of it lists bodh.

### What an animal wants

- **Nine drives instead of one**, those of jantu, with jantu's numbers for how much each counts: fear 2, thirst 1.8, hunger 1.5, curiosity 0.5. The strongest is the one with the largest product. Below 0.2 a drive doesn't count, as jantu has it, so an animal can want nothing.
- **What it wants stays** as long as nothing else is stronger, so that it doesn't waver between two that are alike.
- **Hours say how fast a need grows** (the maintainer): `hungry_after`, `thirsty_after` and `tired_after`, 8, 6 and 16 hours when nothing is said, about as with people. Asleep, tiredness goes twice as fast as it comes. A rule by weight was the other choice; it is wrong for all that live differently, such as a snake.
- **Fear goes by tag and distance** (the maintainer): `afraid_of` names a tag, and whoever has it and is nearer than `notices` metres frightens the animal, from 0 at that distance to 1 beside it. The nearest one counts. It is half after 25 seconds without a threat, so within a minute the animal isn't afraid any more. A bang is `kiran_creature_stir`.
- **Sums have no error**: a day in frames makes an animal as hungry as a day at once, to the last bit.

## Consequences

- **Positive** — A guard who was asked rudely three times answers snappily, and a deer eats, runs and eats again, without code for either.
- **Positive** — A frame for a hundred animals takes 0.17 ms, 0.63 when they look out for a hundred wolves, and 0.015 for the moods of a hundred people. A text for a language model takes 2 µs.
- **Negative** — Walls hide nobody: a deer fears the wolf behind the barn. A game that wants that says it by calls.
- **Negative** — bhava's sentences are written for an assistant ("the person you're helping"). With a `character` that says who speaks, models take them as they are meant.
- **Negative** — No real language model was asked, as there is none on this machine. The text is checked, and not what a model makes of it.

## Alternatives considered

- **1.1.0's text with a sign**, "Joy (intensity: -0.80)". Small models don't know what that means for how somebody talks.
- **Drives by jantu's `dominant_instinct`.** It limits each product to 1, so that somebody very afraid and very tired goes to sleep.
