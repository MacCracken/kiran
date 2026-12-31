# 027 — Plants that grow, germs that multiply, stones that decay and legs that get tired

**Status**: Accepted (the maintainer decided on what it does and on its words, 2026-12-30)
**Date**: 2026-12-31

## Context

1.1.0 has seven components for living things and chemistry. They are numbers that never change: an oak stays as tall as it was planted, a thousand germs stay a thousand, a radioactive stone is as active for ever, and nobody who runs gets tired unless the game says so.

## Decision

**Four things go by themselves** (the maintainer), and a cell, a solution and a rock stay numbers.

- **Plants grow** (`kiran-plants`), more in summer than in winter and less where it is dry. The entity gets larger along with its plant, and a game is told of each new stage.
- **Germs multiply** until there is no more room for them, and **what is radioactive gets weaker** by its half-life (`kiran-biology`, `kiran-decays`).
- **Who runs gets tired** (`kiran-biology`): kiran sees how far an entity has moved and how much higher it is. It slows nobody down; the game asks how tired somebody is.
- **A level has a word for each** (the maintainer): `plant`, `germs`, `decays` and `runner`. A saved level has what is true by then.

### Time and date

- **Plants, germs and stones go by the time of the world**, tired legs by the game's own seconds, as they belong to what a player does right now.
- **A step looks how much time has gone by since the last one**, and takes no length of its own. So a game can call it in each frame or once in a minute, and nothing is lost or counted twice. A plant counts from the first step that sees it.
- **All of it is worked out from its beginning.** A summer at once is the same as a summer in frames, to the last bit. What the game writes, a height or a number of germs, is a new beginning.
- **A world has a date and a place** (the maintainer): the first day of spring at 45° north, unless `kiran_world_set_date` says something else. A year has 365 days.

### Plants

- **The size in a level is that of the grown plant** (the maintainer). An oak of 3 m out of 28.4 is shown at 11 % of it, so that one model serves for every age. Whoever writes another size into the entity says how large it is once it is grown. A game with a model for each stage sets `sizes` to false.
- **How tall an oak is at which age is forestry's curve**, A (1 - e^(-k t))^p by Chapman and Richards, with vanaspati's numbers since 2.2.1. They are fitted to the yield tables of the Forestry Commission (Booklet 34, 1971, table 70): 8.4 m after 20 years, 18.1 after 50, 25.2 after 100. A culm of bamboo goes by the same law (Yen, 2016), and is grown in one season.
- **Any other plant grows by Verhulst's law**, a grass by vanaspati's numbers and one of the game's own by those that it says. A day counts by its length, as vanaspati has it: nothing for 8 hours of light and all for 16. Below 0.56 of the water that soil can hold a plant grows in proportion less (Sadras and Milroy, 1996). It never dies of thirst, and doesn't shrink.
- **`grows_to` and `grown_after`** (the maintainer) say it for any other plant, or for one that is to be slower: the metres, and the years to 95 % of them from a hundredth on, winters included and with enough water, at whatever latitude.
- **Its weight is 1.1.0's** `mature` for each height: 0.1, 0.5 and 0.3 kg a metre for leaves, stem and roots.
- **A plant that a game makes `Dormant` rests** until it is something else again.

### Germs and stones

- **Germs** go by Verhulst's law as well. A `doubles_after` below 0 are such as die, half of them in that time, and 0 such as stay as many. They are full within a twentieth of what there is room for.
- **A stone needs only its name**: tanmatra has the half-lives of 114 isotopes, from NUBASE2020. Any other name needs a `half_life`.

### Legs

- **How hard it is to go** is Taylor, Heglund and Maloiy's law (1982) from 62 kinds of mammals and birds: 10.7 M^−0.316 v + 6.03 M^−0.303 watts for each kg, by the mass M in kg and the speed v in m/s. It holds for two legs as for four, so a wolf, a horse and a player go by the same one. Climbing takes four times what it lifts (Margaria, 1968), and going down nothing. Rest is Kleiber's 70 kcal a day for each kg^0.75.
- **Two reserves**, those of rasayan: one for sprints, that comes back by half in half a minute, and one for the long run, that a night fills again. Tired is as much as the emptier one says. Above six times rest somebody is out of breath.
- **Whoever isn't `active` is carried**, in a car or on a horse, and gets no more tired. `kiran_runner_put` says that somebody was put elsewhere and didn't run there.

## Consequences

- **Positive** — A forest, a plague and a stamina bar without code, in a level that anybody can read.
- **Positive** — Every number is within 1 ulp of the exact one, by nine references of the oracle.
- **Neutral** — An oak takes as long as an oak: half grown after 35 years. A game that wants one sooner says `grown_after`, or lets the world's time go faster.
- **Negative** — What a plant collides with doesn't grow along. Its trunk is as large from the beginning as it will be, or the game sets it at a new stage.
- **Negative** — Somebody who swims or flies is taken to run as fast. Both take less.
- **Neutral** — Sick people, clouds of radiation and soil that dries are the game's. Weather comes with phase 10.4.

## Alternatives considered

- **The size in a level as it is now.** Then every age needs its own size, and a model of a grown tree has to be made small by hand.
- **No winter until a game says where it is.** Seasons are forgotten then, as nothing shows that they are missing.
- **A step with a length**, as animals have it. A plant needs to know which part of the year has gone by, and a step that is forgotten would be lost for good.
- **sharira's muscles for tired legs.** Its model is for a muscle that holds a load: somebody who runs at half their strength would be done after two minutes.
