# kiran-decays.cyr

dist/kiran-decays.cyr: what is radioactive gets weaker. It goes behind that and tanmatra.cyr.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## decays

What is radioactive gets weaker, by the time of the world: half as active after each half-life. Those
of 114 isotopes are tanmatra's, from NUBASE2020.

```cyrius
kiran_decays_start(world, &err)?;
var r: KiranRadioactiveSource;
var cobalt = str_from("Co-60");
if (kiran_radioactive_init(&r, cobalt, kiran_isotope_half_life(cobalt), 1000000.0) == 1) {
    kiran_set(world, stone, &r, &err)?;
}
```

```cyrius
# once in a frame, or once in a minute: it comes to the same
kiran_world_time_pass(world, 1.0 / 60.0, &err)?;
kiran_decays_step(world, &err)?;
```

As with germs, a stone counts from the first step that sees it.

```cyrius
# The half-life of an isotope such as "C-14" or "Tc-99m", in seconds: without an end for one that nobody has ever seen
# decay, and 0 for one that tanmatra doesn't know. _KIRAN_DECAYS_OF (words.cyr) has their names in its order.
fn kiran_isotope_half_life(name: Str): f64

# What the steps need. A resource.
struct KiranDecays { seen: KiranWorldSeen; }

# Lets all that is radioactive and active decay for as long as the world's time has gone on since the last step. `Ok`
# with how many these are, or `Err` in a world without kiran_decays_start.
fn kiran_decays_step(w: *KiranWorld, err: *KiranError): Result

# Lets what is radioactive in a world decay from now on, and levels say what is. So it comes before any level is
# spawned. `Err` without memory.
fn kiran_decays_start(w: *KiranWorld, err: *KiranError): Result
```
