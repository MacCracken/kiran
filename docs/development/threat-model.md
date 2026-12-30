# Threat Model

**Scope**: scripting sandbox, multiplayer protocol, asset loading

**Last updated**: 2026-12-23

---

## 1. Scripting Sandbox (WASM via kavach)

### Attack surface

- Untrusted WASM modules loaded from user-provided paths.
- Script-to-host message channel (inbox/outbox).
- Resource consumption: CPU time and memory per script invocation.

### Mitigations applied

| Threat | Mitigation | Location |
|--------|-----------|----------|
| Arbitrary host memory access | WASM linear memory isolation (wasmtime) | kavach backend |
| Filesystem/network escape | Minimal WASI policy; no ambient capabilities | `ScriptEngine::new` |
| CPU exhaustion (infinite loop) | Fuel budget derived from `ScriptConfig::timeout_ms` (default 16 ms) | `script.rs`, kavach backend |
| Module outside the game directory | Path is resolved and checked against cwd; the resolved path is what runs | `ScriptEngine::exec_wasm` |
| Message flood from script | Bounded outbox at `MAX_SCRIPT_MESSAGES` (1024) | `script.rs` |
| Message flood to script | Bounded inbox at `MAX_SCRIPT_MESSAGES` (1024) | `script.rs` |
| Malformed JSON payload | Serde deserialization with typed `ScriptMessage` | `script.rs` |

### Residual risks

- **Do not run untrusted modules.** kavach 1.0.1 is the last Rust release of
  kavach and requires wasmtime 42. That line gets no more fixes: `cargo audit`
  lists 35 advisories for wasmtime and wasmtime-wasi 42.0.2, including
  miscompilations and WASI file system escapes that can defeat the sandbox. Only
  builds with the `scripting` feature are affected. Until kiran has a backend on a
  supported wasmtime, treat WASM modules like native code: run only your own.
  `cargo audit` and `cargo deny check` ignore these by ID, so they pass although
  the advisories are open. The lists are in `.cargo/audit.toml` and `deny.toml`.
- **Memory is not limited.** kavach has no working memory limit.
  `ScriptConfig::max_memory` is not enforced.
- **Fuel is not time.** The budget counts instructions. Time spent in host calls
  is not covered.
- **Standard output is inherited.** A module writes straight to the output of the
  process.
- **Side channels.** Timing side channels (cache, branch predictor) are
  inherent to shared-CPU WASM execution. Not mitigated; acceptable for
  game workloads, not for cryptographic isolation.
- **Module validation.** Kiran does not independently validate WASM module
  structure before passing to kavach/wasmtime. A malformed module could
  trigger a wasmtime bug.

---

## 2. Multiplayer Protocol (majra)

### Attack surface

- Inbound network messages from untrusted clients.
- Node identity (`NodeId`) spoofing.
- State snapshot and delta injection.
- Input replication payload.

### Mitigations applied

| Threat | Mitigation | Location |
|--------|-----------|----------|
| Oversized snapshots | `MAX_ENTITY_LIST_SIZE` (10,000) enforced in `validate_message` | `net.rs` |
| Oversized deltas | Same entity list cap on `StateDelta.changes` | `net.rs` |
| Oversized input payload | `MAX_INPUT_PAYLOAD_LEN` (1 MB) check | `net.rs` |
| Long NodeId strings | `MAX_NODE_ID_LEN` (256) on all NodeId fields | `net.rs` |
| Inbox flooding | `MAX_INBOX_SIZE` (4096) and `MAX_INBOX_BYTES` (64 MB) drop excess inbound messages | `net.rs` |
| NaN or infinite positions | Taken out of a message on receipt, and never sent | `net.rs` |
| Outbox flooding | `MAX_OUTBOX_SIZE` (4096) drops excess outbound messages | `net.rs` |
| Reliable channel memory | `MAX_DEDUP_ENTRIES` (16,384); sequence numbers below the trimmed range count as received | `net.rs` |
| Identity spoofing | Doc-level security warnings on `PlayerJoin`/`PlayerLeave`: app layer MUST authenticate | `net.rs` |

### Residual risks

- **No transport-layer authentication.** The network layer does not
  authenticate peers. `PlayerJoin` and `PlayerLeave` carry `node_id` but the
  application layer is responsible for verifying identity (e.g., via token
  exchange). A malicious client can spoof any `node_id` if the app layer
  does not authenticate.
- **No encryption.** Message payloads are serialized JSON over the transport
  provided by majra. If the transport is unencrypted, game state and input
  are visible to network observers. Mitigation: use TLS at the transport
  layer (consumer responsibility).
- **Deserialization amplification.** A small wire message could deserialize
  into large in-memory structures. The entity list and payload size caps
  bound this, but deeply nested JSON in `InputMessage.payload` is not
  depth-limited.
- **Tick manipulation.** Clients send their own tick values in
  `InputMessage`. A malicious client could send future ticks to desync
  other clients. Server-side tick validation is the consumer's
  responsibility.

---

## 3. Asset Loading

