# 031 — The loop of a game

**Status**: Accepted (the maintainer, 2027-01-01)
**Date**: 2027-01-01

## Context

Clock, input, systems, events and physics were there, and each game tied them together by itself. A scheduler ran all four stages once in a frame, and physics caught up with the time inside of one. So the rules of a game ran as often as its pictures were drawn, and a game went differently on another screen. joshua runs games without a screen, and salai has to run one in its own window, pause it and stop it.

## Decision

`kiran_game_start` gives a world its loop, a resource. Two calls play it: `kiran_game_frame` with the time that has passed, and `kiran_game_play` with a number of steps.

- **Steps and pictures are two things.** The stages for input, physics and game logic run in each step, which are all alike, and that for rendering once for each picture. Everything that decides about a game happens in steps.
- **Input is handed over** by `kiran_game_input`, from a window of kiran's, one of somebody else's, or a file. What is new is so once for the steps and once for the pictures, so the loop keeps two states of it.
- **Events stay until the end of the frame after the one in which they came**, where only frames with steps count. Each system that reads them keeps its own place (`KiranReader`), so that several can hear of the same collision. `kiran_drain` still takes them away.
- **Other programs drive it**: pause, steps one by one, stop. A system has the same calls.
- **Parts of kiran go along** (`kiran_game_along`), before the systems of a step, after them, or before a picture, as the core knows nothing of bodies. `kiran_bodies_play` is the first.
- **The program has the loop too** (the maintainer: "Two programs"). `kiran run` plays a level without a window and tells what came of it, and `kiran show` lists what `run` did before. A second program is to play in a window, as whoever checks levels on a server needs no library for graphics.
- **One failure doesn't stop a frame.** All systems run, and the first failure is what the call returns.

## Consequences

- **Positive** — the same game, to the last bit, with any pictures, in a window or without one.
- **Negative** — a rule that is to run in every picture belongs into the stage for rendering, and may not decide anything there. What a player does counts in the next step, up to a 60th of a second later.
- **Neutral** — `kiran_scheduler_run` still runs all four stages, for loops of one's own. An event that is drained in such a loop lives as before.

## Alternatives considered

- **A call for each stage, tied together by the game.** That is what there was.
- **A callback for the window.** The loop would have to know windows. So whoever has one calls the loop.
- **Everything once in a frame, with the time that has passed.** Simple, and each machine plays another game.
- **Events that go at the end of their frame.** A system that runs early would never hear of those that come late.
