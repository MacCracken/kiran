# Several machines

How a game lets several players into one world. The decision behind it is [ADR 022](../adr/022-several-machines.md).

## What to list

Behind the core: `majra-relay.cyr`, then `dist/kiran-net.cyr`. `cyrius deps --features multiplayer` brings majra. It runs on Linux and Windows, and any of them can be the server.

## The server

```cyrius
kiran_net_start(world, str_from("home"), KIRAN_NET_SERVER, &err)?;     # before any level is loaded
kiran_net_listen(world, 7777, &err)?;
kiran_scene_spawn(world, level, KIRAN_ENTITY_NONE, 0, &err)?;

# once in a frame, when all have moved
kiran_net_step(world, dt, &err)?;
var n: *KiranNetState = kiran_resource_mut<KiranNetState>(world);
var many = kiran_net_drain_inbox(n);
for (var i = 0; i < many; i += 1) {
    var m: *KiranNetMessage = kiran_net_inbox(n, i);
    if (m.kind == KIRAN_NET_JOIN) { ... }                  # somebody has come: make them a figure
    if (m.kind == KIRAN_NET_INPUT) { ... }                 # what somebody does: move their figure
}
```

A `KIRAN_NET_JOIN` comes with a player's first data, a moment after their machine is connected, and before anything that they say. From one address somebody can come anew once in a second.

`m.who` says from whom a message is, and that is looked at: a player can't speak for another one. For a figure that a player steers, `kiran_net_give(world, figure, m.who, &err)`.

## A player

```cyrius
kiran_net_start(world, str_from("anna"), KIRAN_NET_CLIENT, &err)?;
kiran_net_prefabs(world, level);                           # what can be built here
kiran_net_connect(world, "192.168.1.5", 7777, &err)?;
kiran_scene_spawn(world, level, KIRAN_ENTITY_NONE, 0, &err)?;

# once in a frame
if (kiran_net_is_mine(world, figure) == 1) {
    move(figure, dx);                                      # at once, by the same rules as on the server
    kiran_net_input(n, str_from("right"), &err)?;          # and say so
}
kiran_net_step(world, dt, &err)?;
```

`kiran_net_status(n)` says whether the server has answered, and `kiran_net_reason(n)` why it is over. A name that somebody has already gets a number: `n.node_id` is what they are called. A name is UTF-8 and has 256 bytes at the most, or `kiran_net_start` says `Err`.

An input goes with the tick that this machine is at. Send one in each frame in which the player does something, and move by whole steps: then what is foretold here is what the server works out, and nobody is ever put right.

## Who is shared

- In a level: `shared = true`, for an entity or a prefab. All of a level that isn't shared is each machine's own: walls, trees, birds.
- While the game goes on: `kiran_scene_spawn_prefab`, and then `kiran_net_share(world, crate, str_from("crate"), &err)`, on the server. The others build it from their level's prefab `crate`. For anything else `kiran_net_when_new(world, &build)` asks the game.
- Who is despawned on the server goes everywhere.

What hangs on somebody is seen from there. Share both, and it hangs there on all machines.

**A new level**: the server loads it, and then says so with an event. Who gets the event has heard of all its entities before.

**Many entities**: `kiran_net_watch(world, name, &area)` tells a player only of places in an area.

## Everything else

```cyrius
kiran_net_tell(n, 0, str_from("chat"), KIRAN_ENTITY_NONE, str_from("hello"), &err)?;      # to all
kiran_net_tell(n, str_from("anna"), str_from("hit"), wolf, str_from("7"), &err)?;          # to one, about a wolf
```

An event arrives once and in its order; `wolf` is each machine's own id of it. What a player tells goes to the server, which can pass it on.

A component goes as its text:

```cyrius
#derive(Serialize)
struct Health { left; most; }
fn health_to_json(h: *Health, al, err: *KiranError): Result { return kiran_net_json_write(h, &Health_to_json_a, al, err); }
fn health_from_json(h: *Health, text: Str, err: *KiranError): Result {
    return kiran_net_json_read<Health>(h, text, &Health_from_json_str, &Health_to_json_a, err);
}

var t, text = kiran_net_component_to_json<Health>(world, wolf, &health_to_json, arena, &err);
kiran_net_tell(n, 0, str_from("health"), wolf, text, &err)?;
# there, for the event e:
kiran_net_component_from_json<Health>(world, e.entity_id, &health_from_json, e.payload, &err)?;
```

What is missing in the text, or of another kind, is refused. Take from a player only what a player may say: their own words, and never how healthy they are.

`kiran_net_time(n)` is the server's clock on every machine, for what has to begin everywhere at once.

## Bodies

Physics runs on the server. There each entity is where its body is, as it is without a network: kiran's loop sees to that ([guide](making-a-game.md#where-a-body-is)). On the other machines it does the opposite for all who are shared and not its player's: their bodies are `kiran_body_kinematic`, and before each step of physics their `KiranBodyPlace` is set to where the entity is. Otherwise a crate falls once by the server's word and once by itself.

## Another way for packets

`kiran_net_listen_over` and `kiran_net_connect_over` take a `KiranWire`: three functions that send a packet, receive one, and say what time it is. `tests/net/wires.cyr` is one in memory that loses packets. A game with a whole connection of its own takes messages out with `kiran_net_drain_outbox`, puts them in with `kiran_net_receive`, and uses `kiran_snapshot_build`, `kiran_delta_build` and `kiran_channel_send` itself; then all machines need the same entities under the same ids.

## What to know

- Nothing is encrypted. On the internet use a VPN.
- Places go out 30 times a second (`kiran_net_set_rate`), and up to 16 players can come (`kiran_net_set_most`).
- Who isn't heard for 10 seconds is gone. That includes a machine that loads for so long without a step.
- Read the inbox in each frame. While 4096 messages wait, the next ones wait on their way, and somebody for whom 32 MB wait is let go.
- The port has to be open for UDP in the server's firewall.
