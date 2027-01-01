# kiran-net.cyr

dist/kiran-net.cyr: several machines and one world. It goes behind the core and majra-relay.cyr.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## net

Several machines and one world: who this one is, the messages between them, and the lists in which they
wait. net_line.cyr carries them from one machine to another, and net_share.cyr keeps the worlds in step; a game that
has a connection of its own takes them out of one list and puts them into the other by itself.

```cyrius
kiran_net_start(world, str_from("anna"), KIRAN_NET_CLIENT, &err)?;
var n: *KiranNetState = kiran_resource_mut<KiranNetState>(world);
...
kiran_net_tell(n, 0, str_from("chat"), KIRAN_ENTITY_NONE, str_from("hello"), &err)?;     # to all
...
var many = kiran_net_drain_inbox(n);                       # what has come
for (var i = 0; i < many; i += 1) {
    var e: *KiranNetEvent = kiran_net_as_event(kiran_net_inbox(n, i));
    if (e != 0) { say(e.node_id, e.payload); }
}
```

A message is looked at before it gets into a list: the limits below hold for all, wherever they come from.

```cyrius
# Who a machine is. Append-only.
enum KiranNetRole {
    # Its world is the true one.
    KIRAN_NET_SERVER = 0;
    # It says what its player does, and is told how the world is.
    KIRAN_NET_CLIENT = 1;
}

# Whether a message is sent again until it has arrived. Append-only.
enum KiranReliability { KIRAN_NET_UNRELIABLE = 0; KIRAN_NET_RELIABLE = 1; }

# What a message is. Append-only.
enum KiranNetKind {
    # Where everybody is: a KiranStateSnapshot.
    KIRAN_NET_SNAPSHOT = 0;
    # Where those are who have moved, and who is gone: a KiranStateDelta.
    KIRAN_NET_DELTA = 1;
    # What a player does: a KiranInputMessage.
    KIRAN_NET_INPUT = 2;
    # Somebody has come, or has gone: a KiranNetWho.
    KIRAN_NET_JOIN = 3;
    KIRAN_NET_LEAVE = 4;
    # Anything else that a game has to say: a KiranNetEvent. It is not in 1.1.0.
    KIRAN_NET_EVENT = 5;
}

# Where an entity is and how it is turned, seen from the one that it hangs on, and whose it is, or 0 for nobody's.
# `rotation` is not in 1.1.0.
struct KiranEntityState { entity_id; position: HVec3f; rotation: HQuatf; owner: Str; }

# Where `count` entities were at a tick of the server.
struct KiranStateSnapshot { tick; entities: *KiranEntityState; count; }

# What is different at `tick` from how it was at `base_tick`: `count` entities that are new, have moved or belong to
# somebody else, and the ids of `gone_count` that aren't there any more. The last two are not in 1.1.0.
struct KiranStateDelta { base_tick; tick; entities: *KiranEntityState; count; gone: *i64; gone_count; }

# What the player at a machine does at a tick, in the game's own words.
struct KiranInputMessage { node_id: Str; tick; payload: Str; }

# Who has come or gone. Nobody has looked whether they are who they say: that is for the game.
struct KiranNetWho { node_id: Str; }

# Who says something, about what, and about which entity, or KIRAN_ENTITY_NONE.
struct KiranNetEvent { node_id: Str; topic: Str; entity_id; payload: Str; }

# A message. `who` is to whom it goes, or from whom it has come over the connection, and 0 for all, or for one whose
# way kiran doesn't know. The rest is for the calls below.
struct KiranNetMessage { kind: KiranNetKind; who: Str; body: i64[6]; }

# Messages one after the other: `count` of them at `at`, with room for `room`, and about how many bytes they take.
struct KiranNetList { at: *KiranNetMessage; count; room; bytes; }

# This machine: its name, what it is, the ticks that it has counted, and who else is there. `reads` is how often the
# game has taken what has come. A resource of the world.
# `line` is its connection and `level` what the connection needs of a level; both are net_line.cyr's.
struct KiranNetState {
    node_id: Str; role: KiranNetRole; tick; peers; reads;
    relay; out: KiranNetList; sent: KiranNetList; got: KiranNetList; read: KiranNetList;
    line; keys;
}

# Whose an entity is, by the name of their machine. Only what they say moves it.
struct KiranNetOwner { node_id: Str; }

# What all machines see of an entity. `prefab` is what the others build it from when they don't have it, or 0; `key`
# says which one of a level it is, the same number on every machine, or 0; and `there` is its id on the server, where
# this machine isn't that one.
struct KiranReplicated { prefab: Str; key; there; }

# Gives its text back, of one that no world has taken.
fn kiran_net_owner_drop(o: *KiranNetOwner): i64

# The same for what is shared.
fn kiran_replicated_drop(r: *KiranReplicated): i64

# Somebody's. Returns 1, or 0 without memory.
fn kiran_net_owner_init(o: *KiranNetOwner, node_id: Str): i64

# Shared, and built from no prefab.
fn kiran_replicated_init(r: *KiranReplicated): i64

# Gives back what a snapshot has, of one that no message has taken over.
fn kiran_snapshot_drop(s: *KiranStateSnapshot): i64

# The same for what has changed.
fn kiran_delta_drop(d: *KiranStateDelta): i64

# The same for an input.
fn kiran_input_message_drop(m: *KiranInputMessage): i64

# The snapshot in a message, or 0 when it is something else; and so on for the other kinds.
fn kiran_net_as_snapshot(m: *KiranNetMessage): *KiranStateSnapshot

# What has changed.
fn kiran_net_as_delta(m: *KiranNetMessage): *KiranStateDelta

# What a player does.
fn kiran_net_as_input(m: *KiranNetMessage): *KiranInputMessage

# Who comes or goes: its `kind` says which.
fn kiran_net_as_who(m: *KiranNetMessage): *KiranNetWho

# What a game says.
fn kiran_net_as_event(m: *KiranNetMessage): *KiranNetEvent

# Makes `m` a message of this kind from the snapshot, the input or whatever it is at `body`, which it takes over.
fn kiran_net_message(m: *KiranNetMessage, kind, body): i64

# One that somebody has come, KIRAN_NET_JOIN, or gone, KIRAN_NET_LEAVE. Returns 1, or 0 without memory.
fn kiran_net_message_who(m: *KiranNetMessage, kind, node_id: Str): i64

# One with what the player at `node_id` does at a tick. Returns 1, or 0 without memory.
fn kiran_net_message_input(m: *KiranNetMessage, node_id: Str, tick, payload: Str): i64

# One with something else that `node_id` says. Returns 1, or 0 without memory.
fn kiran_net_message_event(m: *KiranNetMessage, node_id: Str, topic: Str, entity, payload: Str): i64

# Gives back what a message has, of one that no list has taken.
fn kiran_net_message_drop(m: *KiranNetMessage): i64

# Lets a message go out, which is taken over in any case. Returns 1, or 0 when 4096 wait already, or without memory;
# then it is given back. A list that nobody empties is that of a game whose connection has stopped.
fn kiran_net_send(n: *KiranNetState, m: *KiranNetMessage): i64

# Takes all that is to go out, for a game with a connection of its own. Those that were taken before are given back.
# Returns how many there are now.
fn kiran_net_drain_outbox(n: *KiranNetState): i64

# Number i of them, or 0 when there is none. Its `who` says to whom it goes, 0 for all.
fn kiran_net_outbox(n: *KiranNetState, i): *KiranNetMessage

# Takes a message that has come, which is taken over in any case. Returns 1, or 0 when it is given back: because
# something in it is beyond the limits, because 4096 or about 64 MB wait already, or without memory. Entities whose
# place or turn is no number are taken out of it.
#
# Whether somebody is who they say isn't looked at here: with kiran's own connection it is.
fn kiran_net_receive(n: *KiranNetState, m: *KiranNetMessage): i64

# Takes all that has come. Those that were taken before are given back. Returns how many there are now.
fn kiran_net_drain_inbox(n: *KiranNetState): i64

# Number i of them, or 0 when there is none. Its `who` says from whom it has come.
fn kiran_net_inbox(n: *KiranNetState, i): *KiranNetMessage

# Says something to all others, or only to `to`, a machine's name. A server tells it to every player, and a player
# only to the server, which can pass it on. It arrives once, and in the order in which it is said. `topic` is up to
# 256 bytes that say what it is about, and `payload` up to 1 MB. `entity` is whom it is about, by this world's id,
# which the others get as theirs, or KIRAN_ENTITY_NONE. `Err` for a text that is too long, when too many wait, or
# without memory.
fn kiran_net_tell(n: *KiranNetState, to: Str, topic: Str, entity, payload: Str, err: *KiranError): Result

# Says what the player at this machine does, at the tick that it is at. See kiran_net_tell.
fn kiran_net_input(n: *KiranNetState, payload: Str, err: *KiranError): Result

# This machine by its name, and what it is. Nobody else is there. Returns 1, or 0 without memory.
fn kiran_net_state_init(n: *KiranNetState, node_id: Str, role): i64

# A server, and a client.
fn kiran_net_server(n: *KiranNetState, node_id: Str): i64

fn kiran_net_client(n: *KiranNetState, node_id: Str): i64

# Gives all of it back, of one that no world has taken, and ends its connection. Whoever has listened to its relay has
# read all of it by then, and gives back what they listened with (relay_msg_release, chan_free).
fn kiran_net_state_drop(n: *KiranNetState): i64

# Counts another machine in, by its name, once. kiran's own connection does so by itself. Returns 1, or 0 without
# memory.
fn kiran_net_add_peer(n: *KiranNetState, peer: Str): i64

# And out again.
fn kiran_net_remove_peer(n: *KiranNetState, peer: Str): i64

# How many others there are, and the name of number i, or 0 when there is none.
fn kiran_net_peer_count(n: *KiranNetState): i64

fn kiran_net_peer(n: *KiranNetState, i): Str

# Counts one tick on. kiran_net_step does so by itself.
fn kiran_net_advance_tick(n: *KiranNetState): i64

# Whether this machine is the server, and whether it is a client.
fn kiran_net_is_server(n: *KiranNetState): i64

fn kiran_net_is_client(n: *KiranNetState): i64

# majra's relay, by which parts of one program tell each other something: it numbers messages, and gives each to all
# who listen (relay_subscribe). It is made when it is asked for the first time. What it is told stays in this program;
# for other machines there is kiran_net_tell. 0 without memory.
fn kiran_net_relay(n: *KiranNetState): i64

# Gives something to all who listen to that relay. Topic and payload have to stay until all of them have read it.
# Returns its number, from 1 on, or 0 without memory.
fn kiran_net_broadcast_via_relay(n: *KiranNetState, topic: cstring, payload): i64
```

