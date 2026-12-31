# kiran-ai.cyr

dist/kiran-ai.cyr: questions to a language model, and daimon. It goes behind the core and hoosh-client.cyr.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## daimon

Questions to a language model, by hoosh, a gateway to many of them; and a game that daimon knows, which
looks after programs. The calls here wait for their answer. ask.cyr asks for a figure while the game goes on.

```cyrius
var c: KiranDaimonClient;
if (kiran_daimon_init(&c, 0) == 0) { return 1; }
kiran_daimon_model(&c, str_from("llama3.2"));
var text: Str = kiran_daimon_infer(&c, str_from("Name a city."), 0, arena, &err)?;
```

```cyrius
# Where the two are, and what the game is called there. The texts are its own, in memory of fl_allocator().
struct KiranDaimonConfig { daimon_url: Str; hoosh_url: Str; agent_name: Str; }

# Gives its texts back.
fn kiran_daimon_config_drop(c: *KiranDaimonConfig): i64

# Both on this machine, at the ports that they have at first, and the name `kiran`. Returns 1, or 0 without memory.
fn kiran_daimon_config_init(c: *KiranDaimonConfig): i64

# Says where daimon and hoosh are: "http://192.168.1.5:8088". 0 for one that stays. Returns 1, or 0 without memory.
fn kiran_daimon_config_at(c: *KiranDaimonConfig, daimon_url: Str, hoosh_url: Str): i64

# Says what the game is called there. Returns 1, or 0 without memory.
fn kiran_daimon_config_name(c: *KiranDaimonConfig, name: Str): i64

# The settings as JSON.
fn kiran_daimon_config_to_json(c: *KiranDaimonConfig, al, err: *KiranError): Result

# And back. All three have to be there. `Err` with what is wrong, or without memory; then `c` has nothing.
fn kiran_daimon_config_from_json(c: *KiranDaimonConfig, text: Str, err: *KiranError): Result

# What a program has that speaks to the two. `agent_id` is what daimon knows it by, or KIRAN_NO_AGENT. `token` is for
# a hoosh that wants one, or 0, `model` which language model is asked when a question names none, and `patience_ms`
# how long it has for its answer.
struct KiranDaimonClient { config: KiranDaimonConfig; agent_id; token: Str; model: Str; patience_ms; }

const KIRAN_NO_AGENT = -1;

# Its settings.
fn kiran_daimon_config(c: *KiranDaimonClient): *KiranDaimonConfig

# What daimon knows it by, or KIRAN_NO_AGENT.
fn kiran_daimon_agent_id(c: *KiranDaimonClient): i64

# Gives its texts back. daimon isn't told: see kiran_daimon_leave.
fn kiran_daimon_drop(c: *KiranDaimonClient): i64

# A client with these settings, which are copied, or the usual ones for 0. Nobody is spoken to yet. Returns 1, or 0
# without memory.
fn kiran_daimon_init(c: *KiranDaimonClient, config: *KiranDaimonConfig): i64

# Gives it the token of a hoosh that wants one, or none for 0. It is in no JSON and in no log. Returns 1, or 0 without
# memory, or for one that no token can be: with blanks, other letters than those of ASCII, or nothing in it.
fn kiran_daimon_token(c: *KiranDaimonClient, token: Str): i64

# Says which language model is asked when a question names none, by the name that it has at hoosh: "llama3.2". Without
# that it is `default`, as in 1.1.0, which a hoosh has to know. Returns 1, or 0 without memory.
fn kiran_daimon_model(c: *KiranDaimonClient, model: Str): i64

# How long a language model has for all of its answer, in ms: 120000 at first, two minutes.
fn kiran_daimon_patience(c: *KiranDaimonClient, ms): i64

# Registers with daimon by the name in the settings, as a program that somebody uses. `Ok` with the id that it gives,
# which kiran_daimon_agent_id says from then on. `Err` when daimon can't be reached or doesn't answer within 10
# seconds, when it refuses, or when its answer has no id.
fn kiran_daimon_register(c: *KiranDaimonClient, err: *KiranError): Result

# Asks daimon whether it still knows this program, and registers again if it doesn't, as after a restart. `Ok` with 0
# when it does, or with 1 when it has a new id. `Err` before kiran_daimon_register, and for all that can go wrong
# there.
#
# daimon forgets nobody because they are quiet, so there is no need to ask often.
fn kiran_daimon_heartbeat(c: *KiranDaimonClient, err: *KiranError): Result

# Tells daimon that the program goes. Otherwise it stays on the list, which has 1000 places, until daimon begins anew.
# `Ok` also when daimon doesn't know it, and when it never was registered.
fn kiran_daimon_leave(c: *KiranDaimonClient, err: *KiranError): Result

# hoosh's own client, a hooshc_*, with the address, the token and the patience of this one, in the memory of `al`: for
# whatever isn't here, such as the list of models (hooshc_list_a). 0 for an address that is none, or without memory.
fn kiran_daimon_hoosh(c: *KiranDaimonClient, al): i64

# Asks with a request of hoosh's client, hooshc_request_new_a and what builds it further, which has to be in the
# memory of `al`. `Ok` with the reply, which hooshc_text and the others read. `Err` when hoosh can't be reached or
# doesn't answer in time, when it refuses, or when its answer is none.
fn kiran_daimon_infer_full(c: *KiranDaimonClient, al, request, err: *KiranError): Result

# Asks the language model `model`, or the client's own for 0. `Ok` with what it says, a Str in the memory of `al`,
# which can be empty. It waits for that, for as long as kiran_daimon_patience says. `Err` as for
# kiran_daimon_infer_full.
fn kiran_daimon_infer(c: *KiranDaimonClient, prompt: Str, model: Str, al, err: *KiranError): Result
```

