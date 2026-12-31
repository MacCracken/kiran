# kiran-chemistry.cyr

dist/kiran-chemistry.cyr: solutions, rocks and what is radioactive. It goes behind the core.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## chemistry

What things are made of and what that does: solutions, rocks and what is radioactive. Here are their
numbers. What gets weaker by its half-life is in decays.cyr, which is in a bundle of its own, behind tanmatra. What
more there is to know of all this is in kimiya, khanij, tanmatra and kana, which a game lists itself.

```cyrius
var brine: KiranChemicalBody;
if (kiran_chemical_init(&brine, str_from("NaCl"), 298.15) == 1) { kiran_chemical_concentration(&brine, 0.6); }
```

```cyrius
# Something by its formula, a text of its own: how hot it is, in K, how much of it is in a litre of solution, in mol,
# and how sour that is, from 0 to 14. kiran does nothing with it.
struct KiranChemicalBody { formula: Str; temperature: f64; concentration: f64; ph: f64; active: bool; }

# Gives its text back, of one that no world has taken.
fn kiran_chemical_drop(c: *KiranChemicalBody): i64

# Something of this formula at so many K, that is neither sour nor in solution. Returns 1, or 0 without memory.
fn kiran_chemical_init(c: *KiranChemicalBody, formula: Str, temperature: f64): i64

# Says how much of it is in a litre of solution, in mol.
fn kiran_chemical_concentration(c: *KiranChemicalBody, concentration: f64): i64

# Says how sour it is, from 0 to 14.
fn kiran_chemical_ph(c: *KiranChemicalBody, ph: f64): i64

# A rock or a mineral: what it is called, a text of its own, how hard it is on Mohs' scale, its density in kg/m³, and
# how quickly weather wears it, from 0 to 1. kiran does nothing with it.
struct KiranGeologicalBody {
    material_name: Str; hardness: f64; density: f64; weathering_rate: f64; active: bool;
}

# Gives its text back, of one that no world has taken.
fn kiran_geological_drop(g: *KiranGeologicalBody): i64

# One that no weather wears. Returns 1, or 0 without memory.
fn kiran_geological_init(g: *KiranGeologicalBody, name: Str, hardness: f64, density: f64): i64

# Says how quickly weather wears it.
fn kiran_geological_weathering(g: *KiranGeologicalBody, rate: f64): i64

# What the JSON of a KiranRadioactiveSource says, and the first fields of one.
struct KiranRadioactiveSourceDef { isotope: Str; half_life: f64; activity: f64; active: bool; }

# Something radioactive: of what, a text of its own, such as "Co-60", after how many seconds of the world it is half as
# active, and how many of its atoms decay in a second by now.
#
# decays.cyr goes by the rest: `begins` is how active it was when the count began, `halved` how many times it has got
# half as active since, `seen` what was said last, and `known` whether the count has begun.
struct KiranRadioactiveSource {
    isotope: Str; half_life: f64; activity: f64; active: bool; begins: f64; halved: KiranWide; seen: f64; known;
}

# Gives its text back, of one that no world has taken.
fn kiran_radioactive_drop(r: *KiranRadioactiveSource): i64

# Something that is half as active after so many seconds. Returns 1, or 0 without memory.
fn kiran_radioactive_init(r: *KiranRadioactiveSource, isotope: Str, half_life: f64, activity: f64): i64
```
