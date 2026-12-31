# kiran-dynamics.cyr

dist/kiran-dynamics.cyr: what things are made of, how hot they are, and wings, in numbers. It goes behind the core.

Written from the comments in the code by `scripts/reference.py`. [All bundles](README.md)

## dynamics

What things are made of and how that goes: fields, how strong a material is, how hot something is,
and wings. Here are their numbers. Heat that flows is in heat.cyr, what breaks in wear.cyr, and wings that carry in
wings.cyr, each in a bundle of its own; and what more there is to know of all this in bijli, dravya, ushma and
pavan, which a game lists itself.

```cyrius
var pan: KiranThermalBody;
kiran_thermal_init(&pan, 293.15, 80.2, 449.0, 1.5);          # K, W/(m·K), J/(kg·K), kg
kiran_thermal_heat(&pan, 20000.0);                         # J
```

All numbers are in SI units, as the libraries have them: K, m, kg, s, Pa. A level says °C, degrees and MPa.

```cyrius
# An electric field in V/m and a magnetic one in T, that an entity has around it. kiran does nothing with them.
struct KiranEmField { electric: f64[3]; magnetic: f64[3]; active: bool; }

# None at all, and active.
fn kiran_em_field_init(f: *KiranEmField): i64

# Gives it an electric field.
fn kiran_em_field_electric(f: *KiranEmField, x: f64, y: f64, z: f64): i64

# Gives it a magnetic field.
fn kiran_em_field_magnetic(f: *KiranEmField, x: f64, y: f64, z: f64): i64

# What the JSON of a KiranMaterialBody says, and the first fields of one.
struct KiranMaterialBodyDef {
    youngs_modulus: f64; poisson_ratio: f64; yield_strength: f64; density: f64; fatigue_damage: f64; active: bool;
}

# What a body is made of: how stiff that is, in Pa, how much it gives to the sides, from which stress on it stays
# bent, in Pa, and its density in kg/m³. `fatigue_damage` goes from 0 for new to 1 for broken.
#
# wear.cyr goes by the rest: `strength` is the stress of a single blow that breaks it, in Pa, or 0 for its yield
# strength, and `slope` how fast smaller blows add up: one of so many parts of the strength does that part to this
# power (Basquin's law, with -1 / slope as its exponent). `broken` is true once the game was told, `of` which of
# _KIRAN_BREAKS_OF it is, or -1, and `kept` the damage without any error.
struct KiranMaterialBody {
    youngs_modulus: f64; poisson_ratio: f64; yield_strength: f64; density: f64; fatigue_damage: f64; active: bool;
    strength: f64; slope; broken: bool; of; kept: KiranKept;
}

# A new body of a material with these numbers.
fn kiran_material_init(m: *KiranMaterialBody, youngs_modulus: f64, poisson_ratio: f64, yield_strength: f64,
  density: f64): i64

# Steel.
fn kiran_material_steel(m: *KiranMaterialBody): i64

# Aluminum of the kind 6061-T6, as the Aluminum Association has it (C12).
fn kiran_material_aluminum(m: *KiranMaterialBody): i64

# Whether a stress leaves it bent, by pulling, above 0, or by pushing, below.
fn kiran_material_is_yielded(m: *KiranMaterialBody, stress: f64): i64

# Whether it is broken.
fn kiran_material_is_failed(m: *KiranMaterialBody): i64

# Whether something is solid, liquid or a gas. Append-only.
enum KiranThermalPhase { KIRAN_SOLID = 0; KIRAN_LIQUID = 1; KIRAN_GAS = 2; }

# What the JSON of a KiranThermalBody says, and the first fields of one.
struct KiranThermalBodyDef {
    temperature: f64; conductivity: f64; specific_heat: f64; mass: f64; phase: KiranThermalPhase; active: bool;
}

# How hot something is, in K, how well it conducts heat, in W/(m·K), how much heat it takes, in J/(kg·K), and its
# mass in kg.
#
# It melts at `melting_point` K, which takes `melting_heat` J for each kg, and boils in the same way; a point of 0 is
# one that there isn't. `share` is how much of it has already gone over, from 0 to 1, while its temperature stands
# still for that: `between` is 1 then at the melting point, and 2 at the boiling point.
#
# heat.cyr goes by the rest: `area` is how much of it the air touches, in m², or 0 for as much as a cube of water of
# its mass has, `exchange` how much heat still air takes away, in W/(m²·K), `emissivity` how strongly it glows, from
# 0 to 1, and `of` which of _KIRAN_HEAT_OF it is, or -1. `kept` is the temperature without any error, and `stored` the
# heat in J that has gone into `share`.
struct KiranThermalBody {
    temperature: f64; conductivity: f64; specific_heat: f64; mass: f64; phase: KiranThermalPhase; active: bool;
    melting_point: f64; melting_heat: f64; boiling_point: f64; boiling_heat: f64; share: f64; between;
    area: f64; exchange: f64; emissivity: f64; of; kept: KiranKept; stored: KiranWide;
}

# Something solid with these numbers, that neither melts nor boils. In still air it loses 10 W/(m²·K), of the 2 to
# 25 that Incropera has for that, and glows as most things do that aren't bright metal, with 0.9.
fn kiran_thermal_init(b: *KiranThermalBody, temperature: f64, conductivity: f64, specific_heat: f64, mass: f64): i64

# Says whether it is solid, liquid or a gas.
fn kiran_thermal_phase(b: *KiranThermalBody, phase): i64

# Lets it melt at so many K and boil at so many, with so much heat for each kg. 0 for a point that there isn't.
fn kiran_thermal_points(b: *KiranThermalBody, melting_point: f64, melting_heat: f64, boiling_point: f64,
  boiling_heat: f64): i64

# Gives it so much heat, in J, or takes it for a number below 0, down to 0 K at the most. A number that is none is
# passed over. It doesn't matter whether it comes at once or in a thousand parts (C22). Returns whether it is
# something else than before: solid, liquid or a gas.
fn kiran_thermal_heat(b: *KiranThermalBody, energy: f64): i64

# What the JSON of a KiranAeroSurface says, and the first fields of one.
struct KiranAeroSurfaceDef {
    reference_area: f64; cd0: f64; aspect_ratio: f64; oswald_efficiency: f64; angle_of_attack: f64; active: bool;
}

# A wing: its area in m², how much it brakes when it doesn't carry, how many times longer than deep it is, how well
# it carries to its ends, from 0 to 1, and how far its front edge is turned up from the body that it sits on, in
# radians.
#
# wings.cyr goes by the rest: from the angle `stall` between it and the air on, in radians, it carries less and less,
# and `force` is what the air did to it in the last step, in N, along the axes of the world.
struct KiranAeroSurface {
    reference_area: f64; cd0: f64; aspect_ratio: f64; oswald_efficiency: f64; angle_of_attack: f64; active: bool;
    stall: f64; force: f64[3];
}

# A wing with these numbers, straight on its body. It carries to its ends with 0.85, and stalls at 15 degrees, as most
# simple wings do.
fn kiran_aero_init(s: *KiranAeroSurface, reference_area: f64, cd0: f64, aspect_ratio: f64): i64

# How well it carries to its ends.
fn kiran_aero_oswald(s: *KiranAeroSurface, efficiency: f64): i64

# How far its front edge is turned up, in radians. This is what a game steers with.
fn kiran_aero_angle(s: *KiranAeroSurface, angle: f64): i64
```