## ask

Figures that a language model answers for, while the game goes on. A question comes back at once; the
answer is an event some seconds later, or tells why there is none.

```cyrius
kiran_ask_start(world, 0, &err)?;
kiran_daimon_model(kiran_ask_client(world), str_from("llama3.2"));
```

```cyrius
var c: KiranCharacter;
var who = str_from("You are Tilda, who guards the gate. You are tired. Answer in one short sentence.");
if (kiran_character_init(&c, who) == 1) { kiran_set(world, guard, &c, &err)?; }
kiran_ask(world, guard, str_from("May I come in?"), &err)?;
```

```cyrius
# once in a frame
kiran_answers_run(world, &err)?;
var many = kiran_drain<KiranAnswer>(events);
for (var i = 0; i < many; i += 1) {
    var a: *KiranAnswer = kiran_drained<KiranAnswer>(events, i);
    if (a.code == KIRAN_ERR_NONE) { show(a.entity, a.text); } else { shrug(a.entity); }
}
```

Each question that is asked has a thread of its own, which waits for hoosh. Nobody waits for that thread, so a game
that ends doesn't either: it gives back what it has when it is done.

```cyrius
# Who a figure is, for the language model: `about` goes along with each question and says who speaks, what they know
# and how they talk. `model` is one of its own, or 0 for the client's. An answer has `most` tokens at the most, or any
# number for 0, which are some three quarters of a word each. With `aloud` it says its answers, if it has a voice and
# the game has called kiran_answers_aloud. The texts are its own, copied into memory of fl_allocator().
struct KiranCharacter { about: Str; model: Str; most; aloud: bool; }

# Gives its texts back, of one that no world has taken.
fn kiran_character_drop(c: *KiranCharacter): i64

# Somebody who is this. Returns 1, or 0 without memory.
fn kiran_character_init(c: *KiranCharacter, about: Str): i64

# Gives them a language model of their own. Returns 1, or 0 without memory.
fn kiran_character_model(c: *KiranCharacter, model: Str): i64

# An event: `entity` has answered `question`. `code` is KIRAN_ERR_NONE, and `text` what it says, which can be nothing;
# or `code` is another one, `text` is empty, and `why` says what went wrong, for a game that lets its figures shrug
# then. What a language model says is only text: show it, or let it be said, and do nothing that it asks for.
struct KiranAnswer { entity; question: Str; text: Str; code; why: Str; }

# A question. All that its thread needs is in it, as the world can be gone by then. `begun` is 1 once it has a thread,
# and `said` once its answer was given to the voice.
struct KiranQuestion {
    entity; question: Str; about: Str; model: Str; most; aloud: bool; client: KiranDaimonClient;
    begun; state; said; code; text: Str; why: KiranError;
}

# Asks for the figures of a world. A resource. `asked` is a vec of KiranQuestions in their order, those that are asked
# right now and those that wait. `say` lets an entity say a text, or is 0, and `feels` tells how one is and feels.
struct KiranAsker { client: KiranDaimonClient; asked; say; feels; }

# Lets the figures of a world be asked from now on, with these settings, or the usual ones for 0, and levels say who
# they are, so it comes before any level is spawned. It takes the place of an earlier one, and what that was asked is
# never answered. A world without KiranEvents gets them. `Err` without
# memory. Nobody is spoken to yet, so whether there is a language model shows with the first question.
fn kiran_ask_start(w: *KiranWorld, config: *KiranDaimonConfig, err: *KiranError): Result

# What it asks with, for the token, the language model, the patience, and for daimon; or 0 before kiran_ask_start.
# What is changed holds for the next questions.
fn kiran_ask_client(w: *KiranWorld): *KiranDaimonClient

# Asks a figure something. This comes back at once, and the answer is a KiranAnswer in one of the next frames, after
# kiran_answers_run. The language model is told who the figure is, if it has a KiranCharacter, after
# kiran_answers_feel also how it is and how it feels, and nothing else of the game or of what was said before: a
# question that needs that says it.
#
# `Err` before kiran_ask_start, when there is no such entity, for an empty question or one with more than 64 kB, when
# 256 wait already, or without memory. A figure that is gone by then doesn't answer.
fn kiran_ask(w: *KiranWorld, entity, question: Str, err: *KiranError): Result

# How many questions a figure has that it hasn't answered yet: more than 0 while it thinks.
fn kiran_is_asked(w: *KiranWorld, entity): i64

# A frame of all questions, once: each answer that is there becomes a KiranAnswer, and the next ones are asked. `Ok`
# with how many answers there were, 0 without kiran_ask_start. `Err` without memory for one, which then comes in the
# next frame.
fn kiran_answers_run(w: *KiranWorld, err: *KiranError): Result
```
