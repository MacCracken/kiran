# Ebbpost

The tide is out. Bring the letters across the flats to the houses on stilts, and be back at the post office before the water is.

It is a small game of kiran's own, in three rounds: two houses near by, three with a channel in between, and four of which one has no steps.

```sh
cyrius deps --features physics-3d,audio,models,images,rendering,window,menus
bash scripts/graphics.sh --play docs/examples/ebbpost/play.cyr build/ebbpost
build/ebbpost              # the first round, in a window on a Wayland desktop
build/ebbpost 3 --full     # the last one, on the whole screen
```

| Key | What it does |
|---|---|
| W, A, S, D or the arrows | walk; in the air they steer, and S brakes |
| the mouse | looks around |
| shift | runs |
| space | jumps, 1.2 m high |
| Escape | the menu: go on, the volume, this round once more, to the desktop |
| F11 | fills the screen, and back |

A letter is brought to the boards in front of a door. Then a bell rings there, and a lamp goes on. How many are left is on the carrier's back and at the top of the picture, beside how long the tide is out. The raft waits at each end for a moment. A crate is to be pushed.

## How it is made

- [`rules.cyr`](rules.cyr) has the rules, and knows nothing of a window, a picture or a sound. What is what in a level, its tags say.
- [`levels/`](levels/) has the three rounds, as levels that `kiran check` and `kiran-play` know as well.
- [`play.cyr`](play.cyr) plays them in a window, and makes the bell, the footsteps, the sea and the wind.
- [`replay.cyr`](replay.cyr) plays them without one, by the keys in [`keys/`](keys/), and says a number that every bit of a round has gone into.

Both give the same number, on every processor and system: a gate plays all three rounds on x86_64, aarch64 and Windows, and on a graphics card with three pictures for every two steps. `tests/ebbpost/rounds.tcyr` plays them by itself, from place to place, so that no change to kiran makes one of them impossible.
