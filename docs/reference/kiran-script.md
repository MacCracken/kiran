# kiran-script.cyr

dist/kiran-script.cyr: scripts, beside the game. It goes behind the core and kavach-wasm.cyr.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## script

Scripts: WebAssembly modules that say what an entity does when something happens to it. Here is who has
one, what it is told, and the lists in which messages wait. What it may answer is in script_answer.cyr, and
script_run.cyr lets it run.

```cyrius
kiran_scripts_start(world, 0, &err)?;                                     # before any level is loaded
...
kiran_script_tell(world, door, str_from("use"), str_from(""), &err)?;      # something happens
kiran_scripts_run(world, &err)?;                                          # once in a frame
```

```cyrius
script = { source = "scripts/door.wasm", state = "closed" }               # in a level
```

```cyrius
# The script of an entity: the file `source`, a module as .wasm or as .wat, what it has to remember until the next
# time, in its own words, and whether it is told anything. The texts are its own, copied into memory of
# fl_allocator(). `run` is the KiranScriptRun of it that isn't over yet, and `left` the last look in which a message
# for it had to wait.
struct KiranScript { source: Str; state: Str; enabled: bool; run; left; }

# Gives its texts back, of one that no world has taken.
fn kiran_script_drop(s: *KiranScript): i64

# The script in this file, which is on and has nothing to remember. Returns 1, or 0 without memory.
fn kiran_script_init(s: *KiranScript, source: Str): i64

# Turns it off: it is told nothing. Set `enabled` to turn it on again.
fn kiran_script_disable(s: *KiranScript): i64

# Gives it something else to remember. Returns 1, or 0 without memory, and then it has what it had.
fn kiran_script_set_state(s: *KiranScript, state: Str): i64

# What a script or a game says: what happens, `kind`, and more about it, `payload`, both in their own words. `sender`
# and `target` are entities, or KIRAN_ENTITY_NONE. `name` is for all who are called so, in the place of a `target`, or
# 0. `kind` and `name` have 256 bytes each at the most. `by_script` is 1 for one that a script has sent; kiran sets it.
struct KiranScriptMessage { sender; target; kind: Str; payload: Str; name: Str; by_script; }

# Gives its texts back, of one that no list has taken.
fn kiran_script_message_drop(m: *KiranScriptMessage): i64

# One from nobody and for nobody yet. Returns 1, or 0 without memory.
fn kiran_script_message_init(m: *KiranScriptMessage, kind: Str, payload: Str): i64

# Says from whom it is, and for whom.
fn kiran_script_message_from(m: *KiranScriptMessage, entity): i64

fn kiran_script_message_to(m: *KiranScriptMessage, entity): i64

# Lets it be for all who are called so. Returns 1, or 0 without memory.
fn kiran_script_message_to_name(m: *KiranScriptMessage, name: Str): i64

# Messages one after the other: `count` of them at `at`, with room for `room`, and `bytes` in their texts.
struct KiranScriptList { at; count; room; bytes; }

# What a script can have. `timeout_ms` is for how long it works, but not by the clock: each millisecond is a million
# steps of the module, so that a script does the same on a slow machine. `max_memory` is in bytes, and `at_once` how
# many scripts run side by side.
struct KiranScriptConfig { timeout_ms; max_memory; at_once; }

# 16 ms, 16 MB, and four at once, or as many as there are cores without the game's own.
fn kiran_script_config_init(c: *KiranScriptConfig): i64

# Runs scripts. A resource of the world. `count` is how many have run in this frame, and `look` numbers the times that
# all messages are gone through. `jobs` are the threads that wait for them, made with the first one, `runs` a vec of
# those that run, in the order in which they were asked, `idle` one of the memories that wait for the next ones, and
# `bell` rings for each that is over. With `waits` a frame
# waits for its scripts. `hands` do what the commands say, and `told` has a bit for each command that nobody can do,
# once that was said. `lost` is how many messages were dropped since the log was last told so, at `lost_at`, in ms:
# those for scripts, and those for the game.
struct KiranScriptEngine {
    config: KiranScriptConfig; lists: i64[20]; count; look; jobs: KiranJobs; runs; idle; bell; waits: bool;
    hands: i64[_KIRAN_SCRIPT_COMMANDS]; told; ready; lost: i64[2]; lost_at: i64[2];
}

# One with these settings, or the usual ones for 0. Returns 1, or 0 without memory.
fn kiran_script_engine_init(e: *KiranScriptEngine, config: *KiranScriptConfig): i64

# Gives all of it back, of one that no world has taken. Scripts that haven't begun don't any more. Nobody waits for one
# that runs: a thread does that, for some seconds at the most, and gives the rest back then.
fn kiran_script_engine_drop(e: *KiranScriptEngine): i64

# Its settings.
fn kiran_script_engine_config(e: *KiranScriptEngine): *KiranScriptConfig

# Lets kiran_scripts_run wait for all that it has begun: then a script's answer has its effect in the same frame, and
# a game goes the same way every time. Each frame takes as long as its scripts do. For tests, and for recorded runs.
fn kiran_scripts_wait(e: *KiranScriptEngine, yes: bool): i64

# Lets a message of the game's own wait for the script that it is for, until kiran_scripts_run. It is taken over in any
# case. Returns 1, or 0 when 1024 wait already or 4 MB, when its `kind` or its `name` has more than 256 bytes, or
# without memory. One without a target is for nobody.
fn kiran_script_send(e: *KiranScriptEngine, m: *KiranScriptMessage): i64

# The same for one that a script has for the game.
fn kiran_script_push_outbox(e: *KiranScriptEngine, m: *KiranScriptMessage): i64

# Takes all that scripts have said to the game. What was taken before is given back. Returns how many there are now.
fn kiran_script_drain_outbox(e: *KiranScriptEngine): i64

# Number i of them, or 0 when there is none.
fn kiran_script_outbox(e: *KiranScriptEngine, i): *KiranScriptMessage

# Takes away all that waits for scripts, so that none of them is told. Returns how many there are now.
fn kiran_script_drain_inbox(e: *KiranScriptEngine): i64

# Number i of them, or 0 when there is none.
fn kiran_script_inbox(e: *KiranScriptEngine, i): *KiranScriptMessage

# How many scripts have run in this frame: whose answers have had their effect.
fn kiran_script_exec_count(e: *KiranScriptEngine): i64

# Begins to count anew. kiran_scripts_run does it by itself.
fn kiran_script_begin_frame(e: *KiranScriptEngine): i64

# Counts one more.
fn kiran_script_record_exec(e: *KiranScriptEngine): i64

# Tells the script of an entity that something happens to it. `Err` without an engine, for a `kind` with more than 256
# bytes, when too many messages wait or too much is in them (1024, and 4 MB), or without memory; and when as many wait
# for this entity already as there are free places, 512 when there are no others: the rest is for these.
fn kiran_script_tell(w: *KiranWorld, entity, kind: Str, payload: Str, err: *KiranError): Result

# A script as JSON: `Ok` with a Str in the memory of `al`.
fn kiran_script_to_json(s: *KiranScript, al, err: *KiranError): Result

# And back. Its `state` may be missing. `Err` with what is wrong, or without memory; then `s` has nothing.
fn kiran_script_from_json(s: *KiranScript, text: Str, err: *KiranError): Result

# A message as JSON. Its `target` is an entity, a name, or null.
fn kiran_script_message_to_json(m: *KiranScriptMessage, al, err: *KiranError): Result

# And back. `sender` and `target` may be missing, as in 1.1.0.
fn kiran_script_message_from_json(m: *KiranScriptMessage, text: Str, err: *KiranError): Result

# The settings as JSON.
fn kiran_script_config_to_json(c: *KiranScriptConfig, al, err: *KiranError): Result

# And back. `at_once` may be missing, as 1.1.0 doesn't have it.
fn kiran_script_config_from_json(c: *KiranScriptConfig, text: Str, err: *KiranError): Result
```

