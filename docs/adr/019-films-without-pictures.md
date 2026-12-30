# 019 — Films go on and are heard, before there are pictures

**Status**: Accepted (the maintainer decided on what it does, 2026-12-30)
**Date**: 2026-12-30

## Context

1.1.0 has a component for a film: which file, how loud, whether it begins again, and whether it is playing. No system plays it. A game that sets it to `Playing` finds it `Playing` forever, at second 0.

The pictures need tarang, which isn't ported. The sound doesn't: shravan reads AAC and ALAC out of MP4 and QuickTime files, which is what most films have.

## Decision

**After `kiran_media_start(world, err)` its time moves on, it ends or loops, and its sound track is heard from where the screen is. The pictures wait for tarang** (the maintainer).

```
var intro: KiranMediaSource;
if (kiran_media_init(&intro, str_from("cutscenes/intro.mp4")) == 0) { return 1; }
kiran_media_play(&intro);
kiran_set(world, screen, &intro, &err)?;
```

- **The state is what the game sets, and what the film says**: `KIRAN_MEDIA_PLAYING`, `KIRAN_MEDIA_PAUSED`, `KIRAN_MEDIA_IDLE`; at its end `KIRAN_MEDIA_FINISHED`, and `KIRAN_MEDIA_ERROR` for a file that can't be played, with the reason in the log.
- **The sound is the clock.** `position_secs` goes on with what `kiran_audio_render` makes, by a block at a time. So whoever draws the pictures one day draws the one for that second, and both stay together. A game that writes another number there lets the film go on from it.
- **From where the screen is**, up to 50 m, through walls and doors like every other sound. `kiran_media_flat` is for a cutscene: in stereo, the same everywhere. A screen that comes nearer isn't heard higher, as its pictures wouldn't be faster.
- **Any sound file** can be played like a film, with a length and a position.

### How it is worked out

- **Packet by packet.** Decoding a film whole takes 8 ms for each second of it, all at once, and 0.8 MB. So only its table is read, and then each packet, some 20 ms of sound, when it is about to be heard. The pictures between them stay on the disk. A film takes some 150 KB, and 2.7 MB more for each hour of sound.
- **The same samples.** What is heard is what shravan makes of the whole film, to the last bit, however long the blocks are, and whether it was heard before or not. For another rate it is what dhvani makes of the whole.
- **What an encoder has put in front isn't heard**, and sound that begins later than the pictures does so here.
- **Noise is the same each time.** AAC can say of a band only how loud its noise is. kiran draws it by the number of the packet, so that a film has the same bits each time.

## Consequences

- **Positive** — Games can use films for their course now: what happens at the end of one, at second 12, or when the player skips it.
- **Positive** — A film costs 0.28 ms for a block of 21 ms, and 0.05 when nobody hears it. The block in which it begins takes 0.8, however long the film is.
- **Negative** — A film whose sound has 44,100 frames a second costs 1.7 ms for a block, and 7 once for the one in which it begins or is put elsewhere: dhvani works out its filter then, and its weights anew for each frame. It is filed there. An engine and films that have the same rate, such as 48,000, don't need it.
- **Negative** — A film with Opus or MP3 for its sound, or with none, goes on in silence. A `.webm` can't be played at all.
- **Negative** — A film that is sent in fragments (as for streaming) isn't read.
- **Negative** — kiran uses private names of shravan for this. Each version of shravan has to be looked at for them ([plan](../development/kiran-port-plan.md), §9, L47).
