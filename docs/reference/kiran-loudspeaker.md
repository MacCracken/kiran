# kiran-loudspeaker.cyr

dist/kiran-loudspeaker.cyr: brings the sound of a game to a loudspeaker. It goes behind kiran-audio.cyr and the stdlib's vani.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## loudspeaker

Brings the sound of a game to a loudspeaker, in a thread of its own.

```cyrius
kiran_audio_start(world, 48000, &err)?; if (kiran_loudspeaker_start(world, &err)? == 0) {
println(kiran_loudspeaker_why(world)); }     # it goes on in silence
```

The steps of the game make the sound (sound_steps.cyr) and put it into a line, and the thread takes it out of there
as the card wants it. So the card never waits for a picture, and the game never for the card. What is in the line is
heard a little later: the delay, 40 ms unless somebody says otherwise, and about 30 more in the card.

  - When the line runs empty, as in a pause or while a level is read, the sound fades out within a piece, 10 ms. It
```cyrius
comes back, faded in, once the delay is there again. Nothing clicks.
So the game's steps come earlier or later by a hair, half a percent at the most, and the sound stays as it was
made.
silence.
```

```cyrius
# How sound gets to a card, for whoever has one: open(with, rate, err) returns 0, or a code with the reason in `err`.
# write(with, samples, frames) waits until the card has taken them, i16s for left and right, and returns 0 when it is
# gone. close(with) is called after each open that went well. All three are called by the line's thread, and the first
# open by kiran_loudspeaker_begin. drop(with) comes at the very end and gives back what `with` is; it may be 0.
struct KiranLoudspeakerCard { open; write; close; drop; with; }

# The line. `put` and `got` say how many frames have ever gone in and come out, `ends` is 1 when the thread has to end,
# and `open` 1 while there is a card: these four are for both sides, see _kiran_feed_word. `ring` has room for `size`
# frames, a power of 2. It is heard in pieces of `piece` frames, from `hold` in the line on, and goes over to the newest
# when there are more than `most`. `plays`, `left` and `right` are the thread's: whether sound is on, and the last that
# was heard. `gaps` and `skips` count how often it ran empty and how often it went over. `failed` is why there is no
# card: the address of `first` or `second`, whichever the thread isn't writing.
struct KiranLoudspeakerLine {
    put; got; ends; open; ring: *f32; size; rate; piece; hold; most;
    plays; left: f32; right: f32; gaps; skips; thread; out; card: KiranLoudspeakerCard;
    failed; first: KiranError; second: KiranError;
}

# What the world has of it: the line, and how much was in it lately, in frames.
struct KiranLoudspeaker { line: *KiranLoudspeakerLine; mean: f64; }

# Lets a world be heard through this card. What `with` is has to stay until drop(with), which is called in any case. It
# needs kiran_game_start and kiran_audio_start before it, and calls kiran_audio_play. `Ok` with 1 when the card is open,
# and with 0 when it isn't: kiran_loudspeaker_why says what it is, the game goes on in silence, and the card is asked
# for again every second. `Err` without what it needs, without memory or a thread, or when there is a loudspeaker
# already.
fn kiran_loudspeaker_begin(w: *KiranWorld, card: *KiranLoudspeakerCard, err: *KiranError): Result

# Whether the world is heard right now: there is a card, and nobody has taken it away.
fn kiran_loudspeaker_is_open(w: *KiranWorld): i64

# Why nothing is heard: `another program has the sound card`. An empty text while there is a card.
fn kiran_loudspeaker_why(w: *KiranWorld): cstring

# How long sound waits in the line, in seconds, from 0.01 to 0.5; the card adds its own. Less is heard sooner, and a
# frame that takes longer than this leaves a gap. Returns whether there is a loudspeaker and the number is one.
fn kiran_loudspeaker_set_delay(w: *KiranWorld, seconds: f64): i64

# How often the sound had a gap since it began, and how often something was left out.
fn kiran_loudspeaker_gaps(w: *KiranWorld): (i64, i64)
```

## sound_card

The sound card of this machine, by vani: on Linux, straight from ALSA's own devices, without another
program in between.

```cyrius
if (kiran_loudspeaker_start(world, &err)? == 0) { println(kiran_loudspeaker_why(world)); }     # it goes on in
silence
```

It takes the output that can be heard: a jack with something in it before a screen with loudspeakers, and none that is
muted. It never lifts a mute, which is the player's.

A card belongs to one program at a time. PipeWire and PulseAudio let go of it some seconds after the last sound, and
while another program is heard it is taken. Sound beside others, through PipeWire, comes later (row 80 of state.md).

```cyrius
# A card that is in use: which one was asked for, or -1, and vani's device while it is open.
struct KiranSoundCard { card; device; open; }

# Lets a world be heard through this card and device of ALSA's, such as 2 and 0 for hw:2,0. It returns what
# kiran_loudspeaker_begin does.
fn kiran_loudspeaker_start_on(w: *KiranWorld, card, device, err: *KiranError): Result

# Lets a world be heard: through the first output with something in its jack that isn't muted, else through a screen
# that takes sound, else through any other that isn't muted. After kiran_game_start and kiran_audio_start. `Ok` with 1,
# or with 0 when nothing is heard: kiran_loudspeaker_why says why, the game goes on in silence, and a card that comes
# later or is let go is taken then.
fn kiran_loudspeaker_start(w: *KiranWorld, err: *KiranError): Result
```
