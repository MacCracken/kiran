# kiran-ai-voice.cyr

dist/kiran-ai-voice.cyr: figures that say aloud what they answer. It goes behind kiran-ai.cyr and kiran-voice.cyr.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## ask_voice

Figures that say their answers aloud: for programs with the bundles for language models and for
voices.

```cyrius
kiran_answers_aloud(world);        # behind kiran_ask_start and kiran_voices_start
```

```cyrius
# Lets figures with a voice say aloud what they answer, but for those whose KiranCharacter has `aloud` false. Returns
# 1, or 0 in a world without kiran_ask_start.
fn kiran_answers_aloud(w: *KiranWorld): i64
```
