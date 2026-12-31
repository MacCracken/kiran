# kiran-images.cyr

dist/kiran-images.cyr: filters for pictures, colour grading of pictures in memory, and how bright they are. It goes behind kiran-models.cyr and ranga.cyr, and needs no graphics card.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## filters

Filters for pictures: brighter, grey, blurred, sharper. An entity that has a list of them is drawn
with its picture, or that of its material, as the filters make it; and for pictures in memory there is a call. ranga
does the work.

```cyrius
kiran_images_start(world, &err)?;                     # before levels are spawned
...
var f: KiranFilters;
kiran_filters_init(&f);
kiran_filters_add(&f, KiranFilterGrayscale(), &err)?;
kiran_filters_add(&f, KiranFilterGaussianBlur(3), &err)?;
kiran_set(world, painting, &f, &err)?;
```

```cyrius
filters = ["grayscale", { blur = 3 }]                 # the same in a level
```

```cyrius
# How strongly a picture is sharpened, and how many pixels wide it is blurred for that.
struct KiranSharpen { amount: f32; radius: u32; }

# A filter. As JSON it is `"Grayscale"`, or `{"Brightness":0.1}`. Append-only.
enum KiranFilter: union {
    # Adds to every colour, from -1 to 1.
    KiranFilterBrightness(f32) = 1;
    # How far apart bright and dark are; 1 is as before.
    KiranFilterContrast(f32) = 2;
    # How much of the colours there is: 0 is grey, and 1 is as before.
    KiranFilterSaturation(f32) = 3;
    # Turns all colours by so many degrees.
    KiranFilterHueShift(f32) = 4;
    KiranFilterGrayscale() = 5;
    KiranFilterInvert() = 6;
    # So many pixels wide, each way.
    KiranFilterGaussianBlur(u32) = 7;
    KiranFilterSharpen(KiranSharpen) = 8;
    # Darkens the corners; 0 doesn't.
    KiranFilterVignette(f32) = 9;
    # Adds to pale colours more than to strong ones.
    KiranFilterVibrance(f32) = 10;
}

# Filters in the order in which they are applied: `count` of them, a KiranFilterSaid each at `said`. A component, for
# an entity with a KiranPicture or with a KiranMaterial that has a texture.
struct KiranFilters { said; count; room; }

# What is read of its JSON.
struct KiranFilterList { filters: Vec<KiranFilter>; }

# Begins without any. It takes memory with the first one.
fn kiran_filters_init(f: *KiranFilters): i64

# Gives the memory back.
fn kiran_filters_drop(f: *KiranFilters): i64

# Adds a filter behind the others: `Ok` with how many there are, or `Err` without memory.
fn kiran_filters_add(f: *KiranFilters, filter: KiranFilter, err: *KiranError): Result

# How many there are, and whether there is none.
fn kiran_filters_count(f: *KiranFilters): i64

fn kiran_filters_is_empty(f: *KiranFilters): i64

# Filter i of them, which there is.
fn kiran_filters_filter(f: *KiranFilters, i): KiranFilter

# As JSON, as 1.1.0 writes it: `{"filters":[{"Brightness":0.1},"Grayscale"]}`. `Ok` with a Str in the memory of `al`,
# or `Err` without memory.
fn kiran_filters_to_json(f: *KiranFilters, al, err: *KiranError): Result

# Begins `f` with what the JSON `text` says: `Ok` with how many filters that are. `Err` when it says no such list, or
# without memory, and then `f` has none.
fn kiran_filters_from_json(f: *KiranFilters, text: cstring, err: *KiranError): Result

# A picture of ranga's, an RGBA PixelBuffer, of `width` times `height` pixels, with a copy of those at `pixels`: 4
# bytes for each, red, green, blue and how solid, line by line from above. `Ok` with it, for pixel_buffer_free; `Err`
# for a picture of nothing, or without memory.
fn kiran_pixels_of(pixels, width, height, err: *KiranError): Result

# Applies the filters to a picture of ranga's, an RGBA PixelBuffer, one after the other. `Ok`, or `Err` for a picture
# of another kind, or without memory; then those before have been applied.
fn kiran_filters_apply(f: *KiranFilters, buf, err: *KiranError): Result

# Lets entities be drawn with their filters from now on, and levels say them. It does what kiran_stage_start does as
# well. `Ok` with the world's *KiranStage, or `Err` without memory.
fn kiran_images_start(w: *KiranWorld, err: *KiranError): Result
```

## tones

How a whole picture in memory looks: colour grading, and how bright it is. Such a picture is one of
ranga's, an RGBA PixelBuffer, for which kiran_pixels_of copies one of kiran's, such as the last frame:

```cyrius
kiran_soorat_pixels(&r, bytes, &err)?;
var frame = kiran_pixels_of(bytes, 1280, 720, &err)?;
var h: KiranFrameHistogram;
kiran_histogram_of(&h, frame, &err)?;
if (kiran_histogram_is_underexposed(&h) == 1) { ... }
pixel_buffer_free(frame);
```

```cyrius
# Changes a picture as a grading says: first its exposure, then brightness, contrast, saturation, vibrance, hue and
# corners, each on the colours as they are kept and rounded to them, as in 1.1.0. How solid a pixel is stays. `Ok`, or
# `Err` for a picture of another kind, or without memory, and then what came before has been done.
#
# On the screen a stop is twice the light, as with a camera; here it is twice the number that a pixel has.
fn kiran_grading_apply(g: *KiranColorGrading, buf, err: *KiranError): Result

# How many pixels of a picture are how bright, each of 256 levels as a part of all, from 0 to 1; and the same for red,
# green and blue. `luminance` is how bright a pixel looks, by ranga's weights (BT.601).
struct KiranFrameHistogram { luminance: f64[256]; red: f64[256]; green: f64[256]; blue: f64[256]; }

# Counts how bright the pixels of a picture are. `Ok`, or `Err` for a picture of another kind, or without memory, and
# then all of it is 0.
fn kiran_histogram_of(h: *KiranFrameHistogram, buf, err: *KiranError): Result

# How bright a picture is on average, from 0 for black to 1 for white: the f64 nearest to the exact one (C67).
fn kiran_histogram_average(h: *KiranFrameHistogram): f64

# Whether it is mostly dark, below 0.2 on average.
fn kiran_histogram_is_underexposed(h: *KiranFrameHistogram): i64

# Whether it is mostly bright, above 0.8 on average.
fn kiran_histogram_is_overexposed(h: *KiranFrameHistogram): i64
```
