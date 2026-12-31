# kiran-plants.cyr

dist/kiran-plants.cyr: plants that grow. It goes behind that and vanaspati.cyr.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## plants

Plants that grow, on vanaspati, by the time of the world: more in summer than in winter, and less where
it is dry. One sees it, as the entity gets larger along with its plant, and a game is told of each new stage.

```cyrius
kiran_plants_start(world, &err)?;
var oak: KiranPlantState;
if (kiran_plant_seed(&oak, str_from("oak")) == 1) { kiran_set(world, tree, &oak, &err)?; }
```

```cyrius
# once in a frame, or once in a minute: it comes to the same
kiran_world_time_pass(world, 1.0 / 60.0, &err)?;
kiran_plants_step(world, &err)?;
```

The entity's size is that of the grown plant. kiran shows it as much smaller as it is younger, and so whoever writes
another size says how large it is once it is grown.

A day counts as much as vanaspati's vanaspati_growth_modifier_at has it: nothing for 8 hours of daylight, all for 16,
by the date and the latitude of the world (world_time.cyr). Below 0.56 of the water that the soil can hold it grows in
proportion less (Sadras and Milroy, 1996). How tall it gets by that is Verhulst's law, as in vanaspati's models of an
oak, a bamboo and a grass. Any other plant needs its own `grows_to` and `grown_after`.

```cyrius
# An event: the plant of `entity` has got from one KIRAN_PLANT_* to another.
struct KiranPlantStageChanged { entity; was: KiranPlantStage; now: KiranPlantStage; }

# What the steps need. A resource. `sizes` is for the game to set: whether entities get larger along with their plants,
# which a game doesn't want that has a model for each stage. The rest is kiran's: up to when it has let plants grow,
# and the light of each day of the year at a `latitude`, `light`, with the sums of all days before each, `sums`.
struct KiranPlants { seen: KiranWorldSeen; sizes: bool; latitude: f64; light; sums; }

# How a plant grows: how tall it gets, 0 for one that nothing is known of, how tall it is when it begins, how fast it
# grows in a day of full light, and the shape of its curve if that is one of forestry's, or 0 where it is Verhulst's.
struct KiranPlantCurve { top: f64; first: f64; rate: KiranWide; shape: f64; }

# Lets all plants that are active grow for as long as the world's time has gone on since the last step. For each that
# has got to another stage there is a KiranPlantStageChanged. A plant that a game makes KIRAN_PLANT_DORMANT rests until
# it is something else again. `Ok` with how many have got further, or `Err` without memory, and in a world without
# kiran_plants_start.
fn kiran_plants_step(w: *KiranWorld, err: *KiranError): Result

# Lets the plants of a world grow from now on, and levels say where some are. So it comes before any level is spawned.
# A world without KiranEvents gets some. `Err` without memory.
fn kiran_plants_start(w: *KiranWorld, err: *KiranError): Result
```
