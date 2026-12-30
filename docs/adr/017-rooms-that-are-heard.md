# 017 — Rooms, walls, doors and speed are heard

**Status**: Accepted (the maintainer decided on what it does, 2026-12-30)
**Date**: 2026-12-30

## Context

1.1.0 has components for a room, a wall and an opening between two rooms, and calculates by goonj how long the room echoes, what the wall takes and how much gets through the opening. Nothing uses these numbers: a game would have to work them into its sound itself.

Since [ADR 016](016-sound-that-is-finished.md) kiran makes the finished sound, so it can.

## Decision

**After `kiran_acoustics_start(world, err)` all of it is heard by itself** (the maintainer): rooms echo, walls muffle, open doors let sound through, and what comes nearer is heard higher. Where there is nothing of all that, nothing changes, to the last bit. The world's `KiranAcoustics` turns each of them off: `echo`, `walls` and `shifts`.

**A level can describe them** (the maintainer), in both formats, as well as weather and machines:

```toml
[[entities]]
name = "Hall"
position = [0, 3, 0]
room = { size = [20, 6, 12], of = "tile", floor = "carpet" }

[[entities]]
name = "Door"
position = [10, 1, 0]
turn = [0, 1, 0, 90]
door = { size = [1, 2], open = 0.5 }
```

- The place of a room, a wall or a door is its middle. `size` goes along x, y and z, for a door across and up.
- A room is of `concrete`, `carpet`, `glass`, `wood`, `curtain`, `drywall` or `tile`, and its `floor` and `ceiling` may be of something else. A wall is of `concrete`, `glass`, `drywall` or `double drywall`. Large and small letters are the same.
- A door finds its two rooms by itself, half a metre on either side.
- Weather for which the file gives no `position` is everywhere. A saved level says so by `spatial = false`, since a saved entity always has a place.
- What goes on begins with the level: rain, wind, fire, engines. Thunder, blows, splashes and footsteps wait for the game.

### How it is worked out

- **Which room.** The smallest one in which somebody is, whatever its shape; an entity's turn and size count, and those of what it hangs on. A room with a hole in its walls is the box around it.
- **An echo** is that of the room in which the listener is, by goonj's network of eight delays, one for each ear. It lasts as long as the room's `rt60` says, by the air that the walls enclose (C3), 20 seconds at most. **How loud it is** follows from the walls: what swallows little lets a steady sound grow. With A square metres that swallow, a share α of all walls, it is `√(16π · (1 - α) / A)` times as loud as the sound itself at one metre. A sound that is as loud as its file counts as a quarter of a metre away. Toward its largest distance an echo gets quieter more slowly than the sound itself, so what is far off is mostly echo.
- **A wall** takes from each of goonj's eight bands what its mass and its stiffness say. What a room is covered with says what it is built of: concrete below concrete and tiles, glass, and drywall for all else. Two walls less than half a metre apart are one: rooms beside each other each have their own, and between them is only one.
- **Around the corner of one's own room** a sound bends, by goonj's rule for edges, and loses 1 to 13 dB.
- **An open door.** What goes straight through loses nothing. All else falls onto the opening, goes on from there by Lambert's law, and is heard from where the door is, over up to three doors one after the other.
- **Weather** is heard inside through the walls, and through doors and windows that lead out.
- **One filter for each muffled sound.** It has a level for low, middle and high sounds, and comes as close as it can to all eight bands: within 4 dB for concrete, and within 10 where glass and drywall let more through around one pitch. When a wall comes in between, a sound goes over within a block.
- **How high something is heard** follows from how far it and the listener have moved between two pictures. For that a game fetches as much sound for each picture as that lasts. What moves more than half as fast as sound within one picture was put there, and so was whatever is heard for the first time, and the ears when somebody else listens. An engine is heard as if it turned faster.
- **A `KiranAcousticSource`** is as loud as its direction says. Its `front` turns with the entity (C91), and 85 decibels are as loud as the file.

### Memory

goonj ends the program when there is no memory, and never gives any back. kiran does neither. So the network of delays is goonj's, in memory of kiran's own, and what is between two places is worked out by kiran itself; its answers are goonj's, compared for 3,000 ways, a thousand of them in a room that leans over in every direction.

## Consequences

- **Positive** — A room in a level is heard without a line of code.
- **Positive** — 32 sounds around somebody in a room take 1.7 ms for a block that is heard for 21, where they take 1.1 without one. In a house of nine rooms with doors it is 3.2, and 3.0 when all of them move. Coming into another room costs some 5 ms once.
- **Negative** — **A cathedral isn't heard from outside.** Only the listener's room echoes.
- **Negative** — All pitches fade equally long. In a real room high ones go first.
- **Negative** — A crate or a body in the way takes nothing: only what is described as a wall.
- **Negative** — When both ears hear different things of one sound, dull through a wall and clear through a door, both hear the mean.
- **Negative** — The air takes nothing over a distance, though `kiran_acoustics_absorption` says how much that would be. Within 50 metres it is little.
- **Neutral** — A room that isn't a box, a wall of the game's own and a door that isn't where its entity is have no words in a level, and are left out when it is saved.

## Alternatives considered

- **As in 1.1.0**: numbers that a game asks for. They are still there.
- **The whole of a room's echo worked out ahead** (goonj's impulse responses), and each sound sent through it. It is nearer to a real room, and takes seconds to begin with and far more for each sound.
- **Every body of impetus muffles.** Somebody behind a crate would be dull all at once, and levels would sound different without anybody having wanted it.
- **An own filter for each ear and each way.** Up to five times the work, for a difference that is heard beside an open door and hardly anywhere else.
