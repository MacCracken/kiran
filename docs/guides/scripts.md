# Scripts

How an entity gets a script, and how to write one. The decision behind it is [ADR 023](../adr/023-scripts-that-answer.md).

## What to list

Behind the core: `kavach-wasm.cyr`, then `dist/kiran-script.cyr`. `cyrius deps --features scripting` brings kavach.

```cyrius
include "lib/kiran.cyr"
include "lib/kavach-wasm.cyr"
include "lib/kiran-script.cyr"
```

Scripts are run by the program `wasmtime`:

| | Where it is looked for |
|---|---|
| Linux | `/usr/local/bin`, `/usr/bin`, `~/.cargo/bin` |
| Windows | `wasmtime.exe` in the folder of the game |
| both | where the game says, and then nowhere else |

```cyrius
kiran_script_runtime(str_from("tools/wasmtime"), &err)?;   # from the folder of the game; before kiran_scripts_start
```

`scripts/get_wasmtime.sh` fetches the version that kiran is tried with, and `scripts/get_wasmtime.sh windows` the one for Windows. Without any `wasmtime` all of this is there and no script runs; `kiran_wasm_available(engine)` says so.

## In the game

```cyrius
kiran_scripts_start(world, 0, &err)?;                      # before any level is loaded
kiran_script_sounds(world);                                # with kiran-audio.cyr and kiran-script-audio.cyr
kiran_script_voices(world);                                # with kiran-voice.cyr and kiran-script-voice.cyr

# whenever something happens
kiran_script_tell(world, door, str_from("use"), str_from(""), &err)?;

# once in a frame, when all have moved
kiran_scripts_run(world, &err)?;
var e: *KiranScriptEngine = kiran_resource_mut<KiranScriptEngine>(world);
var many = kiran_script_drain_outbox(e);
for (var i = 0; i < many; i += 1) {
    var m: *KiranScriptMessage = kiran_script_outbox(e, i);                # what scripts say to the game
    if (str_eq_cstr(m.kind, "score") == 1) { ... }
}
```

In a level:

```
script = { source = "scripts/door.wasm", state = "closed" }
```

`source` is a path from the working directory, and can't lead out of it. `enabled = false` turns a script off. A prefab can have one. `kiran check` tells when the file isn't there. When the game is saved, what the script remembers is in the level.

## What a script is told

One line of JSON, on its standard input:

```json
{"kind":"use","payload":"","sender":3,"entity":7,"name":"door","position":[1.0,0.0,0.0],"rotation":[0.0,0.0,0.0,1.0],"state":"closed"}
```

`kind` and `payload` are the message. `sender` is who has sent it, or `null` for the game. The rest is about its own entity: its number, its name, its place seen from the one that it hangs on, how it is turned, as a quaternion, and what the script said last for its state. Later versions of kiran can tell more, so a script passes over what it doesn't know.

## What it answers

JSON on its standard output. Each part may be missing:

```json
{"state": "open",
 "messages": [{"target": "lamp", "kind": "on"}, {"kind": "score", "payload": "3"}],
 "commands": [{"do": "turn", "to": [0, 1, 0, 90]}, {"do": "play"}]}
```

- **`state`** is any text. It is what the script is told the next time.
- **`messages`** go to all who are called `target`, or to one entity by its number, or to the game without a target. They arrive in the next frame. `payload` has 64 kB at the most.
- **`commands`** are for its own entity, one after the other:

| Command | What it does |
|---|---|
| `{"do": "move", "by": [0, 1, 0]}` | goes 1 m up. `"to"` in the place of `"by"`: to that place |
| `{"do": "turn", "by": [0, 1, 0, 90]}` | turns by 90 degrees about the axis `[0, 1, 0]`. `"to"`: until it is turned that far |
| `{"do": "play"}` | makes its sound, from the beginning. `"what": "sounds/creak.wav"`: that one |
| `{"do": "say", "what": "Who goes there?"}` | says it, if it has a voice |
| `{"do": "animate", "what": "open"}` | sets off a transition of its animations. `"on": false` takes it back |
| `{"do": "leave"}` | goes away, with all that hang on it |

There are 64 messages and 64 commands at the most. An answer that isn't right has no effect at all, and the log says what is wrong with it: `commands[0].do has to be one of these: move, turn, play, say, animate, leave`. A script that writes nothing changes nothing. One that writes something else than a table, such as `open`, has that for its new state.

## One in C

```c
#include <stdio.h>
#include <string.h>

int main(void) {
    static char told[65536];
    size_t n = fread(told, 1, sizeof told - 1, stdin);
    told[n] = 0;
    if (strstr(told, "\"kind\":\"use\"") == NULL) return 0;      /* nothing changes */
    if (strstr(told, "\"state\":\"open\"}") != NULL)
        puts("{\"state\":\"closed\",\"commands\":[{\"do\":\"turn\",\"to\":[0,1,0,0]}]}");
    else
        puts("{\"state\":\"open\",\"commands\":[{\"do\":\"turn\",\"to\":[0,1,0,90]},{\"do\":\"play\"}]}");
    return 0;
}
```

With wasi-sdk it is `clang -Oz door.c -o door.wasm`, and with zig:

```sh
zig cc -target wasm32-wasi -Oz -s -Wl,-z,stack-size=65536 door.c -o door.wasm
```

zig gives a module 16 MB for its stack unless it is told otherwise, and that alone is more than a script may have. Any language that compiles for WASI will do. A module can also be a `.wat`, WebAssembly as text. To try one without the game:

```sh
echo '{"kind":"use","state":"closed"}' | wasmtime run door.wasm
```

## What it costs, and its limits

A call takes some 6 ms beside the game, and nearly nothing of the frame. Four run at once. So a script is for what happens now and then: a door is used, a guard is hit, somebody comes in. What moves in every frame belongs in the game.

`KiranScriptConfig` has the limits: `timeout_ms`, 16, which are a million steps each and not the clock's, `max_memory`, 16 MB, and `at_once`. A module has no files and no network. When one uses up its steps or its memory it is stopped, and nothing changes.

- **1,024 messages wait at the most**, with 4 MB. The last 256 places are for the game's own, so that a script that talks to itself doesn't keep the game from telling others. And for one entity at most as many wait as there are free places: 512 when it is the only one. So a script that is told more than it gets done takes no place from the others.
- **A message** has 64 kB at the most, and its kind and its target 256 bytes each.
- **A module's file** has 4 MB at the most (`KIRAN_SCRIPT_FILE_MOST`), one memory and one table with 100,000 entries. It is a core module, as `wasm32-wasip1` gives: one made of components, as from `wasm32-wasip2`, doesn't run.
- **What it is called** (its argument 0) says nothing: on Linux that is a number.

A module is compiled anew for each call. One of a few kilobytes takes no time for that; one of half a megabyte takes 0.2 s, on all cores.

## The same every time

For tests and recorded runs:

```cyrius
kiran_scripts_wait(e, true);
```

Then `kiran_scripts_run` comes back when all scripts have had their effect, and the game goes the same way every time, however many run at once. That holds for scripts that don't ask for the time or for random numbers, which WASI lets them do.

## A game's own way

`kiran_script_handle(world, KIRAN_SCRIPT_MOVE, &my_move)` lets a function of the game do what a command says. A game with physics needs that: its bodies are moved by impulses, and not by writing where they are. `0` for the function forbids a command.

With [several machines](multiplayer.md) let scripts run on the server only: what they move is shared from there.
