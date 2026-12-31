# 028 — Planets that go round, weather that is felt, and chance that draws

**Status**: Accepted (the maintainer decided on what it does and on its words, 2026-12-30 and 2026-12-31)
**Date**: 2026-12-31

## Context

1.1.0 has four components for the sky and for a people: something in an orbit, a zone of weather, a culture and a source of chance. They are numbers and texts that never change. A moon stays where it was put, nobody gets wet, and a loot table has to be drawn from by the game.

## Decision

**Planets go round, weather acts, and chance draws numbers** (the maintainer). Cultures stay labels.

### Orbits

- **A level says what one sees** (the maintainer): `orbit = { radius = 40, period = 27.3 }`, in metres around the entity that it hangs on, and in days of the world. Its shape, its tilt and where it begins can be left out.
- **By Kepler's laws**, faster where it is near. In the game's own units a body needs no period: it follows from the masses of the two, as in 1.1.0's Earth and Moon.
- **kiran puts the entity there**, by its `KiranTransform`. A moon hangs on its planet, and the planet on its sun. Seen from above it goes against the clock, as the planets do seen from the north, and begins on the side of x.
- **By the time of the world**, and worked out as a part of the period. A year at once is the same as a year in frames, to the last bit.

### Weather

- **A climate is everywhere, or within a reach** (the maintainer). The innermost one wins, and each fades in the last fifth of its reach. So one walks from a desert into snow without a step between them. Outside of all climates a world is as if it had none.
- **What a level or a game says stays** (the maintainer). What they change goes over in two hours of the world, or as many as `changes_in` says. When it is halfway there, an event tells of it.
- **The temperature that is said is the mean of that day and its night.** By the hour it is up to seven degrees warmer or colder under a clear sky, and hardly at all under clouds; by the season it goes up and down as well. A game that wants none of that sets `follows` to false.
- **What it does by itself** (the maintainer), each in a small bundle of its own, for games that have both:
  - things cool and warm up in it (`kiran-weather-heat`)
  - wind carries wings (`kiran-weather-wings`), and pushes bodies (`kiran-weather-bodies`)
  - rain waters plants (`kiran-weather-plants`)
  - rain, wind and thunder are heard (`kiran-weather-audio`), and inside a room less of them
- **The sun crosses the sky**, clouds dim it, and it is grey under them and dark at night. **A level that has a sun of its own fixes it** (the maintainer): then all of that is as before. Nothing is added to the world for it: whoever draws asks a resource, `KiranSky`, for the place of the camera, and a game can make one itself.
- **The north is where -z points**, and the east where x does. A day begins at midnight.
- **The wind only pushes bodies whose mass is said.** One for which nobody has said it weighs a kilogram for each cubic metre, about as much as air, and every crate of an old level would fly away.
- **Lightning is an event with a distance**, three times in a minute of the game in a storm. Its thunder comes as much later as it is away. It goes by a seed, so the same game has the same storm.

### The formulas

| What | By |
|---|---|
| Where a planet is | Kepler's equation, falak's answer brought to 40 digits by Newton's rule |
| How far north the sun is | badal's -23.44° cos(360° (day + 10) / 365), at every hour and not only at noon |
| How bright it is | the air in its way by Kasten and Young (1989), of which 0.7^(air^0.678) lets through (Meinel and Meinel, 1976) |
| What clouds leave | 1 - 0.75 n^3.4 (Kasten and Czeplak, 1980), and badal's shares of what comes straight |
| The seasons | 27 K times the sine of the latitude between the warmest and the coldest day (Gorczyński, 1920; between Berlin and Moscow), warmest on day 201 |
| Day and night | badal's: six hours of what the sun gives at noon and not at midnight, into a kilometre of air |
| How much falls | badal's for these clouds: 4 mm an hour as rain, 1 as snow, 10 in a thunderstorm |
| How wind pushes | half the density of the air times a quarter of the surface (Cauchy) times the speed squared, to the end of the step |
| How rain sounds | a step louder at 2.5, 10 and 50 mm an hour, as the WMO names it |
| How loud thunder is | twice garjan's at a hundred metres, for the first kilometre, and then less by the distance. Real thunder begins some 60 dB above the rain, which no loudspeaker has room for; by the distance alone it was drowned from half a kilometre on (2026-12-31, phase 11.1) |

### Chance

- **Each source has a row of its own**, so that what one draws changes nothing for another. The row follows from the seed of the world and the entity, or from a seed of its own.
- **pramana draws**: uniform, normal and Poisson, the same numbers on every target.
- **No word for levels.** What is drawn, and when, is the game's.

## Consequences

- **Positive** — One line in a level makes a rainy valley in which tea cools, leaves fly, grass grows and thunder rolls, and another one a moon.
- **Positive** — Twelve new references of the oracle by two methods: every number is within 1 ulp of these formulas, on every target.
- **Neutral** — jyotish, tara, brahmanda, itihas and sankhya aren't used, as nothing in kiran asks them anything. A game lists them itself.
- **Negative** — A climate takes 15 µs in a frame, a planet up to 36. A thousand planets are too many for a frame.
- **Negative** — Rain fills the soil, and nothing dries it but the game. Otherwise an oak in a level with a clear sky would never grow.
- **Negative** — One doesn't see rain, snow, fog or lightning yet. The numbers and the events are there for a game that draws them.
- **Negative** — It is as warm on a mountain as in the valley, and a moon gives no light.

## Alternatives considered

- **Orbits by their real mass and distance only**, as in 1.1.0. Nobody can place a moon 384,400 km away by hand.
- **Weather that changes by chance.** It is livelier, but a level couldn't count on sunshine.
- **A sun that is an entity.** It would be in saved levels, on other machines, and among whatever a game counts.
- **Wind that pushes every body.** See above.
- **Soil that dries by the sun and the wind** (FAO-56, which badal has). It is on the roadmap, together with rain that comes and goes.
