# kiran-script-voice.cyr

dist/kiran-script-audio.cyr and dist/kiran-script-voice.cyr: what scripts can let be heard, and be said. Each goes behind kiran-script.cyr, and kiran-audio.cyr or kiran-voice.cyr.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## script_voice

What scripts can let be said: for programs with the bundles for scripts and for voices.

```cyrius
kiran_script_voices(world);        # behind kiran_scripts_start
```

```cyrius
# Lets scripts speak, by their command `say`. Returns 1, or 0 in a world without scripts.
fn kiran_script_voices(w: *KiranWorld): i64
```
