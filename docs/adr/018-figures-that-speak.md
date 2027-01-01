# 018 — Figures speak and animals call

**Status**: Accepted (the maintainer decided on what it does, 2026-12-30)
**Date**: 2026-12-30. Changed on 2026-12-31, when svara 3.15.1 and prani 2.4.1 could do some of what kiran had done itself

## Context

1.1.0 has voices for figures and for animals as components, and requests for them as events: who is to say what. `process_speech_requests` marks a figure as `speaking` and hands the texts to the game. Nothing speaks, and nothing ever takes the mark back. The libraries that could are only re-exported: shabda, which finds how a text is spoken, svara, which has a throat and a mouth, and prani, which has those of animals.

Since [ADR 016](016-sound-that-is-finished.md) kiran makes the finished sound, so it can let them be heard.

## Decision

**After `kiran_voices_start(world, err)` they are heard** (the maintainer): `kiran_speak(world, entity, text, err)` and `kiran_vocalize(world, entity, "howl", err)`. It comes from where the entity is, on the bus for dialogue or for effects, and goes through walls and doors like every other sound ([ADR 017](017-rooms-that-are-heard.md)). The mark goes off when all is said.

**One after the other** (the maintainer). What comes while somebody still speaks waits. `speaking = false` cuts them off, with a fade of one block, and forgets what waited; what is given in the same frame after that is said at once. `kiran_voice_text` tells what is being said, for subtitles. Better interruptions are on the [roadmap](../development/roadmap.md).

**A name is a voice** (the maintainer). `of` says who speaks: `male`, `female` or `child`. The name varies that voice a little, always in the same way: up to two semitones higher or lower, a head and a throat up to 5 % larger or smaller, and some breath. `male`, `female`, `child` and `default` are the plain ones. A voice of the game's own under a name (`kiran_voices_profile`) goes before all of that.

**A level can say it** (the maintainer), in both formats:

```toml
[[entities]]
name = "Guard"
position = [4, 0, 0]
voice = { profile = "guard", of = "female", rate = 1.1, pitch = -2 }

[[entities]]
name = "Wolf"
position = [0, 0, 30]
voice = { species = "wolf", arousal = 0.5, max_distance = 200 }
```

Whoever has no `position` is a narrator, who is heard everywhere. What somebody says comes from the game.

### Animals

- A species is one of prani's thirteen (`wolf`, `dog`, `cat`, `lion`, `songbird`, `crow`, `raptor`, `snake`, `crocodilian`, `cricket`, `bee`, `dragon`, `fantasy`), one of its eleven single animals, such as `wolf pup`, or `bird`, which 1.1.0's documents name.
- 1.1.0 calls what one is asked for its *intent*, and gives "alarm" and "howl" as examples. Both work: a call (`howl`, `bark`, `growl`, ...), or what it is about (`alarm`, `territorial`, `mating`, `distress`, `idle`, `threat`, `social`). For the second there is a table of what each species does then: a cat purrs when it has nothing to do, and hisses as a threat.
- No two of a kind sound the same: each entity is up to a semitone higher or lower than its kind, and each call up to a third of one, both always in the same way.
- A calm one (`arousal` 0) calls as prani's own voices do, and an agitated one as loud as it can. A tired one is lower and quieter. The game sets both, as in 1.1.0.

### How it is worked out

- **Piece by piece.** A sentence of 3.4 seconds takes 28 ms, and so does a howl of three, while a frame has 16 for everything. So each sound of a sentence, and each 5 ms of a call, is made when it is about to be heard, with a block in hand. Two voices begin in one block at most.
- **As long as planned.** svara lets neighbouring sounds overlap and takes that time out of the sentence, so that it speaks 376 words a minute. Here each sound is longer by half of the time in which it goes over into its neighbours. That gives 190, and nothing gets lost.
- **As loud as in speech.** Each sound has the power that Harvey Fletcher measured (*Speech and Hearing*, 1929, table X on page 74): 680 for the vowel of *talk*, 16 for an s, 1 for the th of *thin*. svara's own s is 20 dB louder than most of its vowels.
- **A throat that goes on.** Up to prani 2.4.0 it began anew every 20 ms, which buzzed, and clicked where the mouth moves, and its voices were 58 dB apart. So kiran ran prani's parts without a break, and brought every voice to one level. prani does both since 2.4.1, and its stream is the whole call; kiran takes that, 5 ms at a time.
- **Nothing is made of what nobody hears.** Whoever is too far away still takes their time.

The second and the third are stand-ins until svara does it itself (plan §9, L42), which waits for the maintainer.

## Consequences

- **Positive** — A line of dialogue takes one call, and a level says who sounds how.
- **Positive** — No recordings: any text, in six languages (`kiran_voices_language`).
- **Negative** — **It is a machine that speaks**: clear, but even. A question doesn't rise. That is on the roadmap.
- **Negative** — Eight people who say the same sentence at the same moment take 6 ms in their longest block, and 3 on average. It was 15 to 30 up to svara 3.15.0, as a vowel that glides, as in *gate*, took 7 ms at once.
- **Negative** — The words of English take 7 MB and 8 ms, once for a program. (Since shabda 3.6.0 they stay packed, and a start takes 0.25 ms.)
- **Negative** — A game that calls `kiran_process_speech_requests` to speak the texts itself doesn't call `kiran_voices_start`.
- **Neutral** — A text has 4,096 bytes at most, some three minutes, because shabda needs up to 3.2 KB for each of them.

## Alternatives considered

- **Recordings.** They sound better, and are there already: a `KiranSoundSource`. For a text that nobody knew beforehand there are none.
- **The whole sentence at once**, with svara's and prani's own functions. Each would cost the game two frames.
- **In a thread.** The libraries ask `alloc()`, which can't be led elsewhere any more once a thread was started, so that every sentence would stay in memory (L33).
- **prani's stream**, as it was in 2.4.0. It left out how the mouth moves, the second tones, the trill, and how a call swells and fades.
- **A new text interrupts.** Of three sentences that are sent at once only the last would be heard.
