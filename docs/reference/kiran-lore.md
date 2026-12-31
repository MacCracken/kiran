# kiran-lore.cyr

dist/kiran-lore.cyr: cultures, and what is up to chance, in numbers. It goes behind the core.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## lore

Who a people is, and what is up to chance. Here are their numbers and texts. A culture is a label for the
game, and kiran does nothing with it. What is up to chance is drawn by chance.cyr, which is in a bundle of its own,
behind pramana. What more there is to know of all this is in itihas, sankhya, varna and pramana, which a game lists
itself.

```cyrius
var norse: KiranCultureProfile;
if (kiran_culture_init(&norse, str_from("Norse"), str_from("no"), str_from("gregorian")) == 1) {
    kiran_set(world, village, &norse, &err)?;
}
```

```cyrius
# What the JSON of a KiranCultureProfile says: the civilization, its language, as an ISO 639 code or any other word, its
# calendar and its era, all texts of its own.
struct KiranCultureProfile { civilization: Str; language: Str; calendar: Str; era: Str; active: bool; }

# Gives its texts back, of one that no world has taken.
fn kiran_culture_drop(c: *KiranCultureProfile): i64

# A people with its language and its calendar, and no era. Returns 1, or 0 without memory.
fn kiran_culture_init(c: *KiranCultureProfile, civilization: Str, language: Str, calendar: Str): i64

# Says in which era it is. Returns 1, or 0 without memory: then it is in the one that it was.
fn kiran_culture_era(c: *KiranCultureProfile, era: Str): i64

# What the JSON of a KiranStochasticSource says, and the first fields of one.
struct KiranStochasticSourceDef { distribution: Str; param_a: f64; param_b: f64; active: bool; }

# Something that is up to chance: how that is spread, `uniform`, `normal` or `poisson`, a text of its own, and two
# numbers for it: the least and the most, the mean and how far around it (its standard deviation), or how many there are
# on average.
#
# `last_sample` is what was drawn last. chance.cyr goes by the rest: each source has a row of numbers of its own, by its
# `seed`, which is `at` this place, once it has begun; for a seed of 0 the world and its entity say which.
struct KiranStochasticSource {
    distribution: Str; param_a: f64; param_b: f64; active: bool; last_sample: f64; seed; at;
}

# Gives its text back, of one that no world has taken.
fn kiran_stochastic_drop(s: *KiranStochasticSource): i64

# Any number from `min` to below `max`, each as likely. Returns 1, or 0 without memory.
fn kiran_stochastic_uniform(s: *KiranStochasticSource, min: f64, max: f64): i64

# A number around `mean`, by the bell curve: two of three are no more than `std_dev` away. Returns 1, or 0 without
# memory.
fn kiran_stochastic_normal(s: *KiranStochasticSource, mean: f64, std_dev: f64): i64

# How many times something happens that happens `lambda` times on average. Returns 1, or 0 without memory.
fn kiran_stochastic_poisson(s: *KiranStochasticSource, lambda: f64): i64
```
