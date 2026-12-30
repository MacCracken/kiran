# 021 — Colour grading and filters work by themselves

**Status**: Accepted (the maintainer decided on what it does, 2026-12-30)
**Date**: 2026-12-30

## Context

1.1.0 has two things for how pictures look. `ColorGrading` is the look of a whole frame: exposure, hue, saturation, vibrance, brightness, contrast, dark corners. Its comment says that it can be a resource or belong to a camera. `TextureProcessor` is a list of filters, and its comment says to attach it to an entity, so that its texture is processed when it is loaded. Nothing does either: both are applied by hand, to pixels in memory that a game has got somehow.

Since phase 8.1 kiran reads pictures and draws frames itself, so a game has neither the pixels of a texture nor those of a frame at hand.

## Decision

**What an entity has is seen** (the maintainer).

- **`KiranColorGrading` on the entity of a camera** is the look of what that camera sees, and as a resource that of all others. **On the screen its exposure is shown**; the other six need more of soorat (L56), and until then the log says once that they aren't shown.
- **`KiranFilters` on an entity** with a `KiranPicture`, or with a `KiranMaterial` that has a texture: that picture is shown as the filters make it. The file on the disk and the other entities that use it stay as they are.
- **Levels say both**: `grading = { exposure = -0.5 }` beside a `camera`, and `filters = ["grayscale", { blur = 3 }]`; prefabs can as well.
- **By hand, as in 1.1.0**: `kiran_grading_apply` and `kiran_filters_apply` change a picture of ranga's, and `KiranFrameHistogram` says how bright one is. `kiran_soorat_pixels` hands out the last frame for it.

### How it is worked out

- **A stop on the screen is twice the light**, as with a camera, before soorat's curve makes colours of it, for all that is in the world and the sky behind it. Pictures and lines on the screen, such as a score, stay as they are. A stop for a picture in memory is twice the number that a pixel has, as in 1.1.0: there is no light any more in a picture.
- **Filters are ranga's**, one after the other, each rounded to 8 bits, as in 1.1.0. Doing it in one go, on light, is on the list of better models (plan §3.5).
- **Once for each list.** A picture is filtered when somebody is about to show it for the first time, and kept with its list. Whoever has the same list for the same picture shares it. When all of these together have more than 128 MB, those go that nobody has shown for the longest time.
- **A blur is 64 pixels wide at most** when it works by itself, since the game stands still for it. By hand it can be any.

## Consequences

- **Positive** — A greyed-out button or a faded painting is a line in a level.
- **Positive** — It costs nothing in the frames after the first: 0.06 ms of the processor for a hundred entities with filters.
- **Negative** — The first time costs a pause: for 1024 × 1024 pixels 1 to 50 ms for most filters, 140 for the hue, 130 for a blur of 3 pixels, and 2 seconds for one of 64. A game shows such a picture once while it loads.
- **Negative** — A list that changes in each frame filters in each frame. Something that pulses is better done with the colour of its `KiranMaterial`.
- **Negative** — Six of the seven settings of a grading aren't seen on the screen yet.
- **Negative** — ranga cuts off where it could round, so that grey can get darker by one of 255 levels (L57).
