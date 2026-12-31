# kiran-chance.cyr

dist/kiran-chance.cyr: draws from it. It goes behind that and pramana.cyr.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## chance

Draws numbers from what is up to chance: loot, how many wolves there are, when the next cart comes. The
numbers and how they are spread are pramana's.

```cyrius
kiran_chance_start(world, 7, &err)?;                       # a seed: the same one gives the same game again
var wolves: KiranStochasticSource;
if (kiran_stochastic_poisson(&wolves, 3.0) == 1) { kiran_set(world, forest, &wolves, &err)?; }
var many: f64[1];
kiran_chance_draw(world, forest, &many, &err)?;            # 3.0 on average
```

Each source has a row of its own, so that what one draws doesn't change what another gets. The same numbers come on
every target.

```cyrius
# The chance of a world, a resource: its `seed`.
struct KiranChance { seed; }

# Draws the next number of a source into `out`, and into its `last_sample`. One that isn't active draws nothing, and
# gives the last one again. A spread of nothing, such as from 3 to 3, gives always the same. `Ok`, or `Err` for a spread
# that there isn't.
fn kiran_stochastic_draw(s: *KiranStochasticSource, out: *f64, err: *KiranError): Result

# The same for the source of an entity. One without a seed gets that of its world and its entity. `Err` for an entity
# without one as well, and in a world without kiran_chance_start.
fn kiran_chance_draw(w: *KiranWorld, entity, out: *f64, err: *KiranError): Result

# Gives a world its seed. What has drawn already goes on as it was. `Err` without memory.
fn kiran_chance_start(w: *KiranWorld, seed, err: *KiranError): Result
```
