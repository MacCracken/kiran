# kiran-audio-files.cyr

dist/kiran-audio-files.cyr: sounds from files. It goes behind kiran-audio.cyr, sankoch-zlib.cyr and shravan's bundle.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## sound_files

Lets the sounds of a world come from files, by shravan: WAV, FLAC, AIFF, Ogg with Opus, MP3, AAC
and M4A, but not Ogg with Vorbis (L37). A program lists it behind the bundle for audio.

```cyrius
kiran_audio_start(world, 48000, &err)?;
kiran_audio_read_files(world, &err)?;
```

A file is read whole, when it is first heard or before that with kiran_audio_load, and then stays: a minute in
stereo takes 23 MB at 48,000 frames a second. One at another rate than the engine's is brought to that while it is
heard, or by kiran_audio_load all at once, and takes twice as much besides until all of it was. Its path has to stay
in the working directory, as that of every asset (kiran_asset_path_check).

```cyrius
# Lets the sounds of a world come from files from now on. `Err` without kiran_audio_start.
fn kiran_audio_read_files(w: *KiranWorld, err: *KiranError): Result

# Writes finished sound into a WAV file with 16 bits for each sample: `frames` frames of left and right, as
# kiran_audio_render makes them. `Err` when the file can't be written, or without memory.
fn kiran_audio_save(path: cstring, samples: *f32, frames, sample_rate, err: *KiranError): Result
```
