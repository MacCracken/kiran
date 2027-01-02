# 035 — Files that are read beside the game

**Status**: Accepted (what becomes of a sound that comes late: the maintainer, 2027-01-01; the rest follows from that)
**Date**: 2027-01-01

## Context

A sound was read when it was first heard ([ADR 016](016-sound-that-is-finished.md)), and a minute of FLAC takes 0.6 s to read and decode. The picture stood still for that long. `kiran_loader_poll` reads a few files in each frame, but in the game's own thread, so a large one holds up its frame as well.

## Decision

**Other threads read files, when a game asks for that**, those of the world's `KiranJobs`.

- **`kiran_audio_read_behind`** does so for sounds. One that isn't there yet when it is to be heard begins as soon as it is, from its beginning (the maintainer). Until then `playing` stays on, and nothing of it is lost.
- **`kiran_audio_ready`** reads all that somebody in the world has, or that is to play when something happens, and waits for it: for a level, before it begins. So only what comes into the world later can be late.
- **`kiran_game_play` waits for each sound.** When one is late depends on the machine, and then so does when it ends. A game without a window is to give the same bits everywhere.
- **`kiran_loader_poll_in`** is `kiran_loader_poll` with threads. Files are done in the order in which they were asked for, also when a later one was quicker.
- **Decoding and bringing it to f32s** is the thread's work. The game only takes the address of what is there.
- **One decoder at a time.** shravan's share what they work with. Who wants one waits for the other, and so does a film whose next packet falls into that. It asks for decoders side by side (L74).

## Consequences

- **Positive** — the longest picture while a minute of FLAC is read for the first time takes 0.19 ms, where it was 637.
- **Negative** — a game with a window isn't the same to the last bit on two machines when a sound comes late and a rule waits for its end. `kiran_audio_ready` before each level rules that out for whoever needs it.
- **Negative** — a film beside a long sound that is being decoded waits for that, as it did before. Its picture stands still meanwhile.
- **Neutral** — without `kiran_audio_read_behind` all is as it was.

## Alternatives considered

- **Joining in where the sound would be by now.** It is in time, but a short one may not be heard at all, and the beginning of each is missing.
- **Always in other threads.** Then a game that says nothing would get sounds that come late, and another thread.
- **Reading a file in pieces, while it plays.** It saves memory for long music, and is on the [roadmap](../development/roadmap.md) for that.
