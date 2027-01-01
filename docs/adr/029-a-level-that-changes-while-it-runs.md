# 029 — A level that changes while it runs

**Status**: Accepted (the maintainer, 2026-12-31)
**Date**: 2026-12-31

## Context

Somebody works at a level and saves its file, while the game runs. 1.1.0 then took all entities of the level out of the world and made them anew from the file: a guard who had gone to the door stood where he had begun, coins that were collected lay there again, and whatever the game remembered of an entity was of nobody. What the game had hung on an entity of the level stayed, without a parent.

## Decision

**Only what the file says differently than before changes in the world.** `KiranSceneReloader` keeps the last version of each file, and compares entry with entry:

- Who is in both stays who they are. Of their place, turn, size, name, light, tags, surface and note each is touched only when the two versions say something else of it, and so are their sound, their body and every other word.
- Who was taken out of the world by the game stays out of it, until their own entry changes. Who is new below somebody like that waits as well.
- Who isn't in the file any more goes, **with all that hangs on them**, also what the game has hung there. What is in the file itself, and was only hung there by the game, goes back to where the file has it.

A level begins anew with another `kiran_scene_reloader_load` of the same file.

The same holds for what hangs on somebody who goes with `kiran_scene_update`. Apart from that it stays as it was: it has no earlier version to compare with, so the scene says where somebody is.

## Consequences

- **Positive** — one can change a lamp and see it, without losing what has happened in the game. And nothing is left of what was there before.
- **Negative** — a game that wants to keep something has to take it off before whom it hangs on goes. The last version of each file stays in memory, usually some kilobytes.
- **Neutral** — somebody whom the game has moved doesn't come back to where the file has them until the file says another place. Whoever wants that loads the level anew.

## Alternatives considered

- **The file compared with the world.** All that a game has changed would count as a difference: guards would jump back and collected coins come again with each save.
- **Everybody stays, but at the place that the file says**, as `kiran_scene_update` does. It keeps what somebody remembers, and still sets all of them back.
- **All anew, as in 1.1.0.** That is what loading once more is for.
- **What the game has hung on somebody stays**, without a parent: it floats where it was, and piles up with each save.