## script_answer

What a script is told, and what it may answer. Both are JSON: the one comes to its standard
input, the other from its standard output.

```cyrius
{"kind":"use","payload":"","sender":null,"entity":7,"name":"door","position":[1.0,0.0,0.0],
 "rotation":[0.0,0.0,0.0,1.0],"state":"closed"}
```

```cyrius
{"state":"open",
 "messages":[{"target":"lamp","kind":"on"}],
 "commands":[{"do":"turn","to":[0,1,0,90]},{"do":"play","what":"sounds/creak.wav"}]}
```

Each of the three may be missing. A message goes to an entity by its number, to all who have a name, or to the game
when it has no target. A command is for the script's own entity, and there are those of KiranScriptDo and no others:
an answer with anything else is refused as a whole. An answer that is no table, such as `open`, is the new state, as
in 1.1.0; and an empty one changes nothing.

```cyrius
# What a script can let its entity do. Append-only.
enum KiranScriptDo {
    # Be somewhere else: `by` [x, y, z] from where it is, or `to` a place, seen from the one that it hangs on.
    KIRAN_SCRIPT_MOVE = 0;
    # Be turned: `by` an axis and degrees, [0, 1, 0, 90], from how it is turned, or `to` that.
    KIRAN_SCRIPT_TURN = 1;
    # Make its sound, or the one in the file `what`.
    KIRAN_SCRIPT_PLAY = 2;
    # Say `what`.
    KIRAN_SCRIPT_SAY = 3;
    # Set `what` of its animations, so that a transition begins, or take it back with `on` false.
    KIRAN_SCRIPT_ANIMATE = 4;
    # Go away, with all that hang on it.
    KIRAN_SCRIPT_LEAVE = 5;
}

# A command. `numbers` are a place or an axis with degrees, `by` whether they are from how it is, `text` is what it
# has for `what`, or 0, and `on` what it says there.
struct KiranScriptCommand { what: KiranScriptDo; numbers: f64[4]; by: bool; text: Str; on: bool; }

# An answer: the new state, or 0 when it stays, `count` commands, and messages.
struct KiranScriptAnswer { state: Str; commands; count; messages: KiranScriptList; }

# Lets `call` do what there is to do for a command, a KIRAN_SCRIPT_*, in place of whoever did it before; 0 for nobody.
# It is a function `fn(world: *KiranWorld, entity, command: *KiranScriptCommand, err: *KiranError)` that returns 0, or
# the code that it has put into `err`. A game that has bodies moves and turns them here. Returns 0 without an engine,
# or when there is no such command.
fn kiran_script_handle(w: *KiranWorld, what, call): i64
```

