# There is no public call to build a scene in a program

**Status:** ✅ **DONE** on 2027-01-02, for 2.2.0: `src/scene_make.cyr`, with the calls in the [guide](../../../guides/levels.md#a-level-that-a-program-puts-together). `kiran_scene_say` takes every other word of a level as well, so material, sound, physics and light are there too, as in 1.1.0
**Filed:** 2027-01-02, by joshua's Rust → Cyrius port (its phase 7.2, the bridge to kiran). The maintainer has asked for it in 2.2.0.
**Severity:** It holds up one function of joshua's, `to_kiran_scene`, and nothing else.

## What is missing

kiran 2 loads a `KiranSceneDef` from a text, spawns, checks, writes and frees it. Nothing public makes an empty one or adds an entity to it: `_kiran_scene_new`, `_kiran_scene_add` and `_kiran_scene_hang` are
kiran's own, and the tables of the ids as well. In 1.1.0 a program could write `SceneDefinition { name, entities, prefabs, .. }`, and joshua 0.2.0 did: it turned its own scenes into kiran's, to be spawned, or saved as a
level.

`kiran_scene_save` is no way around that. It goes through a world, so places become f32s, and prefabs are only there when they came from a file.

## The ask

Public calls with which a program can build what it could have loaded, in the scene's own memory. What joshua needs:

- an empty scene with a name and a description;
- a prefab, and an entity, with an id and a name, and an entity below another one;
- for both: tags, and a position as three f64s (`placed`, with the f32s beside them);
- for an entity: which prefab it has, and a turn about an axis;
- to hear why something doesn't go, such as an id that is there twice, and no abort without memory.

For example `kiran_scene_new(name, err)`, `kiran_scene_add(scene, id, name, up, err)` and `kiran_scene_add_prefab(scene, id, name, err)`, which give a `KiranEntityDef`, and a few calls that put a text, a tag, a place or a turn
into one. How they look is kiran's to say. That the result can be given to `kiran_scene_spawn`, `kiran_scene_check` and `kiran_scene_write` like a loaded one is all that counts.

## What joshua does meanwhile

It reads kiran's scenes, and runs as a system of its game. It doesn't write kiran's scenes, and has nothing of its own in the place of this.
