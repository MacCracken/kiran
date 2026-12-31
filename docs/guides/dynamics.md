# Heat, blows and wings

How things cool, melt, break and fly. The decision behind it is [ADR 025](../adr/025-heat-blows-and-wings.md).

## What to list

`cyrius deps --features dynamics` brings the libraries. Behind the core:

| For | Bundles, in this order |
|---|---|
| heat | `kiran-dynamics`, `ushma`, `kiran-heat` |
| heat between bodies | besides, a bundle for physics, and `kiran-heat-bodies` |
| what breaks | a bundle for physics, `kiran-dynamics`, `dravya`, `kiran-wear` |
| wings | `kiran-physics-3d`, `kiran-dynamics`, `pavan`, `kiran-wings` |

`tests/consumer_dynamics.cyr` is a program with all of them.

## In a level

```toml
[[entities]]
name = "Pan"
heat = { of = "iron", mass = 2, temperature = 250 }        # °C
physics = { body_type = "static", collider = { shape = "box", half_extents = [0.2, 0.05, 0.2] } }

[[entities]]
name = "Window"
breaks = { of = "glass", strength = 20 }                   # MPa
physics = { body_type = "static", collider = { shape = "box", half_extents = [0.003, 1, 1] } }

[[entities]]
name = "Glider"
physics = { body_type = "dynamic", collider = { shape = "box", half_extents = [0.25, 0.2, 1] } }
[[entities.children]]
name = "Left wing"
position = [-2, 0, 0]
wing = { area = 4, angle = 4 }                             # m², degrees
```

| Word | What it says | What it may say besides |
|---|---|---|
| `heat` | `of`, `mass` in kg | `temperature` in °C (20), `area` in m² (a cube's), `exchange` in W/(m²·K) (10), `emissivity` (0.9), `share` |
| `breaks` | `of` | `strength` in MPa (the material's), `damage` from 0 to 1 (0) |
| `wing` | `area` in m² | `angle` in degrees (0), `ratio`, how many times longer than deep (6), `drag` (0.02), `stall` in degrees (15) |

`heat` is of copper, aluminum, iron, steel, glass, water, air, wood, concrete or diamond. `breaks` is of steel, aluminum, copper, titanium, glass, rubber, concrete, wood, carbon fiber, stainless steel, cast iron, brass or plastic. Prefabs can have all of it. A saved level has what is true by then: how hot, how worn, and how much of the ice has melted (`share`).

## In the game

```cyrius
kiran_physics_start(world, 0, &err)?;                      # these before any level is spawned
kiran_heat_start(world, 293.15, &err)?;                    # 20 °C all around, in K
kiran_heat_by_bodies(world, &err)?;
kiran_wear_start(world, &err)?;
kiran_wings_start(world, &err)?;
kiran_wings_wind(world, 5.0, 0.0, 0.0);                    # m/s

# in each step
kiran_physics_step(world, &err)?;                          # blows and wings go along with it
kiran_heat_run(world, dt, &err)?;                          # or once in a second, with 1.0

var many = kiran_drain<KiranBroken>(events);               # `entity`, and `by` whom
many = kiran_drain<KiranPhaseChange>(events);              # `entity`, what it `was`, and what it `is`
```

## Heat

- **A stove** is something warm whose `temperature` the game sets again in each frame, or that gets its power: `kiran_thermal_heat(pan, 1500.0 * dt)` for 1,500 W.
- **Without bodies** `kiran_heat_touch(world, pan, egg, 1, &err)` says that two touch, and with 0 that they have parted.
- **Something of the game's own**: `kiran_thermal_init` with its numbers, and `kiran_thermal_points` for where it melts and boils.
- **It takes as long as it does.** 100 g of ice in a hot pan of iron take a quarter of an hour, as only one side of a cube touches. For a game that is in a hurry, give `kiran_heat_run` more seconds than have passed.

## What breaks

A ball of these materials that falls on a floor of concrete breaks from this height on. It doesn't matter how large it is.

| Glass | Concrete | Copper | Wood | Cast iron | Brass | Steel | Plastic |
|---|---|---|---|---|---|---|---|
| 8 m | 5 m | 31 m | 60 m | 64 m | 71 m | 94 m | 104 m |

These are solid. A drinking glass is hollow and thin, and so is a crate: that is what `strength` is for. The height goes with it by the power of 5/3: glass of 10 MPa instead of 45 breaks from 0.65 m on, and one of 20 from 2 m.

- **Thin things break easily**: a pane of 6 mm by a stone at walking pace.
- **Small blows add up.** Half the strength, 1,024 times, breaks it as well. `fatigue_damage` says how far it is, from 0 to 1, for cracks in a texture.
- **How something is swung counts.** It is the speed of the place where it hits, across the surface: a hammer by its head, and a crate that slides along a wall hardly at all.
- **Mending** is `fatigue_damage = 0.0`. It can break again then.
- **Whoever is no material** doesn't give at all, and never breaks. Leave the ground without `breaks`, unless it is to break.

## Wings

- **A wing looks along -z**, as cameras do, and y is above it. A fin is a wing that is turned by 90° around z.
- **A wing sits on a body, or on something that hangs on one.** Each is pushed where it is. That is what makes a plane turn.
- **A plane that flies by itself** has its weight a little before its wings' middle, a small wing far behind as a tail, turned up less than the large ones, and a fin.
- **Steering** is `kiran_aero_angle(elevator, 0.05)`, in radians: a tail for up and down, the ends of both wings the other way round for rolling, and the fin for the side.
- **An engine** is a push: `kiran_physics_push(physics, plane, ImForce_new(...))` before the step.
- **The weight** comes from physics: 1 kg for each m³ of the collider, unless the level says `mass = 20` in its `physics`, in kg, or the game `kiran_collider_mass`.
- `force` of the `KiranAeroSurface` says what the air did in the last step, in N along the axes of the world.
