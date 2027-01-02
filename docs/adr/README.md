# Architecture Decision Records

Decisions about kiran — what we chose, the context, and the consequences we accept. Use these when a future reader would reasonably ask *"why did we do it this way?"*

## Conventions

- **Filename**: `NNN-kebab-case-title.md`, zero-padded to three digits. Never renumber.
- **One decision per ADR.** If a decision supersedes a prior one, add a new ADR and set the old one's status to `Superseded by NNN`.
- **Status lifecycle**: `Proposed` → `Accepted` → (optionally) `Superseded` or `Deprecated`.
- Use [`template.md`](template.md) as the starting point.

## ADR vs. architecture note vs. guide

| Kind | Lives in | Answers |
|---|---|---|
| ADR | `docs/adr/` | *Why did we choose X over Y?* |
| Architecture note | `docs/architecture/` | *What non-obvious constraint is true about the code?* |
| Guide | `docs/guides/` | *How do I do X?* |

## Index

| ADR | Title | Status |
|---|---|---|
| [001](001-ecs-vec-arena.md) | Vec arena storage for ECS components | Accepted; amended by 007 |
| [002](002-toml-scene-format.md) | TOML for scene serialization | Accepted; 010 adds CYML |
| [003](003-wasm-scripting-sandbox.md) | WASM via kavach/wasmtime for the scripting sandbox | Accepted; the sandbox superseded by 005 |
| [004](004-feature-gate-isolation.md) | Strict feature gate isolation | Accepted; bundles take the place of gates |
| [005](005-cyrius-port.md) | Port to Cyrius as 2.0.0 | Accepted |
| [006](006-one-error-limit.md) | One error limit for every function | Accepted |
| [007](007-component-ids-and-order.md) | Components are found by their type, and every order is written down | Accepted |
| [008](008-exact-running-sums.md) | Running sums are exact | Accepted |
| [009](009-errors-with-their-text-inside.md) | An error is a code, and its text lies in the caller's record | Accepted |
| [010](010-scenes-in-cyml-and-toml.md) | Scenes are CYML or TOML | Accepted |
| [011](011-json-by-the-compiler.md) | JSON is what the compiler generates | Accepted |
| [012](012-animations-that-end-and-begin.md) | An animation that plays once ends, and the next one begins with its blend | Accepted |
| [013](013-bodies-from-a-scene.md) | A body from a scene is where its entity is, turned and as large | Accepted |
| [014](014-taps-and-things-that-float.md) | Taps pour and things float by themselves | Accepted |
| [015](015-people-who-walk.md) | People walk along their paths by themselves, and step aside | Accepted |
| [016](016-sound-that-is-finished.md) | kiran makes the finished sound | Accepted |
| [017](017-rooms-that-are-heard.md) | Rooms, walls, doors and speed are heard | Accepted |
| [018](018-figures-that-speak.md) | Figures speak and animals call | Accepted |
| [019](019-films-without-pictures.md) | Films go on and are heard, before there are pictures | Accepted |
| [020](020-levels-that-are-seen.md) | kiran draws all that is visible | Accepted |
| [021](021-how-a-picture-looks.md) | Colour grading and filters work by themselves | Accepted |
| [022](022-several-machines.md) | Several machines keep one world in step by themselves | Accepted |
| [023](023-scripts-that-answer.md) | Scripts are told something, and answer | Accepted |
| [024](024-figures-that-are-asked.md) | Figures that a language model answers for | Accepted |
| [025](025-heat-blows-and-wings.md) | Heat that flows, things that break and wings that carry | Accepted |
| [026](026-feelings-and-drives.md) | Moods that go along, and animals that follow their drives | Accepted |
| [027](027-what-lives-and-what-decays.md) | Plants that grow, germs that multiply, stones that decay and legs that get tired | Accepted |
| [028](028-planets-weather-and-chance.md) | Planets that go round, weather that is felt, and chance that draws | Accepted |
| [029](029-a-level-that-changes-while-it-runs.md) | A level that changes while it runs: only what the file says differently | Accepted |
| [030](030-a-body-and-its-entity-in-one-place.md) | A body and its entity in one place, and smooth pictures between two steps | Accepted |
| [031](031-the-loop-of-a-game.md) | The loop of a game: steps and pictures, input that is handed over, events for several systems | Accepted |
| [032](032-a-level-that-is-saved-keeps-its-prefabs.md) | A level that is saved keeps its prefabs, and says only what is different | Accepted |
| [033](033-a-camera-that-goes-along.md) | A camera that goes along behind somebody: its words, its lags, and walls | Accepted |
| [034](034-a-loudspeaker-beside-the-game.md) | A loudspeaker beside the game: the steps make the sound, and a thread brings it to the card | Accepted |
| [035](035-files-that-are-read-beside-the-game.md) | Files that are read beside the game: a late sound begins when it is there | Accepted |
| [036](036-what-is-under-a-pixel.md) | What is under a pixel, and where a place is on the picture | Accepted |
| [037](037-whom-keys-and-mouse-move.md) | Whom keys and mouse move: the word `player` | Accepted |
| [038](038-a-level-that-is-played-in-a-window.md) | A level that is played in a window: `kiran-window` and `kiran-play` | Accepted |
| [039](039-menus-and-texts-over-the-picture.md) | Menus, and texts over the picture: the words, and who draws them | Accepted |

001 to 004 were written for the Rust crate. The plan of record is the [port plan](../development/kiran-port-plan.md).
