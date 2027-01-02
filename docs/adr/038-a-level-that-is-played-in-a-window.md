# 038 — A level that is played in a window

**Status**: Accepted (that cylander makes the window, that there is a second program, and what another window and Escape do: the maintainer, 2027-01-01; the rest follows from that)
**Date**: 2027-01-01

## Context

The loop, the sound and the picture were there, and nothing brought a real keyboard and a real mouse to them. `kiran run` plays a level without a window, and `kiran-show` opens one in which nothing can be pressed. Whoever wrote a game had to write the window first.

## Decision

**`kiran-window` is what happens in a window, without the window.** A `KiranWindow` takes cylander's events over into the game, and says what the window is to do. So all of it can be tried without a desktop, and a program with a window of its own, as salai has, doesn't need it.

- **Keys** go by their place on the keyboard, and a repeat of a held key is none.
- **The mouse is held** when the game wants it, and then the game gets the way that it goes, not limited by any edge. Escape gives it back, and a click into the picture takes it again. That click isn't the game's. `player` turns only while it is held.
- **Another window in front** lets go of all that is held, as no window hears of that any more, and pauses the game. It goes on when somebody is back. With `pauses` of 0 it doesn't wait, which a game over the network needs.
- **F11** fills the screen, and back.
- **A desktop that can't hold the mouse** leaves it free, and the game gets where the pointer is.

**`kiran-play` is a program of its own**, like `kiran-show`: both draw on a graphics card, and that needs C's library and mabda's starter. It has physics in three dimensions, sound from files, weather and machines, rooms, a loudspeaker, models, lights and filters. Words that nothing comes of are named. A level with a `player` and without a camera gets one that follows them.

- **`--steps N --picture FILE.png`** plays without a window and draws once. A gate plays `docs/examples/yard.toml` that way, and a script that shares nothing with kiran works out where everybody has to be on the picture.

## Consequences

- **Positive** — a level is played by one command, and a game in Cyrius takes over some 200 lines of that.
- **Negative** — on Wayland and x86_64 only, as cylander's windows for a graphics card are. The bundle compiles on Linux alone, as setu does, and the gates say so by name.
- **Negative** — no window was opened by the gates: where they run there is no desktop.
- **Negative** — three dependencies more: cylander, and the two that it stands on. Only the feature `window` needs them.
- **Neutral** — scripts, voices, films and the sciences aren't in `kiran-play`. Whether they fit beside the rest wasn't tried; they come when a level wants them.

## Alternatives considered

- **All in `kiran`.** The one program would need a graphics card and C's library, and couldn't run on a server.
- **mabda's small window client**, which `kiran-show` has. It knows no keys and no mouse.
- **A window that goes on when another is in front.** Nobody steers the figure then.
