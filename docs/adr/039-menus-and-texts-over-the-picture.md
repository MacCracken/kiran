# 039 — Menus, and texts over the picture

**Status**: Accepted (that dhancha makes the widgets, that a level says them as entities, what a button does without a program, and that Escape opens the menu: the maintainer, 2027-01-02; the rest follows from that)
**Date**: 2027-01-02

## Context

A game could draw a world and had nothing to say beside it: Ebbpost wrote how many letters are left into the title of its window. soorat has panels and letters of one width, and no input for them. dhancha has buttons, sliders, ticks, layout, focus and scalable letters, for programs of AGNOS's desktop, and draws into a picture of its own.

## Decision

**A level says them as entities.** `text` is over the picture, `menu` is a menu, and what hangs on one is a `button`, a `slider`, a `tick` or a `text`. So an editor shows and moves them in the tree that it has, and a game finds each by its name.

- **What a text says** can have values in `{}`, which the game sets (`kiran_value_set`, `kiran_value_say`). A slider and a tick set such values. A name that there isn't stays as it is, so that a mistake is seen.
- **Without a program behind it** a button goes on, begins the level again, quits, opens another menu or goes to another level. All else is told by a `KiranPressed`. The value `volume` is how loud everything is, in percent.
- **While a menu is open the game waits.** The loop makes pictures in a pause and no steps, so menus live in the pictures, and a game goes the same way whether somebody has opened one or not. Only the key that opens a menu is seen by a step.
- **Sizes are for a picture of 720 lines**, and grow with it.
- **The core knows all that is no picture** (`values.cyr`, `menus.cyr`): what is open, what a button does, what a value is. `kiran-menus` has the widgets and the letters.

**dhancha makes the widgets, and the letters over the picture are kiran's own** (`letters.cyr`), as dhancha draws letters on a solid ground alone. Both take the outlines of rekha and fill them with sadish. Each text and the menu is a picture on the shelf that is drawn again when something on it changes, and only then.

**A note beside a text.** In TOML the note of an entity was `text = "..."`. In quotes it still is; as a table it is the text over the picture. An entity that has both has its note under `note`.

**`scripts/lean.py` blanks the comments** before a program for the graphics card is compiled: four tenths of `kiran-play` were comments, and with menus and a font it would have been too large. The program is the same to the byte.

## Consequences

- **Positive** — a level has menus that work in `kiran-play` without a line of code.
- **Positive** — it costs 4 µs in a frame while nothing changes, 0.14 ms for a text that is another one, and 1.3 ms for a menu of 460 by 430 in which something moves (a Ryzen 7 5800H at a load of 5).
- **Negative** — menus are for Linux and AGNOS only, as dhancha brings setu along, which doesn't compile for Windows. dhancha's widgets by themselves do, to the same pixels, and it is asked for a bundle of them (L77).
- **Negative** — a menu has corners, one color as its ground, and no pictures in its buttons.
- **Negative** — five dependencies more, for the feature `menus` alone, and 1.7 MB of source for the letters of a font when a game brings them along that way. It can read a file instead.
- **Neutral** — letters go from left to right, one for each character. Scripts that join their letters need more.

## Alternatives considered

- **Widgets of kiran's own.** Round corners and pictures at once, and a second library for what dhancha has.
- **The whole menu as one list** in a level: shorter, and an editor would need something of its own for it.
- **Each letter as a picture of its own** on the card: nothing is drawn by the processor then. It would save 0.1 ms for a text that changes, and needs parts of a picture, which the renderer's pictures don't have.
