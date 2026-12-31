# kiran-ai-behavior.cyr

dist/kiran-ai-behavior.cyr: figures whose mood a language model knows. It goes behind kiran-ai.cyr and kiran-behavior.cyr.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## ask_moods

Figures whose character and mood go along with each question: for programs with the bundles for
language models and for behavior.

```cyrius
kiran_answers_feel(world);         # behind kiran_ask_start and kiran_behavior_start
```

```cyrius
# Lets a language model know with each question how the figure is that it speaks for, and how that one feels just then,
# behind what its KiranCharacter says. Returns 1, or 0 in a world without kiran_ask_start.
fn kiran_answers_feel(w: *KiranWorld): i64
```
