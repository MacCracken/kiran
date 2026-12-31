# kiran-media.cyr

dist/kiran-media.cyr: films, their time and their sound. It goes behind kiran-audio.cyr, sankoch-zlib.cyr, shravan's bundle and kiran-audio-files.cyr.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## media

Films: which file an entity shows, how loud, and how far it has got. films.cyr lets their time move on
and their sound be heard; the pictures wait for tarang. A program lists both behind the bundle for sound files.

```cyrius
var intro: KiranMediaSource;
if (kiran_media_init(&intro, str_from("cutscenes/intro.mp4")) == 0) { return 1; }
kiran_media_play(&intro);
kiran_set(world, screen, &intro, &err)?;
```

```cyrius
# How far a film is. Append-only.
enum KiranPlaybackState {
    # Not begun yet, or put back.
    KIRAN_MEDIA_IDLE = 0;
    KIRAN_MEDIA_PLAYING = 1;
    KIRAN_MEDIA_PAUSED = 2;
    # At its end.
    KIRAN_MEDIA_FINISHED = 3;
    # It can't be played; the log says why.
    KIRAN_MEDIA_ERROR = 4;
}

# A film that an entity shows, or a sound that is played like one: from the file `source`, whose text is the
# component's own. `volume` goes from 0 to 1. Its sound comes from where the entity is and is heard as far as
# `max_distance` metres, or everywhere in stereo if the entity has no place or this isn't `spatial`, as for a
# cutscene.
#
# `state` can be set at any time: PLAYING lets it go on, PAUSED holds it, and IDLE ends it. At its end one that isn't
# `looping` is FINISHED, and begins from its start when it is played again. `position_secs` is how many seconds of it
# are over; a game that writes another number there lets it go on from that one. `duration_secs` is how long it is,
# once it was opened: when it begins, or by kiran_media_probe.
struct KiranMediaSource {
    source: Str; state: KiranPlaybackState; volume: f32; looping: bool; position_secs: f64; duration_secs: f64;
    max_distance: f32; spatial: bool;
}

# Gives its text back, of one that no world has taken.
fn kiran_media_drop(s: *KiranMediaSource): i64

# A film from this file that hasn't begun: as loud as it is, once, and heard from where the entity is, up to 50 m.
# Returns 1, or 0 without memory.
fn kiran_media_init(s: *KiranMediaSource, source: Str): i64

# How loud it is, from 0 to 1.
fn kiran_media_volume(s: *KiranMediaSource, volume: f32): i64

# Whether it begins again at its end.
fn kiran_media_looping(s: *KiranMediaSource, looping: bool): i64

# Another film for the same screen, from its start. Returns 1, or 0 without memory: then it stays the one that it was.
fn kiran_media_source(s: *KiranMediaSource, source: Str): i64

# As loud everywhere and in stereo, as for a cutscene.
fn kiran_media_flat(s: *KiranMediaSource): i64

# From how many metres on it isn't heard any more.
fn kiran_media_reach(s: *KiranMediaSource, distance: f32): i64

# Whether it is going on, and is neither held nor at its end.
fn kiran_media_is_playing(s: *KiranMediaSource): i64

# Lets it go on, from its start if it is at its end.
fn kiran_media_play(s: *KiranMediaSource): i64

# Holds it, if it is going on.
fn kiran_media_pause(s: *KiranMediaSource): i64

# Ends it, and puts it back to its start.
fn kiran_media_stop(s: *KiranMediaSource): i64

# A film as JSON: `Ok` with a Str in the memory of `al`, `Err` without memory. How far it has got and how long it is
# aren't in it. What 1.1.0 doesn't have is only there when it isn't what it is at first.
fn kiran_media_to_json(s: *KiranMediaSource, al, err: *KiranError): Result

# Makes `s` the film that a JSON text says. `Err` for what is none, with where, or without memory; then `s` is nothing
# that has to be given back.
fn kiran_media_from_json(s: *KiranMediaSource, text: Str, err: *KiranError): Result
```

## film_sound

Opens a film and reads the sound in it, a packet at a time, by shravan. films.cyr plays it.

Of an MP4 or a QuickTime file only the table is read, and then each packet of sound as it is needed: the pictures
between them stay where they are. The sound of a film is AAC or ALAC. One with another kind, or with none, is
silent.

```cyrius
# How many bytes the table of a film can have: that of a film of two hours has some 5 MB.
const KIRAN_FILM_TABLE_MOST = 67108864;

# A film that is open: `file` is its descriptor, or -1 while nobody hears it, and `arena` has what shravan makes of its
# table. It has `total` frames at `rate` frames a second, in `channels` channels.
#
# Its sound has `packets` packets of `long` frames, at `offsets` with `sizes`, the largest with `largest` bytes, which
# `reads` makes sound of, one after the other; `over` is 1 where each goes over into the next. It begins at frame `late`
# of the film, and is what the `many` pieces in `parts` are of the packets' frames, each with where it begins and how
# long it is: what an encoder has put in front of it isn't heard. It ends at frame `sound`.
#
# `reads` has the frames of packet number `have`, or of none for -2, and `got` says how many there are, 0 for a packet
# that is broken. `mute` is 1 for a film that has some sound which can't be read.
struct KiranFilmFile {
    file; arena; total; rate; channels; packets; long; offsets; sizes; largest; reads; over; late; many; parts; sound;
    bytes; have; got; mute;
}
```

## films

Lets the time of films move on, and their sound be heard from where the screen is. What shows them waits
for tarang.

```cyrius
kiran_audio_start(world, 48000, &err)?;
kiran_media_start(world, &err)?;
```

Of a film (film_sound.cyr) only the packets are read that the next block of sound needs, and its file is only open
while it is heard. Every other file is a sound and is read whole, as sound_files.cyr does it; one at another rate than
the engine's is brought to that as it is heard.

```cyrius
# How many films of a world are heard at a time: those whose entities come first, of those that are near and loud
# enough. The time of all others goes on in silence, until there is a place for them. With so many of them, the sound
# of a second takes nearly half a second to make.
const KIRAN_FILMS_MOST = 32;

# A film that is played, `total` frames at `rate` frames a second long. `file` is the film, or 0 when it is a sound
# that the engine has whole. The engine has played `played` of its own frames, from frame `start` of the film on.
#
# It is `length` seconds long, and `at` is the position that its entity was given last.
#
# What it plays is made before that: `given` frames are ready, and frame `next` of the film is the one to be read
# next, counted on when it begins again. `maker` makes the engine's rate of the film's: it takes `room` frames at most
# from `some`, and gives them in `made`. `arena` has all these. `back` is how many of its frames it has to have seen
# before the first that is right.
struct KiranFilm {
    source: Str; file: *KiranFilmFile; total; rate; start; played; looping; given; next; arena; maker; some; made; room;
    back; length: f64; at: f64;
}

# Finds how long a film is, before it is played: into its `duration_secs`. `Err` without kiran_media_start, for a file
# that can't be read, with why, or without memory.
fn kiran_media_probe(w: *KiranWorld, s: *KiranMediaSource, err: *KiranError): Result

# Lets the films of a world be played from now on, also those that a scene has from then on (`film`): their time moves
# on with the sound that kiran_audio_render makes, and they are heard. Sounds can come from files then as well, as
# with kiran_audio_read_files. `Err` without kiran_audio_start, or without memory.
fn kiran_media_start(w: *KiranWorld, err: *KiranError): Result
```
