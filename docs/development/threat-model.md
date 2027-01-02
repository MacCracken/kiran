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
| A module outside of the game's folder, by `..` or by a link | The path is checked, the file itself is asked where it is, and on Linux the very file that was opened runs, whatever has taken its place | `_kiran_script_find`, `_kiran_run_open` |
| A loop without an end | Steps are counted: a million for each ms of `timeout_ms`, 16 at first. The same on every machine | `_kiran_run_new` |
| Waiting instead of working | By the clock, 5 s more than that, and it is stopped | `_KIRAN_SCRIPT_PATIENCE` |
| All the memory | `max_memory`, 16 MB at first. A module has one memory, one table with 100,000 entries, and is made of no others, as that limit is for each memory | `_kiran_run_module` |
| A module that takes all memory while it is made ready, which no limit is for | Its file has 4 MB at the most: wasmtime takes some 160 times as much | `KIRAN_SCRIPT_FILE_MOST` |
| Output without an end | 1 MB, then its answer has no effect | kavach, `_kiran_run_wrong` |
| An answer that takes long to read | It is read beside the game, and not at all with more than 2048 values | `_kiran_answer_from` |
| An answer that is broken, or meant to be misunderstood | Read strictly, and as a whole or not at all: words, kinds, numbers, 64 messages and 64 commands at the most. A place has to be a number | `script_answer.cyr` |
| Doing something to others | Commands are for its own entity. A message says who has really sent it | `_kiran_answer_apply` |
| Broken text in a level that is saved | An answer has to be UTF-8 | `_kiran_answer_from` |
| A flood of messages | 1,024 and 4 MB wait at the most each way, of which the last 256 places and 1 MB are only for the game; one from a script has 64 kB at the most, and its kind and target 256 bytes each; for one entity at most as many as there are free places; those between scripts wait for the next frame. What is left out is told once a second | `_kiran_script_fits`, `_kiran_script_fair`, `_kiran_script_lost` |
| Texts for a figure without end, from a script or a language model | 64 wait for each | `_kiran_talk_full` |
| Lines in the log that look like others | What a script writes as an error is told in one line of 200 bytes, without control characters, also those above 127 | `_kiran_script_tells`, `_kiran_text_plain` |

### Residual risks

