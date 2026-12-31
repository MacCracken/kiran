# 022 — Several machines keep one world in step by themselves

**Status**: Accepted (the maintainer decided on what it does, 2026-12-30)
**Date**: 2026-12-30

## Context

1.1.0's `net.rs` has the parts for a game with several players: messages, snapshots and deltas, smoothing, prediction, clocks. It has no connection. A message goes into a list, `outbox`, and nothing takes it out; majra's relay, which the documents name, tells it to listeners in the same program. And what a message says of an entity is its id, so both machines have to have made the same entities in the same order.

[ADR 011](011-json-by-the-compiler.md) left one question to this phase: the JSON that the compiler generates takes a field that is missing for 0, and keeps the memory of what it reads for good.

## Decision

**kiran brings the messages across, and what is shared keeps in step** (the maintainer).

- **`kiran_net_listen` on one machine, `kiran_net_connect` on the others, `kiran_net_step` once in a frame on all.** It goes over UDP. Not encrypted, no passwords: a game decides who may stay (`kiran_net_dismiss`).
- **The server's world counts.** Places and turns of what is shared, whose it is, whom it hangs on, who comes and who goes are the same everywhere by themselves. A level says `shared = true`; a game says `kiran_net_share`.
- **What a player steers moves at once** on their own machine, and is put right when the server disagrees.
- **All else is a game's own**: health, doors, chat. It sends events (`kiran_net_tell`), with a component as JSON in them if it likes.
- **A message that isn't right is refused as a whole**, as in 1.1.0, and the log says why.
- **The parts stay** for a game that has a connection of its own, and `KiranWire` is for one that only has another way for packets.

### How it is worked out

- **Messages are JSON, read by kiran's own strict reader.** It reads bayan's tree in an arena, so nothing stays behind, and every field has to be there, once, and of its kind. For a type of a game's own, `kiran_net_json_read` uses the generated reader, writes what it has read once more, and refuses the text unless it says the same.
- **Places are numbers in bytes**: 36 for each entity in a round, where JSON takes 110 to 140. That is the connection's own affair, not a format for anybody else, and may change with its version number.
- **A message arrives once and in its order.** It is cut into pieces of up to 1138 bytes, 256 of which are on their way at the most. A piece is sent again when three later packets have arrived and it hasn't, or when the time there and back has passed ([RFC 6298](https://www.rfc-editor.org/rfc/rfc6298)). A short one goes a second time with the next packet anyway. When a game doesn't read its messages, they wait on the way.
- **A place is not sent again**: the next round says it anew, if it has changed or if the packet that had it is lost. When nothing moves, next to nothing is sent.
- **Who is who.** An entity of a level has a key: a number made of the scene's name, which entry it is, what it is called, and the same of all that it hangs on. It is the same on every machine that has loaded the same level. Others are built from a prefab that the level has, or the game is asked. So the machines need not have the same ids. `kiran_net_here` and `kiran_net_there` say who is who, and events are translated.
- **Smoothly**: from one round to the next in a quarter more than the time between two, so that one that is a little late stops nobody. At the end each place is the server's, to the last bit.
- **Put right**: each machine remembers for 256 ticks where it had those whom its player steers. The server says where they are and which of the player's inputs that has in it. If it was somewhere else by more than 1 cm, the difference is added to where they are now, and to all that is remembered since. A turn of more than a degree is taken over at once.
- **Strangers cost next to nothing.** Who says hello gets a proof, made of their address, their number, the time and a number that only the server knows, by SHAKE128. Only who sends it back gets a place, so nobody can join with somebody else's address, or have the server send much to it. From then on each packet has a number of 64 bits that only the two sides know.

## Consequences

- **Positive** — A game for several players is three calls and a word in its levels. 1,000 who move and four players take 0.5 ms of a server's step; a server and its only player together take 1.6 ms.
- **Positive** — It works over bad lines: with a quarter of all packets lost, two programs agree to the millimetre while they move, and to the last bit when they stand.
- **Positive** — A Windows machine can be the server, too, although the stdlib can't yet say there who has sent a packet (L58).
- **Negative** — Whoever can read the packets on their way can read and change all of it. For the internet, use a VPN, or a wire that encrypts.
- **Negative** — A player can say of their own inputs what they like. The server moves everybody itself, so a game that checks inputs can't be cheated about places.
- **Negative** — Size isn't kept in step after an entity has come, and neither is anything else of it but place, turn, owner and whom it hangs on.
- **Negative** — kiran has no call yet that puts an entity to where its body is, so a game that has bodies moves them on the server and sets those of the others by itself. That is on the [roadmap](../development/roadmap.md) already, as one place for a body.
- **Negative** — Only IPv4.
- **Neutral** — A message has a turn for each entity, and a delta a list of who is gone, which 1.1.0's don't: a program with 1.1.0 can't read them, nor the other way round (C99).

## Alternatives considered

- **Only the lists, as 1.1.0 has them.** Every game would write the same connection again.
- **TCP.** One lost packet holds up all that come after it, and a place that is late is worthless.
- **The generated reader for messages.** It takes `{}` for somebody at 0, 0, 0, and a server would lose memory with each message as soon as it has a thread.
- **Sending the whole world in each round.** It is simpler, and a level in which nothing moves would cost as much as one in which all does.
