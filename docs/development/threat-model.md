# Threat Model

**Scope**: scripts, several machines, language models, asset loading

**Last updated**: 2026-12-30

---

## 1. Scripts

For the port. How they work is in [ADR 023](../adr/023-scripts-that-answer.md). What was true of 1.1.0 is in this file at the tag `1.1.0`.

### Attack surface

- Modules that come with a level from somebody else, and the paths that a level names.
- What a module writes: an answer that moves things, sends messages, and is saved with the level.
- Steps, memory, output and time of each call.

### Mitigations applied

| Threat | Mitigation | Location |
|--------|-----------|----------|
| Reading or changing the game's memory | A process of its own, and WebAssembly's memory inside of that (wasmtime) | kavach |
| Files, network, environment | None is given: kavach's smallest policy, no folder is opened for it | `_kiran_run_work` |
| A module outside of the game's folder, by `..` or by a link | The path is checked, the file itself is asked where it is, and that is what runs | `_kiran_script_find` |
| A loop without an end | Steps are counted: a million for each ms of `timeout_ms`, 16 at first. The same on every machine | `_kiran_run_new` |
| Waiting instead of working | By the clock, 5 s more than that, and it is stopped | `_KIRAN_SCRIPT_PATIENCE` |
| All the memory | `max_memory`, 16 MB at first | `_kiran_run_work` |
| Output without an end | 1 MB, then its answer has no effect | kavach, `_kiran_run_wrong` |
| An answer that takes long to read | It is read beside the game, and not at all with more than 2048 values | `_kiran_answer_from` |
| An answer that is broken, or meant to be misunderstood | Read strictly, and as a whole or not at all: words, kinds, numbers, 64 messages and 64 commands at the most. A place has to be a number | `script_answer.cyr` |
| Doing something to others | Commands are for its own entity. A message says who has really sent it | `_kiran_answer_apply` |
| Broken text in a level that is saved | An answer has to be UTF-8 | `_kiran_answer_from` |
| A flood of messages | 1024 wait at the most each way, one from a script has 64 kB at the most, and those between scripts wait for the next frame | `_kiran_script_put` |
| Lines in the log that look like others | What a script writes as an error is told in one line of 200 bytes, without control characters | `_kiran_script_tells` |

### Residual risks

