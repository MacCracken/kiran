# kiran-weather.cyr

dist/kiran-weather.cyr: the sun in the sky, and weather that goes over from one to another. It goes behind kiran-astronomy.cyr and badal.cyr.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## sky

The sun in the sky: where it stands by the date, the time of day and the latitude of a world, how brightly
it shines through clouds, and how light it is at dusk. The air and the clouds are badal's.

```cyrius
var way: f64[3];
kiran_sun_way(world, &way);                                # to the sun: east, up and south
```

The north is where -z points, and the east where x does. A day begins at midnight, and the sun is highest at noon.

```cyrius
# The sun and the season of a world at one moment: `days` since the beginning of a year, the sines and the cosines of
# the latitude, `north` and `level`, and of how far north the sun is, `tilt` and `across`; and how far it has gone from
# its highest place, `west` and `noon`. By how many K the day is warmer than the mean of the year, `warmer`, and the
# hour than the mean of a clear day, `swing`, is there after _kiran_season_warmth.
struct KiranSeason {
    days: KiranWide; north: KiranWide; level: KiranWide; tilt: KiranWide; across: KiranWide; west: KiranWide;
    noon: KiranWide; warmer: KiranWide; swing: KiranWide;
}

# Where the sun of a world is by now, as the way to it: to the east, up and to the south, x, y and z of something 1 m
# long, into the three f64s at `out`. It is down while the second one is below 0.
fn kiran_sun_way(w: *KiranWorld, out: *f64): i64

# How brightly it shines, 1 when it is overhead in a clear sky, by the sine of its height, `up`, and how much of the sky
# is cloudy, from 0 to 1.
#
# There is the more air in its way the lower it is (Kasten and Young, 1989), and 0.7^(air^0.678) gets through (Meinel
# and Meinel, 1976). It sets within its own width of 0.0093. Clouds leave 1 - 0.75 n^3.4 of all light (Kasten and
# Czeplak, 1980), and the more there are the more of that comes from all sides.
fn kiran_sun_light(up: f64, clouds: f64): f32

# The colour of the sky, red, green and blue, and how much light comes from all of it, into the four f32s at `out`: blue
# by day, grey under clouds, and nearly black at night, which begins when the sun is 6 degrees down.
fn kiran_sky_light(up: f64, clouds: f64, out: *f32): i64
```

## weather

The climates of a world: what a level or a game says of the weather, how that goes over into something
else within hours, how warm it is by the time of day and the season, and what of it is felt at a place.

```cyrius
kiran_weather_start(world, &err)?;                         # before any level is loaded
...
kiran_world_time_pass(world, dt, &err)?;                   # once in a frame, and then
kiran_weather_run(world, dt, &err)?;
var here: KiranWeather;
kiran_weather_around(world, player, &here);
```

```cyrius
climate = { condition = "rain", temperature = 8, wind = [4, 0, 1], reach = 200 }
```

A climate is that of the whole world, or is felt `reach` metres around its entity and fades in the last fifth of that.
Where several are felt the innermost wins: of two that reach as far, the one whose entity came later.

What weather does is in bundles of their own: heat, wings, bodies, plants and sound. The sky is for whoever draws.

```cyrius
# The weather at a place: these numbers, by their names, and what it is like.
struct KiranWeather {
    temperature: f64; pressure: f64; humidity: f64; wind: f64[3]; clouds: f64; rain: f64; snow: f64; fog: f64;
    thunder: f64; condition: KiranWeatherCondition;
}

# An event: the weather of a climate has become another one. That is told when it is halfway there.
struct KiranWeatherChanged { entity; was: KiranWeatherCondition; now: KiranWeatherCondition; }

# An event: lightning in the climate of `entity`, `far` metres away from whoever is in it. Its thunder comes after it.
struct KiranLightning { entity; far: f64; }

# A climate as it is by now: its numbers, how many mm of rain have fallen since the last time, where it is, if it is
# `placed`, and how much of it is felt at the place that was asked for last, `part`.
struct KiranClimate {
    entity; reach: f64; at: f64[9]; placed; condition: KiranWeatherCondition; now: f64[_KIRAN_WEATHER_NUMBERS];
    wet: f64; part: KiranWide;
}

# The climates of a world, a resource. For the game to set: in how many hours of the world the weather goes over into
# another one, `changes_in`, 2 at first, and 0 for at once; whether the temperature `follows` the time of day and the
# season; and how many times there is `lightning` in a minute of the game, in the middle of a thunderstorm.
#
# The rest is kiran's: `rows` has `count` KiranClimates with room for `room`, the widest first. `chance` is a generator
# of hisab's. `thunder` is called for each lightning, `fn(world, entity, far)`, and `along` after each run, `fn(world:
# *KiranWorld, err: *KiranError)`; `carried` says whether wings carry a body, `fn(world, entity)`. `above` is on whom
# those hang who ask how the weather is around them, while there are many: _kiran_climates_keep, `keeps` times by now.
struct KiranClimates {
    seen: KiranWorldSeen; changes_in: f64; follows: bool; lightning: f64; rows; count; room; chance: i64[2]; thunder;
    along: i64[2]; carried; above: KiranAboves; keeps;
}

# The weather at a place, as it was with the last run. Returns 1, or 0 in a world without kiran_weather_start.
fn kiran_weather_at(w: *KiranWorld, x: f64, y: f64, z: f64, out: *KiranWeather): i64

# The weather where an entity is, and that of the whole world for one without a place. Returns 1, or 0 in a world
# without kiran_weather_start.
fn kiran_weather_around(w: *KiranWorld, entity, out: *KiranWeather): i64

# Lets the weather go on for as long as the world's time has gone on since the last run, and thunder for `dt` seconds of
# the game. A climate that isn't active is felt nowhere, and one that has changed is told by a KiranWeatherChanged. `Ok`
# with how many climates there are; `Err` without memory, and in a world without kiran_weather_start.
fn kiran_weather_run(w: *KiranWorld, dt: f64, err: *KiranError): Result

# Lets lightning come by another row of chance: each `seed` has one, which is the same every time.
fn kiran_weather_seed(w: *KiranWorld, seed): i64

# Lets a world have weather from now on, and levels say which. So it comes before any level is spawned. The sun crosses
# its sky, for a world that has no sun of its own. A world without KiranEvents gets some. `Err` without memory.
fn kiran_weather_start(w: *KiranWorld, err: *KiranError): Result
```
