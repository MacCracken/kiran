# Plants, germs, radioactive stones and tired legs

What grows, multiplies, decays and gets tired. The decision behind it is [ADR 027](../adr/027-what-lives-and-what-decays.md).

## What to list

`cyrius deps --features biology,chemistry` brings the libraries. Behind the core:

| For | Bundles, in this order |
|---|---|
| germs, and who gets tired | `kiran-biology` |
| plants | `kiran-biology`, `vanaspati`, `kiran-plants` |
| what is radioactive | `kiran-chemistry`, `tanmatra`, `kiran-decays` |

`tests/consumer_biology.cyr` is a program with all of them.

## In a level

```toml
[[entities]]
name = "Oak"
model = { source = "models/oak.glb" }              # a grown oak: it is shown as much smaller as it is younger
plant = { species = "oak", height = 3 }             # 18 m after fifty years; grown_after = 5 makes it quicker

[[entities]]
name = "Moonflower"
model = { source = "models/moonflower.glb" }
plant = { species = "moonflower", height = 0.1, grows_to = 1.5, grown_after = 0.5, water = 0.8 }

[[entities]]
name = "Wound"
germs = { species = "E. coli", count = 1000, most = 1000000, doubles_after = 1.4 }

[[entities]]
name = "Glowing stone"
decays = { isotope = "Co-60", activity = 1000000 }

[[entities]]
name = "Ann"
runner = { mass = 70 }
```

| Word | Needs | And, when nothing is said |
|---|---|---|
| `plant` | `species`; for another than oak, bamboo or grass also `grows_to` in m and `grown_after` in years | `height` in m (a seed), `water` from 0 to 1 (0.5) |
| `germs` | `species`, `count`, `most` | `doubles_after` in hours (1.4); below 0 half of them die in that time, and with 0 they stay as many |
| `decays` | `isotope`; for one that tanmatra doesn't know also `half_life` in hours | `activity` has to be said: how many atoms decay in a second |
| `runner` | `mass` in kg | `fatigue` (0), and `drained`, how much of the strength for a long run is gone (0) |

`kiran check` tells of mistakes, prefabs can have all of them, and a saved level has what is true by then.

## In a game

```
kiran_plants_start(world, &err)?;                          # before levels are spawned
kiran_germs_start(world, &err)?;
kiran_decays_start(world, &err)?;
kiran_runners_start(world, &err)?;
kiran_world_set_speed(world, 3600.0, &err)?;               # an hour of the world in a second
...
# once in a frame, when everybody has moved
kiran_world_time_pass(world, dt, &err)?;
kiran_plants_step(world, &err)?;
kiran_germs_step(world, &err)?;
kiran_decays_step(world, &err)?;
kiran_runners_step(world, dt, &err)?;
```

- **Nothing grows without `kiran_world_time_pass`.** Plants, germs and stones look how much time of the world has gone by since their last step. A game can take that step once in a minute, too: it comes to the same. A forest should, as a hundred oaks take 1.5 ms.
- **Tired legs go by the game's own seconds**, and so `kiran_runners_step` takes a `dt`.
- **The date**: `kiran_world_set_date(world, 355.0, 60.0, &err)` is the shortest day, in Oslo. `kiran_world_day` tells which day it is. At first it is the first day of spring at 45° north.
- **A new stage** is a `KiranPlantStageChanged` among the events: change the model at `KIRAN_PLANT_FLOWERING`, or let fruit fall at `KIRAN_PLANT_FRUITING`. A game with a model for each stage sets `sizes` of the `KiranPlants` resource to false, and nothing gets larger by itself.
- **What a plant collides with** stays as large as when it is grown. For a trunk that grows, set `kiran_collider_size` at a new stage.
- **Cutting, watering, healing**: write `height`, `soil_water` or `population`. It goes on from there.
- **Rest**: a plant whose `stage` a game makes `KIRAN_PLANT_DORMANT` waits until it is something else again.
- **How tired somebody is**: `fatigue`, from 0 to 1. A sprint of half a minute takes 0.6, and half of that is gone after half a minute of rest. Two hours of steady running take as much, and that needs a night. `breathless` is true while it is more than breath can give. kiran slows nobody down.
- **In a car or on a horse** set `active` to false, and after a door to somewhere else call `kiran_runner_put(legs)`, or the way there counts as run.
- **How hard a way would be**: `kiran_runner_effort(70.0, 100.0, 20.0, 60.0)` for 100 metres with a climb of 20 in a minute. 1 is rest, and above 6 one is out of breath.
