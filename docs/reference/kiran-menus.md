# kiran-menus.cyr

dist/kiran-menus.cyr: texts over the picture, and menus. It goes behind kiran-models.cyr, and sadish.cyr, rupa.cyr, rekha.cyr, kashi_font_data.cyr, setu.cyr and dhancha.cyr. It needs no graphics card.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## letters

Text as a picture: with the letters of a font, in one color, with a shadow below it, and nothing behind
it. rekha has the letters' outlines, sadish fills them, and each that was made once is kept.

```cyrius
var l: *KiranLetters = kiran_letters_open(bytes, len); # a TrueType or OpenType file
var text: KiranDrawnText;
kiran_letters_draw(l, str_from("2 letters left"), 30, &color, &text);
```

A program has one font at a time, as dhancha keeps its letters by font for good.

```cyrius
# A font and what was made of it. `font` is rekha's, out of `bytes`, which are its own. `known` is a map_u64 from a
# size and a character to a KiranLetter, of which `made` is a vec; together their masks take `used` bytes. `al` is an
# arena for what is only needed until a letter is there, and `home` one for what rekha keeps.
struct KiranLetters { font; bytes; len; known; made; used; al; home; }

# One letter at one size: where its mask begins, seen from the place on the line, and how large that is, a byte for each
# pixel, and how far it is to the next letter, in 1/65536 of a pixel.
struct KiranLetter { x; y; width; height; mask; advance; }

# A text as a picture: red, green, blue and how solid, a byte each, in the memory of fl_alloc. `left` and `up` are 0.
struct KiranDrawnText { pixels; width; height; }

const KIRAN_LETTERS_HIGH = 512;

# Opens a font of these bytes, of which it keeps a copy. The same one again is the one that there is. Returns 0 without
# memory, and for bytes that are no font.
fn kiran_letters_open(bytes, len): *KiranLetters

# How high a line is, in pixels, and how far its letters stand below its top.
fn kiran_letters_line(l: *KiranLetters, size): (i64, i64)

# Draws a text with letters of this many pixels: `color` is red, green and blue from 0 to 1. Lines end with a newline.
# The pixels are the caller's from then on, who gives them back with fl_free. Returns 1, or 0 without memory. A text
# without anything to be seen is one clear pixel.
fn kiran_letters_draw(l: *KiranLetters, text: Str, size, color: *f32, out: *KiranDrawnText): i64
```

## menu_show

Texts and menus over the picture: the menu that is open, as widgets of dhancha's, what the mouse and
the keys do with it, and the texts, with the letters of letters.cyr.

```cyrius
kiran_stage_start(world, &err)?;
kiran_menus_start(world, font, len, &err)?;            # before levels are spawned
```

From then on kiran_stage_draw shows them, and kiran_game_input is all that they need to be worked with. The widgets
are made anew whenever something on them has changed, and keep what has the keys by their numbers.

```cyrius
# How many rows a menu has at the most.
const KIRAN_MENU_ROWS = 48;

# The colors of menus, each red, green and blue from 0 to 1, and how solid a menu is. A game can set them
# (kiran_menus_look). `held` is that of a button which the mouse or the keys are at.
struct KiranMenuLook {
    ground: f32[3]; ink: f32[3]; title: f32[3]; button: f32[3]; held: f32[3]; edge: f32[3]; solid: f32;
}

# A text that is shown: of which entity, as which picture of the shelf, what it says, and for what size, and the frame
# in which it was there last.
struct KiranTextShown { entity; id; said: Str; size; color: f32[3]; width; height; seen; }

# What is shown of a world. `width` and `height` are those of the last picture. `texts` is a vec of KiranTextShown.
#
# Of the menu: which entity, `many` rows with their entities, kinds and widgets, `root` and `surface` of dhancha, at
# `x`, `y` and how large, and its picture `id`. `state` is what it was made of, `dirty` 1 when it has to be drawn again,
# and `frame` counts the pictures. A resource.
struct KiranMenuShow {
    letters: *KiranLetters; look: KiranMenuLook; width; height; texts; frame;
    entity; many; who: i64[KIRAN_MENU_ROWS]; kind: i64[KIRAN_MENU_ROWS]; widget: i64[KIRAN_MENU_ROWS];
    root; x; y; wide; high; id; changed; values; scale: f64; dirty; mouse_x; mouse_y; at; holds;
}

# Lets a world show texts and menus from now on, with the letters of this font, a TrueType or OpenType file. It comes
# behind kiran_game_start and kiran_stage_start, and before the level. `Ok`, or `Err` without these, without memory, and
# for what is no font.
fn kiran_menus_start(w: *KiranWorld, font, len, err: *KiranError): Result

# The colors of its menus, to be set, or 0 before kiran_menus_start.
fn kiran_menus_look(w: *KiranWorld): *KiranMenuLook

# How solid its menus are, from 0 to 1.
fn kiran_menus_solid(w: *KiranWorld): f32
```
