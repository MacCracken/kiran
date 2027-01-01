# 032 — A level that is saved keeps its prefabs

**Status**: Accepted (the maintainer, 2027-01-01)
**Date**: 2027-01-01

## Context

`kiran_scene_save` writes entities as they are. Ten lamps of one prefab came out as ten lamps with all values of their own, and the prefab was gone, and so was the level's description. Whoever then wanted brighter lamps had to change ten entries. salai can't save a level that somebody has edited like that, and asked for it.

An entity didn't know its prefab, and a world doesn't know the scene that it came from: a game frees that once it is spawned.

## Decision

**Whoever still has the scene hands it over**: `kiran_scene_save_from(world, level, roots, …)` writes its name, its description, its words of somebody's own, and all of its prefabs, also those that nobody is made of.

- **An entry says what is different** from its prefab, and what it said before. So a level that nobody has touched comes back in its own words, and a prefab that is changed changes all who are made of it.
- **An entity remembers** the id of its prefab and which parts its entry said itself, in `KiranSceneOrigin`. One that the game has made by `kiran_scene_spawn_prefab` does as well.
- **What can't be said is written in full, without the prefab**: an instance can have another light than its prefab, but no words of a scene take one away. The same goes for a surface, a note, a tag and the words for what is seen. That an entity is not turned, or as large as it is, can be said, and is.
- **An editor gets the record** before it is a text: `kiran_scene_describe`, which it changes and writes by `kiran_scene_write`.

`kiran_scene_save` stays as it was, for whoever has no scene.

## Consequences

- **Positive** — levels can be edited in a running game and stay as short as somebody wrote them.
- **Negative** — a game that saves like this keeps its `KiranSceneDef`, or loads the file again. About 50 bytes more for each entity from a scene.
- **Neutral** — a prefab that the scene handed over has no more, since an editor took it away, leaves whoever was made of it written in full.

## Alternatives considered

- **The world keeps the prefabs of all scenes.** Nobody would have to hand anything over. But two levels can have a prefab of the same name, so the world would need the scenes as well, in memory and for as long as it lives.
- **Only the record, and the editor does the rest**, as salai did for 1.x. Each editor and each game would write the same rules.
- **Everything that equals the prefab is left out**, also what an entry said itself. Shorter, but then an entry that holds on to its value loses that as soon as the prefab happens to have the same.
