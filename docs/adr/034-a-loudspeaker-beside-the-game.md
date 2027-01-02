# 034 — A loudspeaker beside the game

**Status**: Accepted (that it is vani, and what happens without a card: the maintainer, 2027-01-01; the rest follows from that)
**Date**: 2027-01-01

## Context

kiran makes the finished sound ([ADR 016](016-sound-that-is-finished.md)), and every game had to bring it to a loudspeaker by itself. A card takes sound by its own clock, and a game goes by steps ([ADR 031](031-the-loop-of-a-game.md)). Making sound changes the world, too: `playing` goes off when a sound is over, and a rule may wait for that.

## Decision

**The steps make the sound, and a thread brings it to the card.**

- **`kiran_audio_play`** lets each step make as much sound as it lasts, 800 frames of 48,000, and hands it to whoever wants it, or to nobody. So a game goes the same way to the last bit with a loudspeaker, without one, and without a window. In a pause there is no step and no sound.
- **`kiran_loudspeaker_start`** takes the sound card by vani and feeds it in a thread. Between the two is a line that holds 40 ms (`kiran_loudspeaker_set_delay`); the card has about 30 more.
- **Nothing clicks.** When the line runs empty the sound fades out within 10 ms, and comes back the same way. When there is too much in it after a long frame it goes over to what is newest.
- **The card sets the pace.** Its clock and the computer's are never quite the same, so after some minutes the line would be empty or full. The loop's steps come up to half a percent earlier or later (`kiran_game_pace`), and the sound stays as it was made, to the last bit.
- **Without a card the game goes on in silence and says why** (the maintainer): `another program has the sound card`, `this user may not use the sound card`, `the sound card is muted`, `there is no sound card`. It is asked for again every second, also after it was pulled out.
- **Which output**: the first that can be heard. A jack with something in it comes first, then a screen that says it takes sound, then a jack where the card sees nothing. None that is muted is taken, and when there is nothing else the reason is `the sound card is muted`. kiran never lifts a mute, as that is the player's. One that is taken is no reason for the next, which may be a screen without loudspeakers. `kiran_loudspeaker_start_on` names one, and takes it as it is. (At first it was the first card that isn't a plug for a screen. On the first machine where somebody listened, that was a muted jack beside a screen with loudspeakers.)
- **A card is four functions** (`KiranLoudspeakerCard`), so that whoever has another way to a loudspeaker uses the same line. The tests have a made-up one.

## Consequences

- **Positive** — a game is heard by one call.
- **Negative** — a key is heard after about 90 ms: up to 17 until its step, 40 in the line and 30 in the card. Less delay is possible, and then a frame that takes longer leaves a gap.
- **Negative** — ALSA gives a card to one program at a time. Beside a browser that plays, the game is silent, until sound goes through PipeWire as well (row 80 of [state.md](../development/state.md)).
- **Negative** — Linux only. Elsewhere the game goes on in silence and says that.
- **Neutral** — music stops in a pause, too.

## Alternatives considered

- **The card asks for sound, and it is made then.** The usual way, with the least delay. But when a sound ends would depend on the card, and the game would go another way without one.
- **Stretching the sound** in place of the steps, when the clocks differ. Then no sample is what the game has made.
- **Feeding the card from the loop**, without a thread. Each long frame would be a gap with a click, and vani's calls wait until the card has room.
