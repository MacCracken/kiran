# 010 — Scenes are CYML or TOML

**Status**: Accepted (the maintainer, 2026-12-29: "both CYML and TOML should work", and way 1 for CYML)
**Date**: 2026-12-29

## Context

1.1.0's scenes were TOML ([ADR 002](002-toml-scene-format.md)), and the port plan kept that without asking about CYML, the maintainer's own format: data above `---`, Markdown below it. The stdlib's bayan reads both.

## Decision

**A scene can be a CYML or a TOML file. Both are loaded and both are saved, and bayan reads them as it is.** kiran has no parser of its own, and nothing is added to bayan's TOML 1.0.

**CYML is a list**, as in cyrius-yeomans-descent's zone files. The file's header has the scene's name and description. Each `[[entries]]` is a thing with a `kind`, `entity` or `prefab`, and an `id` that is used once for its kind. A child names its `parent` by id, before or after it in the file. The text below an entry's `---` belongs to it, and is saved with it.

**TOML has the layout of 1.1.0**: `[[prefabs]]`, `[[entities]]`, and children inside of their parent as `[[entities.children]]`.

**Both can say how somebody is turned and how large** (the maintainer, 2026-12-29), as in ayatsuri's files: `turn = [0, 0, 1, 60]` is an axis and degrees, and `size = [2, 2, 2]` how large along each axis. 1.1.0's scenes had neither. Since an entity from a scene has a `KiranTransform` (C77), a scene that was saved would have lost both.

**A level can also say `room`, `wall`, `door`, `weather` and `machine`** (the maintainer, 2026-12-30), next to `sound` and `physics`. What they mean is in [ADR 017](017-rooms-that-are-heard.md). 1.1.0 passes over them.

## Consequences

- **Positive** — 1.1.0's scenes load as they are, and its tests are carried with their files.
- **Positive** — In CYML every entity can have a text, a child moves to another parent by one line, and there is no limit on how deep a scene goes.
- **Positive** — A turn is written with as few digits as say the same one, 60 and not 59.99999987, and comes back to the last bit.
- **Negative** — kiran 1.1.0 passes over `turn` and `size` when it reads such a file.
- **Negative** — Two layouts to read, write and test. What a scene holds is one record for both.
- **Negative** — In CYML ids can be wrong: used twice, missing, or a parent that is its own child. Each is an error with its line.
- **Neutral** — bayan only reads, so the writers are kiran's. `#` comments are lost when a scene is saved, as in 1.1.0.

## Alternatives considered

- **CYML alone.** The maintainer wants both.
- **Nested tables in CYML**, or a file for each kind. The first has one text for the whole scene, the second makes a scene of several files.
