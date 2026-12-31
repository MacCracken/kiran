# 024 — Figures that a language model answers for

**Status**: Accepted (the maintainer decided on what it does, 2026-12-30)
**Date**: 2026-12-30

## Context

1.1.0 has a `DaimonClient`: it registers the game with daimon, says now and then that it is still there, and sends a prompt to a language model by hoosh. That is all: nothing in a world is asked, and a game that wants to talk to a guard builds the rest.

Since then both have moved. daimon 2.6 knows neither of the two addresses that 1.1.0 calls, gives numbers where 1.1.0 wants a text, and forgets nobody for being quiet. hoosh 3 can want a token, for which 1.1.0 has no place.

A language model takes seconds. A game has 16.7 ms for a frame.

## Decision

**`kiran_ask(world, guard, "May I come in?")` comes back at once, and the answer is an event** (the maintainer).

- **A figure has a description**, `KiranCharacter`, which goes along with each question: who it is, what it knows, how it talks.
- **The answer is a `KiranAnswer`**: who was asked, what, and what they say, or why there is nothing.
- **A figure with a voice says its answer aloud**, when the game wants that (`kiran_answers_aloud`).
- **The calls that wait stay**, for tools and tests: `kiran_daimon_infer` and `kiran_daimon_infer_full`. A token can be given.
- **daimon is spoken to as it wants it today.** Registering goes to `POST /v1/agents`. The sign of life becomes a question: does daimon still know this program? If not, as after a restart, it registers again. Messages from other agents are not part of this.

### How it is worked out

- **A thread for each question, which nobody waits for.** The transport can't be cut off before an answer has begun, so a thread that is waited for would hold up a game that ends, for as long as the model takes. All that a question needs is copied into it, and whoever is last gives it back: the game, or the thread when the game has gone.
- **Four at a time, and one for each figure.** A figure's answers come in the order of its questions; one that takes long keeps no other figure from answering.
- **Who is gone doesn't answer.** What goes wrong is told in the event, for a game that lets its figures shrug, and in the log.
- **Two minutes for an answer**, unless the game says something else. A model on the same machine may have to be loaded first.
- **Nothing else goes along.** Not the world, and not what was said before. What a question needs, it says.
- **An answer is text.** It is shown or said, and nothing is done because of it.
- **daimon's number and name both count.** After a restart daimon begins with 1 again, so whoever has our number may be somebody else.
- **`kiran_daimon_leave` is new**: daimon keeps every program on its list until it is told, and the list has 1000 places.

## Consequences

- **Positive** — Somebody who talks is a component and a line of code. A question costs its frame 3 µs, and the way there and back 0.2 ms besides what the model takes.
- **Positive** — It works on Linux and Windows, and with any of hoosh's providers, on the same machine or elsewhere, encrypted or not.
- **Positive** — A game without a language model goes on: each question is answered with why there is nothing.
- **Negative** — A figure forgets what was said a sentence ago, unless the game says it again.
- **Negative** — It isn't the same every time. A recorded run has to keep the answers.
- **Negative** — A model needs a name that hoosh knows. Without one it is `default`, as in 1.1.0, which today's hoosh has only when somebody has set it up.
- **Negative** — What a player says goes to the model as it is, and can make a figure say what it shouldn't. That is in the [threat model](../development/threat-model.md).

## Alternatives considered

- **A callback instead of an event.** It would come at some point of the frame that nobody has chosen, and events are how kiran tells of everything else.
- **Streaming**, so that a figure begins to speak before the answer is whole. It is the next step, on the [roadmap](../development/roadmap.md), and changes nothing that a game sees.
- **The heartbeat as a message to daimon's queue.** It would fill the queue of the program itself, and tell nobody anything.
