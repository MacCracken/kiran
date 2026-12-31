# 016 — kiran makes the finished sound

**Status**: Accepted (the maintainer decided on what it does, 2026-12-30)
**Date**: 2026-12-30

## Context

1.1.0 has components that say what makes a sound: a `SoundSource` with a file, an `EnvironmentSound` such as rain, a `MechanicalSound` such as an engine. None of them is ever heard. `AudioEngine` holds dhvani's clock and graph, and `advance` lets a block's time go by. Reading files, making rain, mixing and bringing it to a loudspeaker is left to each game.

All the parts are there: shravan reads files, garjan makes weather and ghurni machines, dhvani mixes.

## Decision

**kiran makes the finished sound** (the maintainer): `kiran_audio_render(world, out, frames, err)` fills `out` with left and right, as many frames as one asks for. It is the same to the last bit however many that are at a time. Bringing it to a loudspeaker comes with the game loop, in 2.1.0. Until then the game does that, or keeps it as a WAV file with `kiran_audio_save`.

- **Four bundles**, so that a game carries only what it uses: `kiran-audio` (sounds that the game hands in, and the mixing), `kiran-audio-files` (sounds from files), `kiran-audio-made` (weather and machines), `kiran-audio-bodies` (collisions that are heard).
- **Sounds of a scene that loop play from the start** (the maintainer). All others wait until the game or a trigger plays them.
- **How loud**: a straight line down to `max_distance`, as in 1.1.0 (the maintainer). A natural one, by which a sound gets half as loud at twice the distance, is on the [roadmap](../development/roadmap.md) as a choice for each sound.
- **Left and right go by the direction** (the maintainer), and not by how many metres to the side something is (C88). With `s` for how far it is to the right, from -1 to 1, the two sides are `√((1 - s) / 2)` and `√((1 + s) / 2)`. Together they have as much power wherever the sound is, and it goes evenly from one side to the other as it goes around. Nearer than a metre `s` is in metres, so that a sound comes to the middle and doesn't jump when somebody walks past it.
- **Who hears** is the entity named by `kiran_audio_set_listener`, or the first with a `KiranAudioListener`. A camera hears from where it is and looks along its view; anybody else from their `KiranTransform` in the world. Without a listener, or without a place, a sound is the same on both sides.
- **`of`** says what a sound is of (the maintainer): `"kind": "Footstep", "of": "Snow"`. Without it, it is the first of the list, and what 1.1.0 wrote can still be read.
- **A sound that is made gets stronger in four steps** and is only louder in between: a drizzle has other drops than a cloudburst, and garjan takes the strength when a sound is made. Going from one to the next takes a block. Thunder, blows and splashes are heard once, and `active` goes off. Thunder comes as late as its distance says, 100 m at full strength.
- **Nothing clicks**: whatever changes goes over within a block, and what is stopped, or whose entity goes, gets silent in one.
- **Nothing is louder than can be.** What comes to more than full scale is pressed down by dhvani's limiter. Anything below that is as it went in, to the last bit.

### In blocks

Sound is made in blocks of 1,024 frames, 21 ms at 48,000 in a second. What a game changes is heard from the next block on. `kiran_audio_set_buffer_size` makes them shorter or longer, from 16 frames to 65,536.

### Exact

Where a sound is in its file is added up without any error ([ADR 008](008-exact-running-sums.md)), so a loop is in time after hours at any speed. At speed 1 a sample is what is in the file, and at others it lies on a curve through the four around it. The loudness on both sides is worked out in triple-double numbers and is within 1 ulp of the exact one, wherever a sound is.

### Memory

garjan only knows `alloc()`, which gives nothing back. Each sound that is made gets memory of its own for that, which is given back when it ends (L33). shravan, ghurni and dhvani take the memory that they are given, since 2.12.8, 2.8.2 and 2.12.8.

## Consequences

- **Positive** — A game says what makes a sound, and has it.
- **Positive** — 32 sounds in the world take 0.9 ms for a block that lasts 21, on one core, and rain 0.14 ms.
- **Negative** — A sound is read whole and stays in memory: a minute in stereo takes 23 MB at 48,000 frames a second. Long music is better handed in by the game in pieces until sounds can be read while they play.
- **Negative** — A sound is read when it is first heard, and that frame waits for it. `kiran_audio_load` reads it before.
- **Negative** — An `.ogg` file is read when it has Opus in it, and not with Vorbis, which is more common (L37): then the error says so. WAV, FLAC, AIFF, MP3, AAC and M4A files are read on every target.
- **Negative** — A sound with more than two channels becomes their mean.
- **Negative** — In front and behind sound the same, and so do above and below: two loudspeakers can't tell them apart. Walls, rooms and doors are in [ADR 017](017-rooms-that-are-heard.md).
- **Negative** — Weather and machines take 16,000 frames in a second or more. `kiran_audio_make_sounds` says so.
- **Negative** — For now a game with sound is built without `dce = true` on x86_64, or cyrius refuses it (L34). It is up to 5 MB larger then.
- **Negative** — What the sound of weather, a step or a blow needs is lost memory once the game has started a thread, and 96 bytes each time in any case (L33). Speech loses 0.4 MB for each sentence then, and an animal 8 kB for each call. Machines, files and films lose nothing.
- **Positive** — A sound is the same to the last bit on every target, whether it is made or comes from a file (since garjan 2.9.1; before, 5 of 47 differed on ARM in the last digit of an f64).

## Alternatives considered

- **As in 1.1.0**: only marks, and each game makes its sound. Every game would write the same.
- **A loudspeaker now**, by vani, which has Linux only. The maintainer has it in 2.1.0, with the loop that has to call it.
- **Left and right by 45° · (1 + s)**, the usual law of sines and cosines, taken with `s` itself. It has as much power, but goes unevenly as a sound goes around: at 37° to the right it is as far over as it should be at 54°.
- **dhvani's own spatial bridge.** It belongs to goonj's rooms, and comes with phase 7.2.