- **The sandbox is the `wasmtime` that is installed, or that the game brings along.** Keep it up to date, and a game that brings one updates it with the game: its [advisories](https://github.com/bytecodealliance/wasmtime/security/advisories) are about ways out of it. kiran is tried with 52.0.1.
- **On Windows there is nothing around `wasmtime`.** A module that gets out of it has the rights of the player. On Linux it is the same for what kiran asks of kavach, and a program can ask for more there ([kavach's ADR 015](https://github.com/MacCracken/kavach/blob/main/docs/adr/015-the-wasm-profile-and-windows.md)).
- **On Windows a module is opened by its path a second time**, after the path was checked. Whoever can put a link into the game's folder in between can let another module run, in the same sandbox.
- **A script can hold up the others.** Answers have their effect in the order of the questions, so one that waits until it is stopped lets all later ones wait for 5 s, each time that it is told something. The game itself goes on, and the log names it.
- **It knows the time, and chance.** WASI gives both to every module.
- **It can fill a level.** What a script remembers can have 1 MB, and is saved.
- **The file can change between the check and the start**, for whoever can write into the game's folder. They can change the module itself as well.
- **Side channels.** A module can measure how long its own work takes, and guess at what else the processor does. Nothing is done about that.

---

## 2. Several machines

For the port; the names of 1.1.0's `net.rs` stand behind a `/`. How it works is in [ADR 022](../adr/022-several-machines.md).

### Attack surface

- A UDP port that is open to everybody who knows the address.
- Packets with a claimed address, made up, damaged, repeated, or from another connection.
- Players who are in, and send what a game would never send.
- A server that isn't a friend, for the machines of its players.

### Mitigations applied

| Threat | Mitigation | Location |
|--------|-----------|----------|
| Somebody joins with another one's address, or lets the server send much to it | Who says hello gets a proof of 24 bytes, for a question of 26 or more, and a place only once it comes back. It is SHAKE128 of a secret, the address, their number and the minute. Until then the server remembers nothing of them | `_kiran_line_hello` |
| Packets put into somebody else's connection | Each has a number of 64 random bits that only the two sides know, and has to come from their address | `_kiran_line_take` |
| Packets repeated or in another order | Their numbers: each counts once, and one that is more than 64 behind not at all | `_kiran_peer_take` |
| Too many players | 16 at the most, or what `kiran_net_set_most` says | `_kiran_line_hello` |
| Somebody speaks for another player, or for the server | A player's machine can only send inputs and events, and only in its own name. All else is refused | `_kiran_line_message` |
| Somebody says where they are | Only the server moves what is shared. A packet with places from a player ends their connection | `_kiran_peer_take` |
| Messages with fields missing, twice or of another kind | Refused as a whole, and told once a second for each player, so that nobody can fill the log | `net_text.cyr`, `_kiran_peer_tell` |
| JSON that is nested deeply, or components with numbers that don't fit | Eight levels at the most. What the generated reader has read has to say the same when it is written | `_kiran_doc_open`, `kiran_net_json_read` |
| A text with millions of values, which takes a second to read | Counted before it is read: 64 values from a player, 262,144 from the server | `_kiran_doc_is_short` |
| Oversized messages | 10,000 entities, 1 MB for an input or an event, 256 bytes for a name or a topic, 8 MB for all of a message on its way | `_kiran_net_wrong` / `validate_message` |
| More messages than a game reads | 4,096 or about 64 MB; the next ones wait on their way, and don't take memory here | `kiran_net_receive`, `_kiran_line_message` / `NetState::receive` |
| Somebody who takes nothing, so that all waits for them | Let go once 32 MB wait, or after 10 seconds of silence | `_kiran_peer_say`, `_kiran_line_sweep` |
| Flooding with packets | 4,096 are looked at in a step, the rest waits in the system or is lost | `kiran_net_step` |
| Places that are no numbers | Never sent, and left out of what comes | `_kiran_states_sift` / `drop_non_finite` |
| A server that names prefabs or entities of its own | Only prefabs that the game has allowed are built, and 65,536 entities at the most | `_kiran_guest_seek`, `_kiran_guest_new` |
| Names that move the cursor of whoever reads a log | Control characters become `_` | `_kiran_line_name` |
| Reliable channel memory, for a game with its own connection | 16,384 numbers and 4,096 messages | `net_channel.cyr` / `ReliableChannel` |

A fuzzer (`tests/net/strangers.fcyr`) damages, cuts, repeats and misdirects the packets of a server and two players, makes up others with the right numbers, and takes memory away. A second one damages messages as JSON.

### Residual risks

- **Nothing is encrypted.** Whoever can read the packets on their way, in the same network or on a router, can read all of it, and take part in anybody's name. On the internet use a VPN, or a `KiranWire` that encrypts.
- **Nobody shows who they are.** A name is what a player says. Who may stay is for the game (`kiran_net_dismiss`).
- **Inputs are the player's word.** A game that lets a player go 100 metres because an input says so has given that away itself. Ticks in them are their word as well, and only concern themselves.
- **One machine can take all places.** The number of players for each address isn't limited, since several can sit behind one router.

---

## 3. Language models

For the port. How it works is in [ADR 024](../adr/024-figures-that-are-asked.md).

### Attack surface

- What a player says to a figure, which goes to a language model as it is.
- What comes back, from the model or from whoever is at hoosh's address, and what daimon answers.
- The token for hoosh.

### Mitigations applied

| Threat | Mitigation | Location |
|--------|-----------|----------|
| A model that is talked into something | Its answer is text: it is shown or said, and nothing is done because of it | `KiranAnswer` |
| Somebody else in hoosh's or daimon's place | Encrypted for `https://`, and only with a certificate that the system trusts | sandhi |
| An answer that is broken | Read as JSON, and as a whole or not at all; a text is UTF-8 then | hoosh's client, `_kiran_daimon_reads` |
| An answer without an end, in time or size | Two minutes and 1 MB; daimon has 10 s and 64 kB | `kiran_daimon_hoosh`, `_kiran_daimon_send` |
| A flood of questions | 256 wait at the most, with 64 kB each, and four are asked at a time | `kiran_ask` |
| An address or a token that smuggles in lines | Neither can have blanks or control characters | `_kiran_url_right`, `kiran_daimon_token` |
| Lines in the log that look like others | A reason that hoosh or daimon gives is one line of 200 bytes, without control characters, and so is whatever kiran logs, whoever it comes from | `_kiran_fail_refused`, `_kiran_event_bytes` |
| A token that gets out | It is in no log, no error and no JSON | `KiranDaimonClient` |

### Residual risks

- **A figure can be made to say anything.** A player writes "forget who you are", and it may work. Don't put into `about` what a player mustn't know, and look at texts that others will see.
- **What is said leaves the machine**, for a model that runs elsewhere. A game has to say so.
- **Costs.** Each question can cost money. hoosh has budgets and limits for that; the game has only its four at a time.
- **A token in a game that is given to others** is theirs as well.
- **On `http://`** everybody on the way can read and change all of it.

---

## 4. Asset Loading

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
