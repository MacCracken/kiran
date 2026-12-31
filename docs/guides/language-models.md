# Figures that are asked

How a figure answers in its own words, by a language model. The decision behind it is [ADR 024](../adr/024-figures-that-are-asked.md).

## What to list

Behind the core: `hoosh-client.cyr`, then `dist/kiran-ai.cyr`. `cyrius deps --features ai` brings hoosh's client. For figures that speak, `kiran-ai-voice.cyr` behind that and `kiran-voice.cyr`. It runs on Linux and Windows.

And somewhere there has to be a [hoosh](https://github.com/MacCracken/hoosh), the gateway to language models. A small one for a model on this machine, by Ollama:

```toml
[server]
port = 8088

[[providers]]
type = "Ollama"
models = ["llama*"]
```

## In the game

```cyrius
kiran_ask_start(world, _kiran_as<KiranDaimonConfig>(0), &err)?;           # hoosh is on this machine, at port 8088
kiran_daimon_model(kiran_ask_client(world), str_from("llama3.2"));
kiran_answers_aloud(world);                                # with kiran-voice.cyr and kiran-ai-voice.cyr

var c: KiranCharacter;
var who = str_from("You are Tilda, who guards the gate of a small town at night. You are tired and kind. " +
    "Nobody may come in before sunrise. Answer in one or two short sentences, without any formatting.");
if (kiran_character_init(&c, who) == 1) { kiran_set(world, guard, &c, &err)?; }

# whenever somebody says something to her
kiran_ask(world, guard, str_from("May I come in?"), &err)?;

# once in a frame
kiran_answers_run(world, &err)?;
var events: *KiranEvents = kiran_resource_mut<KiranEvents>(world);
var many = kiran_drain<KiranAnswer>(events);
for (var i = 0; i < many; i += 1) {
    var a: *KiranAnswer = kiran_drained<KiranAnswer>(events, i);
    if (a.code == KIRAN_ERR_NONE) { show(a.entity, a.text); } else { shrug(a.entity); }
}
```

`kiran_ask` comes back at once. While `kiran_is_asked(world, guard)` is more than 0 she thinks, and could scratch her head. `a.why` says why there is no answer: `nobody answers at http://localhost:8088`, `hoosh refuses: no provider for model (404)`.

## Who she is

- **`about`** goes along with each question, and is all that the model knows. Say who she is, what she knows, and how long an answer is. Models like to write lists and stars; one that is read aloud shouldn't have any.
- **What was said before** isn't told. Put it into the question if it counts: `He asked for a room before. Now he says: And breakfast?`
- **`most`** limits the answer, in tokens of some three quarters of a word. It cuts off in the middle of a sentence, so say it in `about` as well.
- **`model`** (`kiran_character_model`) is for one of her own: a small one for the crowd, a better one for the king.
- **`aloud`** at false lets her keep it to herself, although she has a voice.

## Somewhere else, and a token

```cyrius
var g: KiranDaimonConfig;
if (kiran_daimon_config_init(&g) == 0) { ... }
if (kiran_daimon_config_at(&g, _kiran_as<Str>(0), str_from("https://hoosh.example.com")) == 0) { ... }
kiran_ask_start(world, &g, &err)?;
kiran_daimon_token(kiran_ask_client(world), token);
kiran_daimon_patience(kiran_ask_client(world), 30000);     # ms for an answer; 120000 at first
```

The token is in no log and in none of kiran's JSON. A game that is given to others can't keep one secret, though: whoever has the game has the token. Let such a game speak to a server of yours.

## Waiting for an answer

For a tool, or a test:

```cyrius
var c: KiranDaimonClient;
if (kiran_daimon_init(&c, _kiran_as<KiranDaimonConfig>(0)) == 0) { ... }
var text: Str = _kiran_as<Str>(kiran_daimon_infer(&c, str_from("Name a city."), str_from("llama3.2"), arena, &err)?);
```

`kiran_daimon_infer_full` takes a request of hoosh's own client (`hooshc_request_new_a`), with a whole conversation, a temperature or tools, and gives its reply. `kiran_daimon_hoosh` gives that client itself.

## daimon

[daimon](https://github.com/MacCracken/daimon) looks after programs. A game can be on its list:

```cyrius
kiran_daimon_register(&c, &err)?;                          # when it begins
kiran_daimon_heartbeat(&c, &err)?;                         # now and then: still known, or registered again
kiran_daimon_leave(&c, &err)?;                             # when it ends
```

These three wait for daimon, for 10 seconds at the most.

## With several machines

Ask on the server only, and tell the players what was said (`kiran_net_tell`): [several machines](multiplayer.md).
