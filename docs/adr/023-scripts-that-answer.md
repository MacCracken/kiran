# 023 — Scripts are told something, and answer

**Status**: Accepted (the maintainer decided on what it does, 2026-12-30)
**Date**: 2026-12-30

## Context

A script in 1.1.0 is a WebAssembly module with an entity. A message for the entity starts it. But it is never told the message, nor its own state, nor whose script it is, and what it writes goes to the output of the program and to nobody else. Its memory isn't limited. It runs inside of the frame, by wasmtime 42 in the game's own process, which has open security advisories.

[D8](../development/kiran-port-plan.md) has settled the sandbox: kavach 3.14 starts the program `wasmtime`, which limits memory and catches what is written. Each call is a process of its own, and takes 6 ms on a quiet machine. A frame has 16.7 ms for everything.

## Decision

**A script gets a question and gives an answer, and runs beside the game** (the maintainer).

- **It is told** what happens, with a payload; who says so; which entity it belongs to, what that is called and where it is; and its own state from the last time.
- **It answers** with a new state, messages, and commands for its own entity. All three may be missing.
- **There are six commands**, and no others: `move`, `turn`, `play`, `say`, `animate` and `leave`. A game can do one of them in its own way (`kiran_script_handle`), and the list can grow.
- **The game goes on meanwhile.** An answer has its effect some frames later, in the order in which the scripts were asked.
- **A game can wait** (`kiran_scripts_wait`), for tests and recorded runs. Then it goes the same way every time.
- **A level says `script = { source = "scripts/door.wasm", state = "closed" }`**, and `kiran check` tells when the file isn't there.

### How it is worked out

- **Both sides are JSON**, one text on the standard input and one on the standard output. So a script can be written in whatever compiles for WASI and can read text, and be tried by hand: `wasmtime run door.wasm < question.json`.
- **An answer is refused as a whole** when a word in it isn't known, a number is missing or a command doesn't exist, and the log says what is wrong. A misspelled word that is passed over would be searched for long. What is no table is the new state, as 1.1.0 meant it; nothing at all changes nothing.
- **A script speaks for its own entity.** What it says of a sender is replaced, and there is no command for somebody else: that one gets a message, and their own script decides.
- **A name reaches all who have it**, so a level can say "all lamps". A message to nobody is for the game (`kiran_script_drain_outbox`).
- **What scripts tell each other arrives in the next frame.** Two who answer each other take turns with the game, and can't hold it up.
- **One entity, one script at a time.** Its next message waits until the answer to the last one is there, as that has the state for the next question. Others go on.
- **The limit is in steps, not in milliseconds.** 16 ms are 16 million steps, on every machine, so a script that is stopped is stopped everywhere. By the clock it has five seconds more, for a machine that is very busy.
- **The answer is read on the thread that has waited for it**, so that a long one costs the frame nothing.
- **When the game waits, scripts are asked in rounds**: all whose turn it is are asked before the first answer has its effect. So neither the number of threads nor their speed changes what happens.
- **Sounds and speech are in two small bundles**, `kiran-script-audio.cyr` and `kiran-script-voice.cyr`. A game without sound needs neither, and its scripts are told once in the log that nobody can play one.

## Consequences

- **Positive** — A door, a guard or a trap can be written by somebody who doesn't touch the game, and their mistakes stay with them: a script that fails changes nothing.
- **Positive** — A frame with sixteen scripts running beside it costs 2 µs more. Four run at once and take 1.7 ms each.
- **Positive** — The sandbox is one that is kept up to date by whoever installs `wasmtime`, and it is limited in memory, steps, output and time.
- **Negative** — An answer comes at least one frame late, mostly one or two. A script is for what happens now and then, and not for steering something in every frame.
- **Neutral** — Scripts need the program `wasmtime`: one that is installed on Linux, or one that the game brings along. On Windows there is no usual place for it, so a `wasmtime.exe` beside the game is taken without a word. Without any, a level with scripts works, and its scripts keep their state (since kavach 3.14.11; before, they ran on Linux only).
- **Negative** — On Windows a script takes about 100 ms, as wasmtime works its module out each time, and wasmtime is the whole boundary there: a fault in it would give a module the rights of the player ([kavach's ADR 015](https://github.com/MacCracken/kavach/blob/main/docs/adr/015-the-wasm-profile-and-windows.md)).
- **Neutral** — A run leaves nothing behind: its memory is there for the next one.
- **Negative** — A script can ask WASI for the time and for random numbers. One that does isn't the same every time.
- **Neutral** — When several machines share a world, scripts belong on the server alone, as they move what is shared.

## Alternatives considered

- **Functions that the module calls**, `move(x, y, z)`, as wasmtime's own interface has them. The program `wasmtime` can't be given any, and a module would need the game to be tried.
- **Waiting for scripts in each frame**, as 1.1.0 does. Three scripts would be more than a frame.
- **Any effect in the order in which scripts finish.** It would be a frame earlier at times, and another game on every machine.
- **An interpreter of our own.** A project of its own, and the sandbox with it.