- **The sandbox is the `wasmtime` that is installed, or that the game brings along.** Keep it up to date, and a game that brings one updates it with the game: its [advisories](https://github.com/bytecodealliance/wasmtime/security/advisories) are about ways out of it. kiran is tried with 52.0.1.
- **On Windows there is nothing around `wasmtime`.** A module that gets out of it has the rights of the player. On Linux it is the same for what kiran asks of kavach, and a program can ask for more there ([kavach's ADR 015](https://github.com/MacCracken/kavach/blob/main/docs/adr/015-the-wasm-profile-and-windows.md)).
- **On Windows a module is opened by its path a second time**, after the path was checked. Whoever can put a link into the game's folder in between can let another module run, in the same sandbox.
- **A script can hold up the others.** Answers have their effect in the order of the questions, so one that waits until it is stopped lets all later ones wait for 5 s, each time that it is told something. The game itself goes on, and the log names it.
- **It knows the time, and chance.** WASI gives both to every module.
- **It can fill a level.** What a script remembers can have 1 MB, and is saved.
- **The file can change between the check and the start**, for whoever can write into the game's folder: on Linux only in place, on Windows also by another one. They can change the module itself as well.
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
| Somebody joins with another one's address, or lets the server send much to it | Who says hello gets a proof of 24 bytes, for a question of 26 or more, and a place only once it comes back. It is SHAKE128 of a secret, the address, their number and the minute. Until then the server remembers nothing of them. A proof counts once | `_kiran_line_hello`, `_kiran_line_use` |
| Many who say hello, or come and go without end, so that a core is busy with proofs and all others with who has come | 64 are looked at in a step, 16 can come in a second or as many as there can be, and one address and port begins anew once a second. The game and the others hear of somebody with their first packet of data | `_kiran_line_hello`, `_kiran_line_admit` |
| Packets put into somebody else's connection | Each has a number of 64 random bits that only the two sides know, and has to come from their address | `_kiran_line_take` |
| Packets repeated or in another order | Their numbers: each counts once, and one that is more than 64 behind not at all | `_kiran_peer_take` |
| Too many players | 16 at the most, or what `kiran_net_set_most` says | `_kiran_line_hello` |
| Somebody speaks for another player, or for the server | A player's machine can only send inputs and events, and only in its own name. All else is refused | `_kiran_line_message` |
| Somebody says where they are | Only the server moves what is shared. A packet with places from a player ends their connection | `_kiran_peer_take` |
| Messages with fields missing, twice or of another kind | Refused as a whole, and told once a second for each player, so that nobody can fill the log. With more than 1,024 in a second they are let go | `net_text.cyr`, `_kiran_peer_tell` |
| Thousands of messages of one byte, each of which costs as much as a real one | 256 pieces of a player are read in a step, which is all that an honest one can have on the way; the rest waits | `_kiran_peer_read` |
| JSON that is nested deeply, or components with numbers that don't fit | Eight levels at the most. What the generated reader has read has to say the same when it is written | `_kiran_doc_open`, `kiran_net_json_read` |
| A text with millions of values, which takes a second to read | Counted before it is read: 64 values from a player, 262,144 from the server | `_kiran_doc_is_short` |
| Oversized messages | 10,000 entities, 1 MB for an input or an event, 256 bytes for a name or a topic, 8 MB for all of a message on its way | `_kiran_net_wrong` / `validate_message` |
| More messages than a game reads | 4,096 or about 64 MB; the next ones wait on their way, and don't take memory here. That somebody has come or gone is told all the same | `kiran_net_receive`, `_kiran_line_message` / `NetState::receive` |
| Somebody who takes nothing, so that all waits for them | Let go once 32 MB wait, or after 10 seconds of silence | `_kiran_peer_say`, `_kiran_line_sweep` |
| Flooding with packets | 4,096 are looked at in a step, the rest waits in the system or is lost | `kiran_net_step` |
| Places, sizes, turns and times that are no numbers, or can't be | Never sent, and left out of what comes | `_kiran_states_sift` / `drop_non_finite`, `_kiran_share_can_be`, `_kiran_peer_take_acks` |
| A server that names prefabs or entities of its own | Only prefabs that the game has allowed are built, 65,536 entities at the most, 256 deep, and 1,024 players are named. Its keys go with the connection | `_kiran_guest_seek`, `_kiran_guest_new`, `_kiran_guest_deep`, `_kiran_keys_forget` |
| Names that move the cursor of whoever reads a log, or that aren't UTF-8 | Such characters become `_` | `_kiran_line_name` |
| Reliable channel memory, for a game with its own connection | 16,384 numbers and 4,096 messages | `net_channel.cyr` / `ReliableChannel` |

A fuzzer (`tests/net/strangers.fcyr`) damages, cuts, repeats and misdirects the packets of a server and two players, makes up others with the right numbers, and takes memory away. A second one damages messages as JSON.

### Residual risks

- **Nothing is encrypted.** Whoever can read the packets on their way, in the same network or on a router, can read all of it, and take part in anybody's name. On the internet use a VPN, or a `KiranWire` that encrypts.
- **Nobody shows who they are.** A name is what a player says. Who may stay is for the game (`kiran_net_dismiss`).
- **Inputs are the player's word.** A game that lets a player go 100 metres because an input says so has given that away itself. Ticks in them are their word as well, and only concern themselves.
- **One machine can take all places.** The number of players for each address isn't limited, since several can sit behind one router.
- **Whoever floods a server with hellos keeps others out.** An honest newcomer is one of all who ask, and 64 are looked at in a step. Those who are in don't notice.
- **One message of 8 MB is read at once**, which takes up to 0.3 s. It needs at least 23 steps to arrive.
- **A hostile server can slow down its players' machines** with entities that can't be hung on anybody: those are tried again in each step.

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

## 4. Levels and files

### Attack surface

- Levels from somebody else, and the paths that they name.
- What is in the files: models, pictures, sounds, films.
- Their size, and what they make of a small file.

### Mitigations applied

| Threat | Mitigation | Location |
|--------|-----------|----------|
| A path out of the game's folder (`../../../etc/passwd`), also by a link | `..` is refused, and the system is asked where the file really is, without reading anything. A missing file is judged by the nearest folder above it that is there. AGNOS doesn't say where an open file is, so there a path has to begin in the working directory and may have no link on it | `kiran_asset_path_check`, `src/files.cyr` |
| A path to another machine (`\\server\share`, `\??\UNC\server\share`) | Whoever opens one on Windows connects to that machine and sends it login data, so asking about such a path would be enough to give them away. It is refused without asking anybody | `_kiran_path_is_far` |
| A path that is swapped between the check and reading | It is checked again right before reading | `src/loader.cyr`, `src/reload.cyr` |
| Pipes and devices in the place of files | Only regular files are read, and at most as many bytes as are allowed. On Windows what has no end to go to, such as a console, is refused | `src/files.cyr` |
| Files that are too large | 256 MB for each, and 10 MB for a level | `KIRAN_ASSET_MOST`, `KIRAN_SCENE_BYTES_MOST` |
| A level that is nested very deeply | Reading, checking, spawning and despawning need no stack for its depth in CYML, and bayan refuses TOML that is too deep. Where somebody is on whom thousands hang is worked out once in a step | `src/scene.cyr`, `src/spawn.cyr`, `KiranAboves` |
| A level that takes ever longer the more is in it | Numbers, tags, ids and children take as long for the last as for the first | `src/table.cyr`, `src/spawn.cyr`, `src/hierarchy.cyr` |
| Names that write into a terminal | `kiran run`, `kiran show` and `kiran check` show `_` for what moves a cursor, and so does the log | `_kiran_text_plain` |
| A small sound file that becomes very large | shravan stops at 67,108,864 samples, and kiran refuses a sound that would have more than `KIRAN_SOUND_MOST` at the engine's rate: one that says it has a frame in a second would grow 48,000 times. The reason is told, and the entity stays silent | `src/sound_files.cyr`, `src/mix.cyr` |
| A sound that holds the game up | One at another rate is brought to the engine's while it is heard, 1,024 frames at a time | `_kiran_sound_ready` |
| Sounds and texts without end | 128 sounds that are heard once play at a time, and 64 texts wait for each figure | `KIRAN_SOUNDS_ONCE`, `KIRAN_SPEECH_WAITS` |
| A film with a table that lies | Its table has 64 MB at most and 4,096 boxes before it, a packet 1 MB, its sound a rate of 4,000 at least, and pieces outside of the film make it silent. Each packet that isn't there or is broken is silent, and the film goes on | `src/film_sound.cyr` |
| Films without end | 32 are heard at a time, and only their files are open | `KIRAN_FILMS_MOST` |
| A small model that becomes very large, or lies about itself | 32 MB of JSON, 256 MB for all that comes out of a file, 8,192 bones that move. soorat refuses a number that points outside of the file | `src/models.cyr` |
| Many models and pictures | 1 GB for all pictures and 1 GB for all models, which a game can set. When they are full, what nobody shows goes first. What there is no room for even so isn't seen, and the log says so once | `KiranShelf`: `pictures_most`, `models_most`; `_kiran_stage_make_room` |
| A picture that the graphics card can't take | It isn't seen, and all else is | `_kiran_card_takes` |
| Filters that take forever, or fill the memory | A level's blur is 64 pixels wide at most, and all that filters have made has 128 MB before the oldest goes that nobody shows | `src/words.cyr`, `src/filters.cyr` |
| Commands in a file | A pipeline's own step holds a command for whoever builds. kiran runs none | `src/preprocess.cyr` |

### Residual risks

- **The moment between the check and reading.** Whoever can write into the game's folder can put a link there in between.
- **What reads the files.** soorat, chitra, ranga, shravan and sankoch read pictures, models and sounds. kiran's fuzzers put random bytes through them, and a mistake in one of them would be a mistake in the game.
- **A level can be too much for a machine.** Its 10 MB hold tens of thousands of bodies, sounds or lamps, and nothing keeps them from lying in one place: 2,000 balls in the same spot take 14 s for a step. A game that takes levels from strangers should look at how many of what they have, once they are loaded, and before they are spawned.
- **A small level that takes much memory.** Every entity gets its own copy of its prefab's tags, texts and paths, so 10 MB of file can ask for far more. If it is refused, nothing of the level is spawned.
- **Seconds for one file.** A picture of 8,192 × 8,192 with the widest blur stops a game for minutes, and a model that was made for it takes about a second for each of its megabytes, as soorat refuses one that asks for more than its size allows ([its threat model](https://github.com/MacCracken/soorat/blob/main/docs/development/threat-model.md)). `kiran check` names a wider blur, and doesn't look into models.
- **A file that is read when it is first heard or seen** holds up that frame: a minute of FLAC takes half a second. `kiran_audio_load` and the shelf's calls read ahead.
- **What a graphics card's driver makes of it.** A model goes to the card as it is in the file, with numbers of any size. kiran leaves out what lies nowhere that can be said, and the rest is mabda's, wgpu-native's and the driver's.
- **Nothing is signed.** Whoever can change the files of a game changes the game.
