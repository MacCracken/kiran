# kiran-astronomy.cyr

dist/kiran-astronomy.cyr: what goes round, and weather, in numbers. It goes behind the core.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## astronomy

What is in the sky: whatever goes round something else, and the weather of a place. Here are their
numbers. What goes round is in orbits.cyr, and weather that is felt in weather.cyr, each in a bundle of its own. What
more there is to know of all this is in falak, jyotish, tara, brahmanda and badal, which a game lists itself.

```cyrius
var moon: KiranCelestialBody;
if (kiran_celestial_circular(&moon, str_from("Moon"), mass, 384400000.0) == 1) { kiran_set(world, e, &moon,
```

```cyrius
# What the JSON of a KiranCelestialBody says, and the first fields of one.
struct KiranCelestialBodyDef {
    name: Str; mass: f64; semi_major_axis: f64; eccentricity: f64; inclination: f64; true_anomaly: f64; active: bool;
}

# Something that goes round the entity that it hangs on: its name, a text of its own, its mass in kg, half of the
# longest way across its orbit in m, how far that is from a circle, from 0 for one to below 1, by how many radians it is
# tilted, and how many radians it has gone since it was nearest.
#
# orbits.cyr goes by the rest: it is round in `period` seconds of the world, or for 0 as Kepler's third law has it for
# its mass and that of the other. `turns` says how far it is, as a part of the period, and `seen` and `shape` which true
# anomaly and which eccentricity that is for, if `known` is 1.
struct KiranCelestialBody {
    name: Str; mass: f64; semi_major_axis: f64; eccentricity: f64; inclination: f64; true_anomaly: f64; active: bool;
    period: f64; turns: KiranWide; seen: f64; shape: f64; known;
}

# Gives its text back, of one that no world has taken.
fn kiran_celestial_drop(b: *KiranCelestialBody): i64

# Something of so many kg on an ellipse, that is nearest now. Returns 1, or 0 without memory.
fn kiran_celestial_elliptical(b: *KiranCelestialBody, name: Str, mass: f64, radius: f64, eccentricity: f64): i64

# The same on a circle.
fn kiran_celestial_circular(b: *KiranCelestialBody, name: Str, mass: f64, radius: f64): i64

# Tilts its orbit by so many radians: a quarter of the way round from its nearest point it is as much higher.
fn kiran_celestial_inclination(b: *KiranCelestialBody, inclination: f64): i64

# What the sky is like. Append-only.
enum KiranWeatherCondition {
    KIRAN_WEATHER_CLEAR = 0; KIRAN_WEATHER_PARTLY_CLOUDY = 1; KIRAN_WEATHER_OVERCAST = 2; KIRAN_WEATHER_RAIN = 3;
    KIRAN_WEATHER_SNOW = 4; KIRAN_WEATHER_THUNDERSTORM = 5; KIRAN_WEATHER_FOG = 6;
}

# What the JSON of a KiranWeatherZone says, and the first fields of one.
struct KiranWeatherZoneDef {
    temperature: f64; pressure: f64; humidity: f64; wind_speed: f64; wind_direction: f64; cloud_cover: f64;
    condition: KiranWeatherCondition; active: bool;
}

# The weather around an entity, or that of the whole world for a `reach` of 0: how warm it is, in K, and how high the
# pressure of the air, in Pa; how humid it is, from 0 to 1; how fast the wind goes along the ground, in m/s, and where
# it comes from, in radians from the north to the east; how much of the sky is cloudy, from 0 to 1; and what it is like.
# The north is where -z points. `rises` is how fast the air goes up, and `falls` how many mm of water come down in an
# hour, or 0 for as much as is usual when it rains or snows. All of that is what a game says and changes, and `reach` is
# how many m it is felt.
#
# weather.cyr goes by the rest, the way from what was said before to what is said now: it goes from `was` to `goes`,
# which are numbers as _KiranAir has them, for `since` seconds, of `over` hours in all. `day` is when the temperature
# was said, `shown` which condition it has by now, and it has begun if `known` is 1. `charge` and `until` are for its
# lightning.
struct KiranWeatherZone {
    temperature: f64; pressure: f64; humidity: f64; wind_speed: f64; wind_direction: f64; cloud_cover: f64;
    condition: KiranWeatherCondition; active: bool; rises: f64; falls: f64; reach: f64;
    was: f64[_KIRAN_WEATHER_NUMBERS]; goes: f64[_KIRAN_WEATHER_NUMBERS]; since: KiranWide; over: f64; day: KiranWide;
    shown: KiranWeatherCondition; known; charge: KiranWide; until: f64;
}

# A clear sky at 15 °C, without wind, in the whole world.
fn kiran_weather_standard(z: *KiranWeatherZone): i64

# Says how warm it is, in K, as the mean of a day and its night.
fn kiran_weather_temperature(z: *KiranWeatherZone, temperature: f64): i64

# Says how humid it is, from 0 to 1: anything else is the nearer of the two.
fn kiran_weather_humidity(z: *KiranWeatherZone, humidity: f64): i64

# Lets the wind go so fast, in m/s, and come from there, in radians: 0 for the north, π / 2 for the east.
fn kiran_weather_wind(z: *KiranWeatherZone, speed: f64, direction: f64): i64

# Says what it is like.
fn kiran_weather_condition(z: *KiranWeatherZone, condition: KiranWeatherCondition): i64

# The same as a direction: the air goes so many m/s along each axis of the world. Its speed along the ground and where
# it comes from are those nearest to it.
fn kiran_weather_blow(z: *KiranWeatherZone, x: f32, y: f32, south: f32): i64

# How fast the air goes to the east and to the south, along x and z, into the two f64s at `out`.
fn kiran_weather_blows(z: *KiranWeatherZone, out: *f64): i64
```