## script_run

Runs scripts, beside the game: each is a process of its own, in kavach's sandbox, which has no
files and no network, a limit for its memory, and one for its steps. A thread waits for it. What it answers has its
effect in one of the next frames, in the order in which they were asked.

It takes some 6 ms, of which the module itself is the least, and four can run side by side. So a script is for what
happens now and then, and not for each frame of each entity.

kavach runs modules by the program `wasmtime`. On Linux it is one that is installed, on Windows a `wasmtime.exe`
beside the game; and kiran_script_runtime names another. Without any, everything here is there, and no script runs:
kiran_wasm_available says so.

```cyrius
# How many bytes the file of a script can have, 4 MB. One in C has some thousand, and one in Go three million. To make a
# program of it takes wasmtime some 160 times as much memory, and that isn't in the limits that a script has.
const KIRAN_SCRIPT_FILE_MOST = 4194304;

# A script that runs. `path` is where its module is, `input` what it is told, and the three limits are steps, bytes and
# milliseconds. `arena` is what kavach works in. With `reads` its answer is read as well. `state` is a _KIRAN_RUN_*.
# Once it is over, `done` is 1, and then the rest is there: how it has ended, what it has written, what of that is its
# answer, and what is wrong, in `why`. `failed` says that it hasn't run at all.
struct KiranScriptRun {
    entity; path; input: Str; steps; memory; patience; arena; bell; reads; state;
    done; code; out_of_time; says: Str; complains: Str; failed; answer: KiranScriptAnswer; why: KiranError;
}

# What came of a script: its exit code, 0 when all went well, whether it was stopped because it took too long, and
# what it has written to its output and as errors. The texts are in memory of fl_allocator().
struct KiranScriptResult { exit_code; timed_out: bool; output: Str; errors: Str; }

# Gives its texts back.
fn kiran_script_result_drop(r: *KiranScriptResult): i64

# Says which `wasmtime` runs the scripts of this program, in all worlds: one that a game brings along. `path` counts
# from the folder that the program is in, unless it begins at a root; 0 takes the name back. It comes before
# kiran_scripts_start. The file is looked at once and held open: what was looked at is what runs, whatever takes its
# place. `Err` when it is no program that can be run, and then no other one takes its place.
fn kiran_script_runtime(path: Str, err: *KiranError): Result

# Whether scripts can run here: with a `wasmtime` that is installed, or that the game brings along.
fn kiran_wasm_available(e: *KiranScriptEngine): i64

# Runs the module in this file by itself, gives it `input`, which may be 0, and waits until it is over. `Ok` with what
# came of it in `out`, which can still be a failure: look at its `exit_code`. A module that has used up its steps or
# its memory was stopped, and has one that isn't 0. Of an `output` with more than 1 MB the beginning is there. `Err`
# when there is no such file, when it has more than KIRAN_SCRIPT_FILE_MOST bytes, or is outside of the working
# directory, when no script can run here, when it is no module, or without memory.
fn kiran_script_exec(e: *KiranScriptEngine, path: Str, input: Str, out: *KiranScriptResult, err: *KiranError): Result

# A frame of all scripts, once when all else has moved: those that are over have their effect, and each entity that a
# message waits for has its script told. A script that runs keeps the next message for its entity waiting, and all
# others go on. What scripts say to each other is told in the next frame.
#
# `Ok` with how many scripts have had their effect, 0 without an engine; what is wrong with one is told in the log.
fn kiran_scripts_run(w: *KiranWorld, err: *KiranError): Result

# Gives a world its scripts, by these settings or the usual ones for 0, and lets levels say who has one from then on.
# So it comes before any level is spawned. It takes the place of an earlier one, whose scripts that still run have no
# effect any more. `Ok`, or `Err` without memory.
# Whether scripts can run here is another question: kiran_wasm_available.
fn kiran_scripts_start(w: *KiranWorld, config: *KiranScriptConfig, err: *KiranError): Result
```