### Attack surface

- File paths provided by scene files, scripts, or user input.
- Asset file contents (images, audio, WASM modules, scenes).
- Asset file size.

### Mitigations applied

| Threat | Mitigation | Location |
|--------|-----------|----------|
| Path traversal (`../../../etc/passwd`) | `validate_asset_path` rejects `..` components and verifies canonical path stays under cwd. A path that cannot be resolved is rejected; a missing file is judged by its closest existing directory. In the port `kiran_asset_path_check`, which says why it refuses one | `asset.rs`; `src/files.cyr` |
| Symlink escape | Canonicalization resolves symlinks; result checked against cwd. The port opens the path without reading anything, and asks the system where that really is | `asset.rs`; `src/files.cyr` |
| Oversized assets | `MAX_ASSET_FILE_SIZE` (256 MB) cap, enforced while reading. In the port `KIRAN_ASSET_MOST` | `asset.rs`; `src/loader.cyr` |
| Pipes and devices as assets or scenes | Only regular files are read, and at most as many bytes as are allowed. On Windows what has no end to go to, such as a console, is refused | `asset.rs`; `src/files.cyr` |
| A path to another machine (`\\server\share`) | Whoever opens one on Windows connects to that machine and sends it login data, so checking such a path would be enough to give them away. In the port it is refused without asking anybody. 1.1.0 looks there | `src/files.cyr` |
| Oversized scenes, or very deep ones | 10 MB at most. Reading, checking, spawning and despawning need no stack for the depth of a CYML scene; bayan refuses TOML that is nested too deeply | `src/scene.cyr`, `src/spawn.cyr` |
| A small sound file that becomes very large | shravan stops at 67,108,864 samples, and kiran refuses a sound that would have more than `KIRAN_SOUND_MOST` at the engine's rate: one that says it has a frame in a second would grow 48,000 times. The reason is told, and the entity stays silent | `src/sound_files.cyr`, `src/mix.cyr` |
| A film with a table that lies | Its table has 64 MB at most, a packet 1 MB, and its sound a rate of 4,000 at least. Each packet that isn't there or is broken is silent, and the film goes on. A fuzzer puts random numbers into tables and packets | `src/film_sound.cyr` |
| A small model that becomes very large, or lies about itself | All that comes out of a file has `KIRAN_MODEL_MOST` (256 MB) at most, and the pixels of its pictures 1 GB together and 256 MB each. soorat refuses a number that points outside of the file. A fuzzer puts random bytes into models and their pictures, shows them, and looks whether every corner that a triangle names is there | `src/models.cyr`, `src/shelf.cyr` |
| Filters that take forever, or fill the memory | A level's blur is 64 pixels wide at most, and all that filters have made has 128 MB before the oldest goes that nobody shows. A picture of 8,192 × 8,192 with such a blur still stops a game for minutes: levels from strangers are worth a look with `kiran check`, which names a wider one | `src/words.cyr`, `src/filters.cyr`, `src/shelf.cyr` |
| Path swapped between request and load | `AsyncAssetLoader::poll` and `SceneReloader` validate right before reading, and so do `kiran_loader_poll` and `kiran_scene_reloader_poll` | `asset.rs`, `reload.rs`; `src/loader.cyr`, `src/reload.cyr` |
| Unexpected file types | `AssetType` classification; unknown types are loadable but typed. In the port `KiranAssetKind` | `asset.rs`; `src/assets.cyr` |
| Commands from a file | A pipeline's `Custom` step holds a command for whoever builds. kiran runs none | `asset.rs`; `src/preprocess.cyr` |

### Residual risks

- **TOCTOU on path validation.** The path is validated then opened in
  separate operations, so a symlink swapped in between is followed. The window is
  short because validation is repeated right before the read.
- **Content-based attacks.** Malformed images or audio files could exploit
  bugs in decoder libraries (image codecs, audio decoders). Kiran delegates
  decoding to soorat (rendering) and dhvani/shravan (audio); those crates
  own decoder security.
- **Scene file injection.** A crafted scene could reference paths
  outside the asset directory. Mitigated by `validate_asset_path` being
  called on all path references, but only if the consumer consistently uses
  the validation API.
- **A small scene that takes much memory.** Every entity gets its own copy of
  its prefab's tags, texts and texture path, so 10 MB of file can ask for far
  more, as in 1.1.0. If it is refused, nothing of the scene is spawned.
- **Bodies with strange numbers.** A number without an end is refused when a body
  is made, and passed over when a game writes one later, so none gets into a step.
  How long a step takes is impetus's: a scene of 10 MB can have bodies enough to
  slow a game down, all in one place if it wants to.
- **What a graphics card's driver makes of it.** A model goes to the card as it is in the file, with numbers of any
  size. kiran leaves out what lies nowhere that can be said, and the rest is mabda's, wgpu-native's and the driver's.
- **No content signing.** Assets are not cryptographically signed. A
  compromised asset directory could serve modified files. Relevant for
  distribution pipelines; not in scope for the engine runtime.
