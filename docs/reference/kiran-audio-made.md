# kiran-audio-made.cyr

dist/kiran-audio-made.cyr: weather and machines. It goes behind kiran-audio.cyr and the bundles of goonj, naad, garjan and ghurni, in this order.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## sound_made

Makes the sounds that come from no file: weather, water, fire, footsteps and impacts by garjan, and
engines, motors, gears and turbines by ghurni. A program lists it behind the bundle for audio, with goonj, naad,
garjan and ghurni before it.

```cyrius
kiran_audio_start(world, 48000, &err)?;
kiran_audio_make_sounds(world, &err)?;
...
var rain: KiranEnvironmentSound;
kiran_environment_init(&rain, KIRAN_SOUND_RAIN);
kiran_environment_intensity(&rain, 0.5);
kiran_set(world, sky, &rain, &err)?;                 # the sky has no place: it rains everywhere
```

```cyrius
# How many frames there have to be in a second. With fewer garjan can't make thunder, wind, some water, footsteps on
# some floors and what is all around: their filters are above what such a sound can hold.
const KIRAN_MADE_RATE_MIN = 16000;

# Lets the weather and the machines of a world be heard from now on, also those that a scene has from then on. `Err`
# without kiran_audio_start, or when that has fewer than KIRAN_MADE_RATE_MIN frames in a second.
fn kiran_audio_make_sounds(w: *KiranWorld, err: *KiranError): Result
```
