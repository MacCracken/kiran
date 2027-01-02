# kiran-window.cyr

dist/kiran-window.cyr: what happens in a window of cylander's, for the game that is played in it. It goes behind takhti.cyr, setu.cyr and cylander.cyr, and needs no graphics card.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## window

What happens in a window of cylander's, for the game that is played in it: keys and the mouse go to the
game, and what belongs to the window itself is done here.

```cyrius
var s: KiranWindow;
kiran_window_init(&s, 1);                              # 1: the mouse is held, to look around with
while (kiran_window_pump(&s, world, win, &err)? == 1) {
    if (s.sized == 1) { ... }                          # cyl_width, cyl_height
    kiran_game_frame(world, seconds, &err)?;
    ...                                                # draw
}
```

  - Escape gives the mouse back, and a click into the picture takes it again; that click isn't the game's.
  - Whoever turns to another window pauses the game, and it goes on when they are back (the maintainer, 2027-01-01).
```cyrius
`pauses` of 0 lets it go on, as one over the network has to. What was held is let go in any case.
```

While the mouse is held the game gets the way that it goes, as far as that is, and KiranCursorLocked says so. Else it
gets where the pointer is in the window, in pixels.

```cyrius
# What is known of a window. `holds` is 1 when the game wants the mouse, `held` when it has it, and `again` when it is
# to have it once the keyboard is there. `full` is 1 when the window is to fill the screen. `sized` is 1 when it has
# another size since the last pump, and `closed` once somebody has closed it. `pauses` is 1 when the game stops for
# another window, `waits` when it does so now, and `away` while the keyboard is elsewhere.
#
# `menu` is 1 while a menu is open (menus.cyr): the mouse is free then, and the game has it again afterwards.
#
# The mouse is at `x`, `y`. `keys` has a bit for each key that is down, and `buttons` for each button. `told` is what
# the window was told last: 1 to hold the mouse, and 2 to fill the screen.
struct KiranWindow {
    holds; held; again; full; sized; closed; pauses; waits; away; x: f64; y: f64; keys: i64[4]; buttons; told; menu;
}

# Begins. With `holds` the mouse is held as soon as the keyboard is there.
fn kiran_window_init(s: *KiranWindow, holds): i64

# Lets the game have the mouse from now on, 1, or leaves it to the user, 0. It takes it once the keyboard is there.
fn kiran_window_hold(s: *KiranWindow, w: *KiranWorld, holds, err: *KiranError): Result

# Takes an event of cylander's over into the game. `Ok`, or `Err` without a loop (kiran_game_start) or without memory.
# What there is to do with the window is in `s` then. kiran_window_pump calls it for whoever lets it ask for events.
fn kiran_window_take(s: *KiranWindow, w: *KiranWorld, ev, err: *KiranError): Result

# Takes over all that has happened in the window `win` since the last time: once before each frame. It waits for
# nothing. `Ok` with 1, or with 0 when the window was closed or its desktop is gone. With `sized` it has another size,
# cyl_width and cyl_height, and whoever draws has to know before the next picture. `Err` as in kiran_window_take.
fn kiran_window_pump(s: *KiranWindow, w: *KiranWorld, win, err: *KiranError): Result
```