## net_text

Messages as JSON, and back. What comes from another machine is read strictly, as in 1.1.0: every
field has to be there, once, and of its kind, or the whole message is refused. The JSON that the compiler generates
would take a field that is missing for 0 (ADR 022).

```cyrius
var t, text = kiran_net_message_to_json(&m, al, &err);     # {"PlayerJoin":{"node_id":"anna"}}
kiran_net_message_from_json(&m, text, &err)?;
```

A component of the game's own goes the same way as the text of an event:

```cyrius
#derive(Serialize)
struct Health { left; most; }
fn health_to_json(h: *Health, al, err: *KiranError): Result {
    return kiran_net_json_write(h, &Health_to_json_a, al, err);
}
fn health_from_json(h: *Health, text: Str, err: *KiranError): Result {
    return kiran_net_json_read<Health>(h, text, &Health_from_json_str, &Health_to_json_a, err);
}
```

```cyrius
const KIRAN_NET_ROLE_NAMES = "Server, Client";

const KIRAN_RELIABILITY_NAMES = "Unreliable, Reliable";

# A message as JSON: `Ok` with a Str in the memory of `al`, or `Err` without memory. Its `who` isn't in it. A place
# that is no number is `null`, and nobody takes that.
fn kiran_net_message_to_json(m: *KiranNetMessage, al, err: *KiranError): Result

# What is in a message of this kind by itself: a snapshot, a delta or an input.
fn kiran_net_body_to_json(kind, body, al, err: *KiranError): Result

# Makes `m` the message that a JSON text says. `Err` with what is wrong, or without memory; then `m` has nothing that
# has to be given back. What is too much or too long for a message is refused later, by kiran_net_receive.
fn kiran_net_message_from_json(m: *KiranNetMessage, text: Str, err: *KiranError): Result

# The same for what such a message has by itself: a snapshot, a delta or an input, by its kind, into `body`.
fn kiran_net_body_from_json(kind, body, text: Str, err: *KiranError): Result

# Whose an entity is as JSON: the name.
fn kiran_net_owner_to_json(o: *KiranNetOwner, al, err: *KiranError): Result

# And back.
fn kiran_net_owner_from_json(o: *KiranNetOwner, text: Str, err: *KiranError): Result

# A component of an entity as JSON, for the payload of an event. `write` is a function `fn(value: *T, al, err:
# *KiranError): Result` such as kiran_sound_to_json, or one of the game's own, see above. `Ok` with a Str in the
# memory of `al`, or with 0 when the entity has no such component; `Err` for what `write` fails with.
fn kiran_net_component_to_json<T: KiranComponent>(w: *KiranWorld, entity, write, al, err: *KiranError): Result

# Gives an entity the component that a JSON text says. `read` is a function `fn(value: *T, text: Str, err:
# *KiranError): Result` such as kiran_sound_from_json. `Err` for what `read` fails with, for an entity that isn't
# there, or without memory; then the entity has what it had.
fn kiran_net_component_from_json<T: KiranComponent>(w: *KiranWorld, entity, read, text: Str,
  err: *KiranError): Result

# A value as JSON by the writer that the compiler has generated, `T_to_json_a`: `Ok` with a Str in the memory of `al`.
fn kiran_net_json_write(value, write, al, err: *KiranError): Result

# Reads a value by the reader that the compiler has generated, `T_from_json_str`, but strictly: what it has read is
# written again, by `T_to_json_a`, and has to say the same. So a field that is missing, stands twice, is of another
# kind or too large for what it goes into is refused, wherever it is. More than the type has is passed over. `Err`
# with nothing in `value`.
#
# Texts in the value are not in memory of fl_allocator(), and are never given back: for a type that owns texts, write
# a reader that copies them. UPSTREAM(L58) — the generated reader has no way to say where its memory comes from, so
# what it takes, about as much as the value, is given back only as long as the program has started no thread.
fn kiran_net_json_read<T>(value: *T, text: Str, read, write, err: *KiranError): Result
```

## net_sync

Where everybody is, for other machines: snapshots, what has changed between two, who is near enough
to be told of, going smoothly from one place to the next, what a machine has foretold, and whose clock is how far
off.

net_share.cyr does all of this by itself for what is shared. These are the parts, as 1.1.0 has them, for a game with
a connection of its own whose machines have the same entities under the same ids:

```cyrius
kiran_snapshot_build(world, tick, &ids, many, &now, &err)?;              # on the server
kiran_delta_build(&before, &now, &changed, &err)?;
...
kiran_delta_apply(world, &changed);                                      # on the others
```

A place is that of a KiranTransform: seen from the one that the entity hangs on.

```cyrius
# A ball: only what is in it is told to somebody.
struct KiranInterestArea { center: HVec3f; radius: f32; }

# One around (x, y, z), this far in all directions.
fn kiran_interest_area_init(a: *KiranInterestArea, x: f32, y: f32, z: f32, radius: f32): i64

# Whether a place is in it, or on its edge, exactly. With a radius below 0 nothing is.
fn kiran_interest_area_contains(a: *KiranInterestArea, p: *HVec3f): i64

# Where the `many` entities at `ids` are, into `out`: those that are alive, and whose place is a number. `Ok` with how
# many that are, or `Err` without memory. One message has 10000 at the most: more than that is for several, for
# instance with kiran_snapshot_build_near.
fn kiran_snapshot_build(w: *KiranWorld, tick, ids: *i64, many, out: *KiranStateSnapshot, err: *KiranError): Result

# The same for those of them that are in an area.
fn kiran_snapshot_build_near(w: *KiranWorld, tick, ids: *i64, many, area: *KiranInterestArea,
  out: *KiranStateSnapshot, err: *KiranError): Result

# Whether two states say the same.
fn kiran_state_same(a: *KiranEntityState, b: *KiranEntityState): i64

# What is different in `new` from `old`, into `out`: those who are new, have moved or belong to somebody else, and who
# is gone. `Ok` with how many of the former there are, or `Err` without memory.
fn kiran_delta_build(old: *KiranStateSnapshot, new: *KiranStateSnapshot, out: *KiranStateDelta,
  err: *KiranError): Result

# Puts everybody to where a snapshot says, at once. Who isn't in this world, or has no KiranTransform, is passed over.
fn kiran_snapshot_apply(w: *KiranWorld, s: *KiranStateSnapshot): i64

# The same for what has changed. Who is gone goes here as well, with all that hang on them.
fn kiran_delta_apply(w: *KiranWorld, d: *KiranStateDelta): i64

# On the way from `previous` to `target`, and as much of it as `alpha` says is done, from 0 to 1; and the same for how
# somebody is turned, which is not in 1.1.0. `part` is `alpha` without any error.
struct KiranNetInterpolation {
    previous: HVec3f; target: HVec3f; alpha: f32; previous_turn: HQuatf; target_turn: HQuatf; part: KiranSum32;
}

# In the middle, and there already.
fn kiran_net_interpolation_init(i: *KiranNetInterpolation): i64

# Sends it from where it is now to another place, and turns it.
fn kiran_net_interpolation_target(i: *KiranNetInterpolation, to: *HVec3f, turn: *HQuatf): i64

# Goes on by this part of the way: the time that has passed, by the time that all of it takes. Below 0 or no number is
# 0.
fn kiran_net_interpolation_advance(i: *KiranNetInterpolation, dt: f32): i64

# Whether it is there.
fn kiran_net_interpolation_is_complete(i: *KiranNetInterpolation): i64

# Where it is now, into `out`.
fn kiran_net_interpolation_current(i: *KiranNetInterpolation, out: *HVec3f): i64

# How it is turned now, into `out`: the two turns mixed, the shorter way round, and made as long as 1. For up to 20
# degrees that is less than a hundredth of a degree from turning evenly.
fn kiran_net_interpolation_turn(i: *KiranNetInterpolation, out: *HQuatf): i64

# Sends everybody with a KiranNetInterpolation to where a snapshot says, smoothly: kiran_interpolation_step brings
# them there. Who was there already begins from where the KiranTransform is.
fn kiran_snapshot_apply_smoothly(w: *KiranWorld, s: *KiranStateSnapshot): i64

# Brings everybody who is on the way this part of it further. Who is there stays where they are, whatever moves them.
fn kiran_interpolation_step(w: *KiranWorld, dt: f32): i64

# Where somebody was at a tick, and how turned, by what their own machine has thought.
struct KiranPredicted { position: HVec3f; rotation: HQuatf; tick; }

# The last ones, `most` of them at the most: `count`, the oldest at `first`, in a ring of `room`. A component.
struct KiranPredictionBuffer { at; first; count; room; most; }

# None yet, and up to `most`. With 0 it never has one.
fn kiran_prediction_init(b: *KiranPredictionBuffer, most): i64

# Gives its memory back, of one that no world has taken.
fn kiran_prediction_drop(b: *KiranPredictionBuffer): i64

# Remembers where somebody is at a tick. The oldest one goes for it when there are as many as there can be. Returns 1,
# or 0 without memory or when it can have none.
fn kiran_prediction_record(b: *KiranPredictionBuffer, position: *HVec3f, tick): i64

# Where they were at a tick, into `out`. If that was said more than once, the last time counts. Returns 1, or 0 when
# nothing is known of it.
fn kiran_prediction_at(b: *KiranPredictionBuffer, tick, out: *HVec3f): i64

# Whether what the server says of a tick is farther from what was foretold than `threshold`. Returns 1 with how far
# that is in `out`, without an end when what was foretold is no number; and 0 when it is near enough, when nothing is
# known of the tick, or when what the server says is no number.
fn kiran_prediction_check(b: *KiranPredictionBuffer, server: *HVec3f, tick, threshold: f32, out: *f32): i64

# Forgets all before a tick.
fn kiran_prediction_discard_before(b: *KiranPredictionBuffer, tick): i64

# How many there are.
fn kiran_prediction_count(b: *KiranPredictionBuffer): i64

# How far the server's clock is ahead of this one, and how long a message goes there and back, both in milliseconds
# and as the mean of `samples` measurements of which the last ones count most. The last two are the same with more
# digits.
struct KiranClockSync { offset_ms: f64; rtt_ms: f64; samples; offset: KiranWide; rtt: KiranWide; }

# Nothing measured yet, as if both clocks were the same.
fn kiran_clock_sync_init(c: *KiranClockSync): i64

# Takes a measurement: a question was sent at `sent` by this machine's clock, the server answered at `server` by its
# own, and the answer came at `received`. It is taken that both ways have lasted the same. Returns 1, or 0 for one
# that is passed over: when it has come before it was sent, or a time is no number.
fn kiran_clock_sync_sample(c: *KiranClockSync, sent: f64, server: f64, received: f64): i64

# A time of this machine by the server's clock, and one of the server's by this one.
fn kiran_clock_sync_there(c: *KiranClockSync, local: f64): f64

fn kiran_clock_sync_here(c: *KiranClockSync, server: f64): f64
```

## net_channel

Messages that have to arrive, over a connection that loses some: they are numbered, kept until the
other side says that it has them, and handed on there once and in their order. kiran's own connection does so by
itself; this is for a game that has another one.

```cyrius
var t, m = kiran_channel_send(&c, &message, KIRAN_NET_RELIABLE, &err)?;       # and off it goes
kiran_channel_ack(&c, number);                                                # the other side has it
for (var i = 0; i < kiran_channel_pending_count(&c); i += 1) { ... }          # those go once more
...
if (kiran_channel_take(&c, &tagged) >= 0) { tell_that_it_is_here(number); }   # on the other side
while (kiran_channel_next(&c, &tagged) == 1) { ... }
```

Each of the others needs a channel of its own: all begin to count with 1.

```cyrius
# A message with its number, and whether it has to arrive.
struct KiranTaggedMessage { message: KiranNetMessage; reliability: KiranReliability; sequence; }

# One end of a connection. `pending` are the messages that the other side hasn't told of, and `waiting` those that
# have come before their turn, both vecs of KiranTaggedMessages in the order of their numbers. `seen` are the
# `seen_count` highest numbers that have come, in their order; those below `floor` count as if they had. `last` is the
# last message that need not arrive.
struct KiranReliableChannel {
    numbers: i64[2]; pending; last; seen: *i64; seen_count; seen_room; floor; waiting; next;
}

# Gives back what it has, of one that nobody has taken over.
fn kiran_tagged_message_drop(m: *KiranTaggedMessage): i64

# One that nothing has gone through yet. Returns 1, or 0 without memory.
fn kiran_channel_init(c: *KiranReliableChannel): i64

# Gives all of it back.
fn kiran_channel_drop(c: *KiranReliableChannel): i64

# Numbers a message, which is taken over in any case, and gives it back to be sent: `Ok` with a *KiranTaggedMessage.
# One that is KIRAN_NET_RELIABLE stays until kiran_channel_ack, and any other until the next one. Each kind has
# numbers of its own, from 1 on, so that the other side knows whether it lacks one that has to arrive. `Err` without
# memory.
#
# Whoever never tells what they have makes this grow: look at kiran_channel_pending_count, and let them go.
fn kiran_channel_send(c: *KiranReliableChannel, m: *KiranNetMessage, reliability, err: *KiranError): Result

# The other side has this one: it need not be sent again.
fn kiran_channel_ack(c: *KiranReliableChannel, sequence): i64

# Number i of those that the other side hasn't told of, in the order in which they were sent, or 0.
fn kiran_channel_pending(c: *KiranReliableChannel, i): *KiranTaggedMessage

# How many of them there are.
fn kiran_channel_pending_count(c: *KiranReliableChannel): i64

# Whether the message of this number is a new one, and not one that has come before. The 16384 highest numbers are
# remembered, or as many as there is memory for; what is below them counts as having come. This says nothing of the
# order: for that, use kiran_channel_take in its place.
fn kiran_channel_receive(c: *KiranReliableChannel, sequence): i64

# Forgets the numbers below this one. From then on they count as having come.
fn kiran_channel_trim(c: *KiranReliableChannel, least): i64

# Takes a message that has come, which it takes over in any case. Returns 1 for a new one, 0 for one that has come
# before, and in both cases the other side is to be told that it is here; or -1 when it can't be kept, because 4096
# wait already or without memory. Then nobody is told, and it comes again. A message that need not arrive is new, and
# has its turn at once.
fn kiran_channel_take(c: *KiranReliableChannel, m: *KiranTaggedMessage): i64

# The next message whose turn it is, which is the caller's from then on, into `out`. Returns 1, or 0 when one before
# the next is still missing, or there is none.
fn kiran_channel_next(c: *KiranReliableChannel, out: *KiranTaggedMessage): i64

# A message with its number as JSON: `Ok` with a Str in the memory of `al`.
fn kiran_tagged_message_to_json(m: *KiranTaggedMessage, al, err: *KiranError): Result

# And back, as strictly as kiran_net_message_from_json.
fn kiran_tagged_message_from_json(m: *KiranTaggedMessage, text: Str, err: *KiranError): Result
```

## net_wire

What packets go through: UDP over IPv4, and whatever else a game has.

UDP loses packets, brings them twice or in another order; net_line.cyr lives with that. So does it with anything
else that says how to send and receive a packet of up to 1200 bytes, a KiranWire: tests have one that loses as many
as they like, with a clock of their own.

```cyrius
# A way for packets. `whom` is a number above 0 by which it knows another machine; what it means is its own affair.
trait KiranWire {
    # The time in nanoseconds, by a clock that never goes back.
    fn wire_now(self): i64;
    # Sends n bytes to somebody, or loses them. It never waits.
    fn wire_send(self, whom, p, n): i64;
    # Takes the next packet that has come, up to `room` bytes, to p, and says from whom it is. Returns how long it is;
    # 0 for one that is passed over, because it was longer or something was wrong with it; or -1 when none is there.
    fn wire_receive(self, p, room, whom: *i64): i64;
    # Ends it, and gives back what it has. It isn't used afterwards.
    fn wire_close(self): i64 { return 0; }
}

# UDP: a socket, and the one machine that it is for, or 0 for all that come.
struct KiranUdp { socket; whom; }

# Listens on a port of all addresses of this machine; port 0 lets the system choose one. `Ok` with a *KiranUdp, or
# `Err` when the port is taken or the system doesn't let it.
fn kiran_udp_listen(port, err: *KiranError): Result

# Talks with one other machine, by its name or its address, such as "192.168.1.5". `Ok` with a *KiranUdp, or `Err`
# when there is no such name; whether anybody is there shows later. Finding a name can take up to 5 seconds.
fn kiran_udp_connect(host: cstring, port, err: *KiranError): Result

# The port that it has on this machine, or 0.
fn kiran_udp_port(u: *KiranUdp): i64
```

## net_line

Kiran's own connection between machines: one listens, the others connect, and packets go to and fro.

```cyrius
kiran_net_listen(world, 7777, &err)?;                      # on one machine
kiran_net_connect(world, "192.168.1.5", 7777, &err)?;      # on the others
...
kiran_net_step(world, dt, &err)?;                          # on all, once in a frame, when all have moved
```

Messages arrive once and in their order: what gets lost is sent again. Where somebody is isn't sent again, as the
next packet says it anew. Nothing is secret, and nobody shows a password: whoever knows the address can come, and
the game decides who may stay. What a stranger sends costs next to nothing: they have a place only once they have
shown that they get what is sent to the address that they claim to have, and until then the answer is shorter than
the question.

A packet begins with a mark, its kind and a number that only the two sides know, and has up to 1200 bytes, so that
no network cuts it. All numbers in it have their lowest byte first.

```cyrius
# How things are with the connection. Append-only.
enum KiranNetStatus {
    # There is none.
    KIRAN_NET_OFF = 0;
    # This is the server, and others can come.
    KIRAN_NET_LISTENS = 1;
    # The server hasn't answered yet.
    KIRAN_NET_CONNECTS = 2;
    # It is there.
    KIRAN_NET_CONNECTED = 3;
    # It is over: kiran_net_reason says why.
    KIRAN_NET_ENDED = 4;
}

# Why one is over. Append-only.
enum KiranNetEnd {
    KIRAN_NET_END_NONE = 0;
    # There are as many as there can be.
    KIRAN_NET_END_FULL = 1;
    # The other side has another version of kiran, whose packets are others.
    KIRAN_NET_END_VERSION = 2;
    # The game has sent them away.
    KIRAN_NET_END_DISMISSED = 3;
    # The other side has closed it.
    KIRAN_NET_END_CLOSED = 4;
    # Nothing has come from there for 10 seconds.
    KIRAN_NET_END_SILENT = 5;
    # What came from there was no packet of kiran's, although it seemed to be one.
    KIRAN_NET_END_BROKEN = 6;
    # They take less than is sent to them, or there was no memory for it.
    KIRAN_NET_END_SLOW = 7;
}

# A piece of a note: in what packet it was last, when, how often it was sent, how many bytes it has, and whether it is
# the last one of its note. The bytes lie behind it.
struct KiranNetPiece { packet; sent; tries; len; last; }

# Another machine. `id` is the number of the connection and `nonce` the one that they have said hello with. `heard`
# and `said` are when something came last and went last.
#
# `number` is that of the last packet to them, `times` when each of the last ones went, `arrived` whether it is there,
# and `top` the highest one that is. `got` is the highest number that has come from them, bit k of `bits` whether
# got - 1 - k has, `got_at` when it came, and `owes` whether they have to be told. `trip` is how long a packet needs
# there and back, and `swing` by how much that differs.
#
# The pieces for them are numbered: those from `first` on aren't all there, those from `begun` on were never sent, and
# the next new one is number `next`. They lie in `pieces`, a ring of `room`, and wait with `waits` bytes in all.
# `in_next` is the piece from them that comes next, `slots` those that came before their turn, and `note` what there
# is of the note that they are part of. It is `whole` once all of it is there and it couldn't be taken yet.
#
# `ready` is the tick up to which it is known here what they have done, and `done` the one up to which the game has
# taken it: all of it once it has read as often as `waits_for` says. `ends` is a KIRAN_NET_END_* once they have to go,
# `told_at` when something was last said about them, and `refused` how many messages weren't taken since.
#
# `known` is 1 once a packet with data has come from them, and all others know that they are here. `anew` is when they
# have come in place of one from the same address and port, or 0. `took` is how many of their pieces were read in this
# step, and `logged` whether the log says that they have come. `arena` is the line's. The rest is net_share.cyr's.
struct KiranPeer {
    whom; id; nonce; name: Str; heard; said;
    number; times: i64[_KIRAN_SENT]; arrived: u8[_KIRAN_SENT]; top; got; bits; got_at; owes; trip; swing;
    pieces: *i64; room; first; begun; next; waits;
    in_next; slots: i64[_KIRAN_PIECES]; note; note_len; note_room; whole;
    ready; done; waits_for; ends; told_at; refused; known; anew; took; logged; arena: *i64;
    greeted; shown; shown_room; cursor; round; area: *KiranInterestArea;
}

# The connection of this machine. `most` is how many can come, and `every` the time between two rounds of places,
# whose next one is at `next_round`. A server has a `hidden` number for its proofs, and in `used` those of this minute,
# `minute`, and of the last one with which somebody has come: two maps, or 0. `came` have come since `second`, and
# `hellos` were looked at in this step. `lines` are the last addresses that the log had a line about, each at the time
# in `line_at`.
#
# A client has asked with `nonce` since `began`, last at `asked`, and has `proof` from the server at `whom`. `clock`
# compares its clock with the server's. `arena` is for one message at a time, see _kiran_arena_again. The rest is
# net_share.cyr's.
struct KiranNetLine {
    wire: dyn KiranWire; open; status: KiranNetStatus; reason: KiranNetEnd; peers; most; every; next_round;
    hidden: i64[2]; used: i64[2]; minute; second; came; hellos;
    lines: i64[_KIRAN_LINES]; line_at: i64[_KIRAN_LINES]; line_next;
    whom; nonce; proof; began; asked; clock: KiranClockSync; now;
    table; table_room; ids; count; ids_room; looks; guests; list; hangs; near: f32;
    taken: u8[1504]; packet: u8[1200]; arena: i64[1];
}

# Lets others come, on this port of this machine. It is the server: its world is the true one. A machine that has no
# name yet, by kiran_net_start, is called "server". `Err` when the port is taken, for a name that kiran_net_start
# wouldn't take, or without memory; then it has no connection.
fn kiran_net_listen(w: *KiranWorld, port, err: *KiranError): Result

# The same over any other way for packets, which is taken over in any case.
fn kiran_net_listen_over(w: *KiranWorld, wire: dyn KiranWire, err: *KiranError): Result

# Connects with the machine that listens there. A machine that has no name yet is called "player", and one whose name
# somebody has already gets a number behind it. This returns at once: kiran_net_status says what comes of it. `Err`
# when there is no such machine, for a name that kiran_net_start wouldn't take, or without memory.
fn kiran_net_connect(w: *KiranWorld, host: cstring, port, err: *KiranError): Result

# The same over any other way for packets, which is taken over in any case, to whom it knows as `whom`.
fn kiran_net_connect_over(w: *KiranWorld, wire: dyn KiranWire, whom, err: *KiranError): Result

# Ends the connection, and tells the others. What they have built here stays, until this machine connects again.
fn kiran_net_close(w: *KiranWorld): i64

# How things are with it, a KIRAN_NET_*.
fn kiran_net_status(n: *KiranNetState): i64

# Why it is over, a KIRAN_NET_END_*.
fn kiran_net_ended(n: *KiranNetState): i64

# The same in words, or "".
fn kiran_net_reason(n: *KiranNetState): cstring

# Lets up to `players` come, 16 when nothing is said. Who is there already stays.
fn kiran_net_set_most(n: *KiranNetState, players): i64

# Sends places so many times a second, 30 when nothing is said, from 1 to 1000. It is told to who comes from then on.
fn kiran_net_set_rate(n: *KiranNetState, times): i64

# How many milliseconds a packet needs to somebody and back, or -1 when they aren't there.
fn kiran_net_ping(n: *KiranNetState, name: Str): f64

# The server's time in milliseconds, which is about the same on all machines: what has to happen everywhere at once
# goes by it. 0 without a connection.
fn kiran_net_time(n: *KiranNetState): f64

# Sends somebody away, at the end of the next step. Returns 0 when they aren't there.
fn kiran_net_dismiss(n: *KiranNetState, name: Str): i64

# A step of the network, once in each frame of a game, when all have moved: it sends what there is to send, takes what
# has come, and lets everybody who is shared go on to where they are by now. `dt` is how many seconds have passed
# since the last one. Then the tick counts one on.
#
# What the others have said is there afterwards: kiran_net_drain_inbox. `Ok` with how many messages wait there, or
# `Err` without memory for somebody new; the rest is done all the same.
fn kiran_net_step(w: *KiranWorld, dt: f32, err: *KiranError): Result
```

## net_share

What is the same on all machines by itself: places, turns, and who is there, of everybody who is
shared. A level says it with `shared = true`, and a game with kiran_net_share.

```cyrius
kiran_net_start(world, str_from("anna"), KIRAN_NET_CLIENT, &err)?;       # before any level is loaded
kiran_scene_spawn(world, level, KIRAN_ENTITY_NONE, 0, &err)?;
kiran_net_prefabs(world, level);                           # what others can build here
...
var crate = kiran_scene_spawn_prefab(world, level, str_from("crate"), 0, KIRAN_ENTITY_NONE, &err)?;
kiran_net_share(world, crate, str_from("crate"), &err)?;   # on the server: the others build one as well
kiran_net_give(world, crate, str_from("anna"), &err)?;     # it is anna's, who moves it at once
```

The server's world counts. On the others everybody goes smoothly to where the server has them; who is gone there
goes here; and who is new is found in the level, built from a prefab, or asked for (kiran_net_when_new). Whom the
player of a machine steers moves there at once. The server is told what the player does (kiran_net_input), moves
them itself, and says where that has brought them. If that is somewhere else than here, they are put right by the
difference.

A place is seen from the one that somebody hangs on. If that one is shared, others hang them there as well. If it
isn't, they stay where they hang.

```cyrius
# What a machine knows of those of a level who can be shared, by their key: `by_key` leads to a KiranNetKey, and `list`
# has all of them. `fresh` isn't 0 once there is a new one, or once more has to be tried. `level` is the scene whose
# prefabs it can build, or 0, and `build` the game's own way, or 0.
struct KiranNetKeys { by_key; list; fresh; level: *KiranSceneDef; build; }

# Who it is here, or KIRAN_ENTITY_NONE, and whether the server says that they are gone.
struct KiranNetKey { key; entity; gone; }

# What the server knows of somebody shared, in the slot of the entity: what the others have been told. A new `version`
# is told anew. `seen` is the last look that has found them there. `owner` is a copy of the name, or 0.
struct KiranShared { entity; version; seen; above; way; owner: Str; }

# What somebody has been told of them: in which piece, and where they were by the packet that went `sent`, or 0 when
# there is nothing to wait for; and with what they had done themselves up to the tick `done`.
struct KiranShown { entity; version; piece; packet; sent; done; position: HVec3f; rotation: HQuatf; }

# Somebody whom the server has told of. `state` is where they are there, by packet `number`, and whose they are,
# `scale` how large, and `way` how they hang: on nobody, on the shared one `above`, or on somebody else. `local` is
# who it is here, or KIRAN_ENTITY_NONE, and `built` whether they are here only because of the server. `unready` is 1
# while something about them couldn't be done, for want of memory or of whom they hang on. `placed` and `sized` are 0
# as long as the server has said no place and no size that are numbers.
struct KiranGuest {
    state: KiranEntityState; number; scale: HVec3f; placed; sized; way; above; key; prefab: Str; local; built; mine;
    unready;
}

# Gives a world this machine, by its name and what it is, and lets levels say who is `shared` from then on. So it
# comes before any level is spawned. If the world has one, its connection ends, and it has another name. `Ok`, or
# `Err` for a name that is longer than 256 bytes or no UTF-8, or without memory; then all is as it was.
fn kiran_net_start(w: *KiranWorld, node_id: Str, role, err: *KiranError): Result

# Lets all machines see an entity from now on. `prefab` is what the others build it from, one of those that
# kiran_net_prefabs has given them; for 0, or one that they don't have, their games are asked. On a machine that isn't
# the server this does nothing for the others. `Err` when it isn't there, or without memory.
fn kiran_net_share(w: *KiranWorld, entity, prefab: Str, err: *KiranError): Result

# Makes an entity somebody's, or nobody's for an empty name. On the server: then its player steers it, and all are
# told.
fn kiran_net_give(w: *KiranWorld, entity, name: Str, err: *KiranError): Result

# Whether it is this machine whose player steers an entity.
fn kiran_net_is_mine(w: *KiranWorld, entity): i64

# Lets this machine build what others share from the prefabs of a scene, now and in later connections. The scene has to
# stay until another one is given, or 0. Returns 0 before kiran_net_start.
fn kiran_net_prefabs(w: *KiranWorld, s: *KiranSceneDef): i64

# Asks `call` for somebody whom the server shares and who is neither in a level here nor built from a prefab. It is a
# function `fn(world: *KiranWorld, prefab: Str, owner: Str, err: *KiranError)`, whose two texts may be 0, and returns
# the entity that they are here, which goes when they are gone there, or KIRAN_ENTITY_NONE. It leaves the connection
# as it is.
fn kiran_net_when_new(w: *KiranWorld, call): i64

# How many metres somebody whom a player steers may be off from where the server has them before they are put right: 1
# cm when nothing is said, and each new connection begins with that again. Once they stand, they are put right in any
# case. Returns 0 without a connection, and for a distance that is below 0 or no number.
fn kiran_net_set_near(w: *KiranWorld, metres: f32): i64

# Tells somebody only of the places in an area, or of all for 0: who is outside stays there as they saw them last. On
# the server. Returns 0 when they aren't there, or without memory.
fn kiran_net_watch(w: *KiranWorld, name: Str, area: *KiranInterestArea): i64

# Who somebody of the server's is here, by their id there, or KIRAN_ENTITY_NONE.
fn kiran_net_here(w: *KiranWorld, id): i64

# And the other way round: who somebody here is on the server.
fn kiran_net_there(w: *KiranWorld, entity): i64
```
