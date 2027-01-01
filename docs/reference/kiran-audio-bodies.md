# kiran-audio-bodies.cyr

dist/kiran-audio-bodies.cyr: collisions that are heard. It goes behind kiran-audio.cyr and one of the bundles for physics.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## sound_bodies

Lets those who bump into each other be heard: a KiranSoundTrigger for collisions acts when
physics says that two have met, or parted. A program lists it behind the bundles for audio and for physics.

```cyrius
kiran_physics_start(world, 0, &err)?;
kiran_audio_start(world, 48000, &err)?;
kiran_audio_hear_bodies(world, &err)?;
...
kiran_physics_step(world, &err)?;
kiran_sound_triggers(world, &err)?;
```

```cyrius
# Lets kiran_sound_triggers know of collisions from now on. In kiran's loop it reads them, and whoever wants them as
# well does the same. Without the loop it takes them from the KiranEvents, and others find them with kiran_drained
# afterwards. `Err` without memory.
fn kiran_audio_hear_bodies(w: *KiranWorld, err: *KiranError): Result
```
