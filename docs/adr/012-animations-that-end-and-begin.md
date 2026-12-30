# 012 — An animation that plays once ends, and the next one begins with its blend

**Status**: Accepted (the maintainer, 2026-12-29)
**Date**: 2026-12-29

## Context

`AnimState` of 1.1.0 says which animation plays and goes over from one into the next. Two things in it surprise a game:

- `AnimNode::once` marks an animation that is to play once. Nothing reads the mark, so it plays for ever. ayatsuri found this and asked for a decision (its R7).
- While one animation goes over into another, the new one stands still. It begins when the blend is over, and nobody is told at which second it is until then. A figure that goes from standing to walking slides on the first pose of the walk.

Neither is a matter of digits, so the maintainer was asked about each.

## Decision

**An animation that plays once stops at its end and stays in its last pose.** The game says how many seconds it has, `kiran_anim_add_once(a, "stroke", clip, 0.8, err)`, because kiran's core only knows a clip by its number. `kiran_anim_is_over` says when it is there. Backwards it begins at its end and is over at its beginning. For a length of 0, which is for not known, its time goes on as in 1.1.0.

**The next animation begins when its blend begins**, and is that far when the blend is over. `KiranAnimPlayback` says at which second each of the two is, and whether either is not to begin again.

## Consequences

- **Positive** — A game no longer watches the time of a stroke or a door itself.
- **Positive** — ayatsuri does both in this way, so nothing changes once more when kiran mixes through it.
- **Negative** — Every animation begins earlier than in 1.1.0, by the length of its blend. A game that has set its times by that sets them anew.
- **Negative** — A length that is written into a game can be another one than the clip has. What draws knows the clip, and may stop at its end by the mark alone.
- **Neutral** — JSON of 1.1.0 is read as it is. A blend that it was written in the middle of goes on as if the new animation had run since the blend began.

## Alternatives considered

- **As in 1.1.0**, for both: each game works around it.
- **The length from the clip.** Clips are soorat's, and the core draws nothing. Phase 8.1 can fill it in.
- **A transition that begins by itself at the end of an animation.** Nobody has asked for it, and it is one line in a game.
