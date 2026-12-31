# Planets, weather and chance

What goes round, what the weather does, where the sun stands, and what is up to chance. The decision behind it is [ADR 028](../adr/028-planets-weather-and-chance.md).

## What to list

`cyrius deps --features astronomy,world` brings the libraries. Behind the core:

| For | Bundles, in this order |
|---|---|
| planets and moons | `kiran-astronomy`, `falak`, `kiran-orbits` |
| weather, and the sun in the sky | `kiran-astronomy`, `badal`, `kiran-weather` |
| weather that warms and cools | `kiran-weather-heat`, behind `kiran-heat` as well |
| wind that carries wings | `kiran-weather-wings`, behind `kiran-wings` as well |
| wind that pushes bodies | `kiran-weather-bodies`, behind one of the bundles for physics as well |
| rain that waters plants | `kiran-weather-plants`, behind `kiran-plants` as well |
| weather that is heard | `kiran-weather-audio`, behind `kiran-audio-made` as well |
| cultures, and sources of chance | `kiran-lore` |
| numbers that are drawn | `kiran-lore`, `pramana`, `kiran-chance` |

`tests/consumer_astronomy.cyr` is a program with all of them but wings, which are in `tests/consumer_dynamics.cyr`.

## In a level

```toml
[[entities]]
name = "Planet"
position = [0, 500, -900]
model = { shape = "ball" }

[[entities.children]]
name = "Moon"
model = { shape = "ball" }
orbit = { radius = 40, period = 27.3 }              # in m, and in days of the world

[[entities]]
name = "Valley"
climate = { temperature = 18 }                      # the whole world, as it has no reach

[[entities]]
name = "Rainy corner"
position = [300, 0, 0]
climate = { condition = "rain", temperature = 8, wind = [4, 0, 1], reach = 200 }
```

| Word | Needs | And, when nothing is said |
|---|---|---|
| `orbit` | `radius` in m, `period` in days | `eccentricity` (0, a circle; below 1), `inclination` in degrees (0, level), `at`: where it begins, in degrees from its nearest point (0) |
| `climate` | nothing | `condition` ("clear"), `temperature` in °C as the mean of the day and its night (15), `wind` in m/s along x, y and z, `clouds` from 0 to 1, `humidity` from 0 to 1 (0.5), `pressure` in hPa (1013.25), `falls` in mm an hour, `reach` in m (the whole world) |

A `condition` is `clear`, `partly cloudy`, `overcast`, `rain`, `snow`, `thunderstorm` or `fog`. Each has its clouds: half of the sky for `partly cloudy`, and all of it for those behind it. Rain, snow and thunderstorms have so much falling as is usual, 4, 1 and 10 mm of water an hour, unless `falls` says how much.

`weather` is another word: a sound at a place, such as a waterfall or a fire.

`kiran check` tells of mistakes, prefabs can have both, and a saved level has what is true by then.

## In a game

```
kiran_orbits_start(world, &err)?;                          # before levels are spawned
kiran_weather_start(world, &err)?;
kiran_heat_by_weather(world, &err)?;                       # each for what the game has, behind its own start
kiran_wings_by_weather(world, &err)?;
kiran_physics_by_weather(world, &err)?;
kiran_plants_by_weather(world, &err)?;
kiran_audio_hear_weather(world, &err)?;                    # behind kiran_audio_make_sounds
kiran_world_set_date(world, 172.25, 52.0, &err)?;          # six in the morning on the longest day, in Berlin
kiran_world_set_speed(world, 60.0, &err)?;                 # a day in 24 minutes
...
# once in a frame
kiran_world_time_pass(world, dt, &err)?;
kiran_weather_run(world, dt, &err)?;
kiran_orbits_step(world, &err)?;
```

- **A change takes two hours of the world.** For a game whose time goes as fast as ours that is two hours of play, so set `kiran_resource_mut<KiranClimates>(world).changes_in` to what fits, or to 0 for at once. `kiran_get<KiranWeatherZone>(world, valley).condition = KIRAN_WEATHER_SNOW;` is all that a game has to write.
- **How it is somewhere**: `kiran_weather_around(world, player, &here)`, or `kiran_weather_at(world, x, y, z, &here)`. A `KiranWeather` has the temperature in K, the pressure, the wind, the clouds, how much rain and snow fall, and how much fog and thunder there is.
- **What is told**: a `KiranWeatherChanged` when the weather of a climate has become another one, and a `KiranLightning` with how many metres it is away. A game that has a flash for it shows it then: the thunder comes by itself, a second for each 343 metres later.
- **The sun**: `kiran_sun_way(world, &way)` says where it stands. It lights a world that has no `light = { of = "sun" }` of its own. A level that has one keeps its light, whatever the weather. A game that draws by itself finds the sky in the resource `KiranSky`.
- **The seasons** follow the date and the latitude of the world. For a game that wants the same temperature day and night, set `follows` to false.
- **Wind pushes bodies whose `mass` is said** in their `physics`, and leaves all others where they are.
- **Rain only makes soil wetter**, 150 mm of it from dry to full. A game lets it dry again by writing `soil_water`.
- **Lightning goes by a seed**, `kiran_weather_seed(world, 7)`, and there are three of it in a minute; `lightning` says how many.

### In the units of the sky

A game can also take the real numbers. Then the time that something needs follows from the masses:

```
var earth: KiranCelestialBody;
kiran_celestial_elliptical(&earth, str_from("Earth"), mass_of_the_earth, 149598023000.0, 0.0167);
```

It goes round the entity that it hangs on, if that has a `KiranCelestialBody` with a mass. `kiran_orbit_period(world, entity)` says how many seconds that takes. Give the sun of such a level a small `size`, and all that hangs on it gets nearer along with it.

## Chance

```
kiran_chance_start(world, 7, &err)?;                       # the same seed gives the same game
var loot: KiranStochasticSource;
if (kiran_stochastic_normal(&loot, 100.0, 15.0) == 1) { kiran_set(world, chest, &loot, &err)?; }
var gold: f64[1];
kiran_chance_draw(world, chest, &gold, &err)?;             # around 100; it is in last_sample as well
```

`kiran_stochastic_uniform` draws any number between two, and `kiran_stochastic_poisson` how many times something happens that happens so many times on average. Each source has a row of its own. `kiran_stochastic_draw` draws from one that no entity has, by its `seed`.
