//! TOML scene format, loading, entity spawning
//!
//! Defines the scene file format and provides helpers to load scenes from
//! TOML strings and spawn their entities into a [`World`].

use std::borrow::Cow;
use std::collections::{HashMap, HashSet, VecDeque};
use std::path::Path;

use hisab::Vec3;
use serde::{Deserialize, Serialize};

use crate::asset::read_limited;
use crate::world::{Entity, KiranError, World};

// ---------------------------------------------------------------------------
// Scene definitions (serde + TOML)
// ---------------------------------------------------------------------------

/// A full scene file, loaded from TOML.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct SceneDefinition {
    /// Display name of the scene.
    pub name: String,
    /// Optional description.
    #[serde(default)]
    pub description: String,
    /// Reusable entity templates.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub prefabs: Vec<PrefabDef>,
    /// Entities defined in this scene.
    #[serde(default)]
    pub entities: Vec<EntityDef>,
}

/// Definition of a single entity inside a scene file.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct EntityDef {
    /// Entity name (used as the [`Name`] component).
    pub name: String,
    /// Position in 3D space.
    #[serde(default)]
    pub position: [f32; 3],
    /// Optional light intensity (attaches a [`LightComponent`] if present).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub light_intensity: Option<f32>,
    /// Arbitrary string tags for gameplay logic.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub tags: Vec<String>,
    /// Optional material definition.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub material: Option<Material>,
    /// Child entities (scene hierarchy).
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub children: Vec<EntityDef>,
    /// Optional prefab template name to inherit from.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub prefab: Option<String>,
    /// Optional sound source definition.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub sound: Option<SoundDef>,
    /// Optional physics body definition.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub physics: Option<PhysicsDef>,
}

/// Physics body definition in a scene file.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct PhysicsDef {
    /// Body type: "dynamic", "static", or "kinematic".
    pub body_type: String,
    /// Collider shape and dimensions.
    pub collider: ColliderDef,
}

/// Collider definition in a scene file.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct ColliderDef {
    /// Shape type: "ball", "box", "capsule", "segment".
    pub shape: String,
    /// Radius for ball/capsule shapes.
    #[serde(default)]
    pub radius: Option<f64>,
    /// Half-extents for box shapes [hx, hy, hz].
    #[serde(default)]
    pub half_extents: Option<[f64; 3]>,
    /// Half-height for capsule shapes.
    #[serde(default)]
    pub half_height: Option<f64>,
    /// Start point for segment shapes.
    #[serde(default)]
    pub point_a: Option<[f64; 3]>,
    /// End point for segment shapes.
    #[serde(default)]
    pub point_b: Option<[f64; 3]>,
}

/// Sound source definition in a scene file.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct SoundDef {
    /// Path to the audio file.
    pub source: String,
    /// Playback volume (0.0–1.0).
    #[serde(default = "default_volume")]
    pub volume: f32,
    /// Whether the sound is spatial.
    #[serde(default = "default_true")]
    pub spatial: bool,
    /// Whether the sound loops.
    #[serde(default)]
    pub looping: bool,
}

fn default_volume() -> f32 {
    1.0
}

fn default_true() -> bool {
    true
}

/// A reusable entity template.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct PrefabDef {
    /// Template name (referenced by EntityDef::prefab).
    pub name: String,
    /// Default position. An entity at the origin takes this over; the format
    /// cannot tell "at the origin" from "not set".
    #[serde(default)]
    pub position: [f32; 3],
    /// Default light intensity.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub light_intensity: Option<f32>,
    /// Default tags.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub tags: Vec<String>,
    /// Default material.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub material: Option<Material>,
}

// ---------------------------------------------------------------------------
// ECS components used by scenes
// ---------------------------------------------------------------------------

/// 3D position component (legacy — prefer Transform for new code).
#[derive(Debug, Clone, PartialEq)]
pub struct Position(pub Vec3);

/// Full transform: position + rotation + scale.
#[derive(Debug, Clone, PartialEq)]
pub struct Transform {
    /// Translation in world space.
    pub position: Vec3,
    /// Orientation quaternion.
    pub rotation: hisab::Quat,
    /// Non-uniform scale.
    pub scale: Vec3,
}

impl Default for Transform {
    fn default() -> Self {
        Self {
            position: Vec3::ZERO,
            rotation: hisab::Quat::IDENTITY,
            scale: Vec3::ONE,
        }
    }
}

impl Transform {
    /// Create a transform with only a position (identity rotation, unit scale).
    ///
    /// # Examples
    ///
    /// ```
    /// use kiran::scene::Transform;
    /// use hisab::Vec3;
    ///
    /// let t = Transform::from_position(Vec3::new(1.0, 2.0, 3.0));
    /// assert_eq!(t.position, Vec3::new(1.0, 2.0, 3.0));
    /// assert_eq!(t.scale, Vec3::ONE);
    /// ```
    pub fn from_position(position: Vec3) -> Self {
        Self {
            position,
            ..Default::default()
        }
    }

    /// Set the rotation.
    pub fn with_rotation(mut self, rotation: hisab::Quat) -> Self {
        self.rotation = rotation;
        self
    }

    /// Set the scale.
    pub fn with_scale(mut self, scale: Vec3) -> Self {
        self.scale = scale;
        self
    }

    /// Compute the 4x4 model matrix (TRS).
    pub fn matrix(&self) -> hisab::Mat4 {
        hisab::Mat4::from_scale_rotation_translation(self.scale, self.rotation, self.position)
    }
}

/// Global transform — computed from local Transform + parent hierarchy.
/// Updated by `propagate_transforms()`.
#[derive(Debug, Clone, PartialEq)]
pub struct GlobalTransform(pub hisab::Mat4);

impl Default for GlobalTransform {
    fn default() -> Self {
        Self(hisab::Mat4::IDENTITY)
    }
}

/// Propagate local transforms through the parent-child hierarchy.
/// Call once per frame after scene mutations.
///
/// Sets the [`GlobalTransform`] of every entity that has a [`Transform`] or an
/// ancestor with one. An entity without a [`Transform`] passes its parent's on
/// unchanged. An entity whose parent was despawned counts as a root.
pub fn propagate_transforms(world: &mut World) {
    let is_root = |entity: Entity| {
        world
            .get_component::<Parent>(entity)
            .is_none_or(|parent| !world.is_alive(parent.0))
    };
    // Entities still to visit, with the global matrix of their parent. A subtree
    // can start below a root without a Transform.
    let mut stack: Vec<(Entity, Option<hisab::Mat4>)> = Vec::new();
    for (entity, _) in world.query::<Transform>() {
        if is_root(entity) {
            stack.push((entity, None));
        }
    }
    for (entity, _) in world.query::<Children>() {
        if is_root(entity) && !world.has_component::<Transform>(entity) {
            stack.push((entity, None));
        }
    }

    while let Some((entity, parent)) = stack.pop() {
        let local = world.get_component::<Transform>(entity).map(|t| t.matrix());
        let global = match (parent, local) {
            (Some(parent), Some(local)) => Some(parent * local),
            (parent, local) => local.or(parent),
        };
        // An entity has one Parent, so following only children that point back
        // cannot run in circles.
        if let Some(children) = world.get_component::<Children>(entity) {
            stack.extend(
                children
                    .0
                    .iter()
                    .filter(|&&child| is_child_of(world, child, entity))
                    .map(|&child| (child, global)),
            );
        }
        if let Some(global) = global {
            let _ = world.insert_component(entity, GlobalTransform(global));
        }
    }
}

/// Whether `child` is alive and names `parent` as its parent.
fn is_child_of(world: &World, child: Entity, parent: Entity) -> bool {
    world
        .get_component::<Parent>(child)
        .is_some_and(|p| p.0 == parent)
}

/// Name component — a human-readable label for an entity.
#[derive(Debug, Clone, PartialEq)]
pub struct Name(pub String);

/// Light component attached to entities with emissive properties.
#[derive(Debug, Clone, PartialEq)]
pub struct LightComponent {
    /// Light brightness.
    pub intensity: f32,
}

/// Tags component — arbitrary string labels.
#[derive(Debug, Clone, PartialEq)]
pub struct Tags(pub Vec<String>);

/// Parent component — points to this entity's parent.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Parent(pub Entity);

/// Children component — ordered list of child entities.
#[derive(Debug, Clone, PartialEq)]
pub struct Children(pub Vec<Entity>);

/// Material definition attached to an entity.
///
/// Data-side PBR material component. For GPU upload, convert to soorat's
/// `MaterialUniforms` via `to_material_uniforms()`.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Material {
    /// Base color as RGBA (0.0–1.0).
    #[serde(default = "Material::default_color")]
    pub color: [f32; 4],
    /// Optional texture file path.
    #[serde(default)]
    pub texture: Option<String>,
    /// Metallic factor (0.0 = dielectric, 1.0 = metal).
    #[serde(default)]
    pub metallic: f32,
    /// Roughness factor (0.0 = mirror, 1.0 = matte).
    #[serde(default = "Material::default_roughness")]
    pub roughness: f32,
}

impl Default for Material {
    fn default() -> Self {
        Self {
            color: [1.0, 1.0, 1.0, 1.0],
            texture: None,
            metallic: 0.0,
            roughness: 0.5,
        }
    }
}

impl Material {
    fn default_color() -> [f32; 4] {
        [1.0, 1.0, 1.0, 1.0]
    }

    fn default_roughness() -> f32 {
        0.5
    }

    /// Convert to soorat's GPU-side `MaterialUniforms`.
    #[cfg(feature = "rendering")]
    #[must_use]
    pub fn to_material_uniforms(&self) -> crate::gpu::MaterialUniforms {
        crate::gpu::MaterialUniforms {
            base_color_factor: self.color,
            metallic: self.metallic,
            roughness: self.roughness,
            _pad0: 0.0,
            _pad1: 0.0,
        }
    }
}

// ---------------------------------------------------------------------------
// Hierarchy helpers
// ---------------------------------------------------------------------------

/// Set `child`'s parent to `parent`, updating both Parent and Children components.
///
/// Returns an error, and changes nothing, if either entity is not alive or if
/// `parent` is `child` itself or one of its descendants.
pub fn set_parent(world: &mut World, child: Entity, parent: Entity) -> Result<(), KiranError> {
    if child == parent {
        return Err(KiranError::Scene("cannot parent entity to itself".into()));
    }
    for entity in [child, parent] {
        if !world.is_alive(entity) {
            return Err(KiranError::EntityNotFound(entity));
        }
    }
    if has_ancestor(world, parent, |ancestor| ancestor == child) {
        return Err(KiranError::Scene(format!(
            "cannot parent entity {child} to its descendant {parent}"
        )));
    }

    remove_parent(world, child);
    world.insert_component(child, Parent(parent))?;
    if let Some(children) = world.get_component_mut::<Children>(parent) {
        if !children.0.contains(&child) {
            children.0.push(child);
        }
    } else {
        world.insert_component(parent, Children(vec![child]))?;
    }

    Ok(())
}

/// Whether some ancestor of `entity` matches.
fn has_ancestor(world: &World, entity: Entity, matches: impl Fn(Entity) -> bool) -> bool {
    let mut current = entity;
    // Parent components can be written directly, so do not rely on the chain
    // being free of cycles.
    for _ in 0..world.entity_count() {
        match world.get_component::<Parent>(current) {
            Some(parent) if matches(parent.0) => return true,
            Some(parent) => current = parent.0,
            None => return false,
        }
    }
    false
}

/// Despawn an entity together with all its descendants, and take it off its
/// parent's [`Children`] list.
///
/// [`World::despawn`] knows nothing about the hierarchy: it leaves the children
/// alive, with a [`Parent`] that no longer exists. With the `physics` feature, the
/// bodies of the entities are removed too.
pub fn despawn_recursive(world: &mut World, entity: Entity) -> Result<(), KiranError> {
    if !world.is_alive(entity) {
        return world.despawn(entity);
    }
    remove_parent(world, entity);
    let mut despawned = Vec::new();
    let mut stack = vec![entity];
    while let Some(entity) = stack.pop() {
        if let Some(children) = world.get_component::<Children>(entity) {
            stack.extend(
                children
                    .0
                    .iter()
                    .filter(|&&child| is_child_of(world, child, entity)),
            );
        }
        // A Children list can name an entity twice.
        if world.is_alive(entity) {
            world.despawn(entity)?;
            despawned.push(entity);
        }
    }
    unregister_bodies(world, &despawned);
    Ok(())
}

/// Take entities out of the physics simulation now. The next `physics_step` would
/// do it as well, but until then a raycast could still hit them.
fn unregister_bodies(world: &mut World, entities: &[Entity]) {
    #[cfg(feature = "physics")]
    {
        use crate::physics::PhysicsEngine;
        let registered = world
            .get_resource::<PhysicsEngine>()
            .is_some_and(|engine| entities.iter().any(|&e| engine.body_handle(e).is_some()));
        if registered && let Some(engine) = world.get_resource_mut::<PhysicsEngine>() {
            engine.unregister_all(entities);
        }
    }
    #[cfg(not(feature = "physics"))]
    let _ = (world, entities);
}

/// Remove `child` from its parent, clearing the Parent component.
pub fn remove_parent(world: &mut World, child: Entity) {
    if let Some(parent) = world.get_component::<Parent>(child).map(|p| p.0)
        && let Some(children) = world.get_component_mut::<Children>(parent)
    {
        children.0.retain(|&e| e != child);
    }
    world.remove_component::<Parent>(child);
}

// ---------------------------------------------------------------------------
// Loading
// ---------------------------------------------------------------------------

/// Maximum allowed scene TOML input size (10 MB).
const MAX_SCENE_TOML_SIZE: usize = 10 * 1024 * 1024;

/// Values of [`PhysicsDef::body_type`].
const BODY_TYPES: [&str; 3] = ["dynamic", "static", "kinematic"];

/// Values of [`ColliderDef::shape`].
const COLLIDER_SHAPES: [&str; 4] = ["ball", "box", "capsule", "segment"];

/// Parse a TOML string into a [`SceneDefinition`].
///
/// Rejects inputs larger than 10 MB to prevent resource exhaustion.
/// The `toml` crate limits how deep tables and arrays can be nested, so a scene
/// cannot overflow the stack.
pub fn load_scene(toml_str: &str) -> Result<SceneDefinition, KiranError> {
    if toml_str.len() > MAX_SCENE_TOML_SIZE {
        tracing::warn!(
            size = toml_str.len(),
            max = MAX_SCENE_TOML_SIZE,
            "scene TOML input exceeds maximum allowed size"
        );
        return Err(KiranError::Scene(format!(
            "scene TOML too large: {} bytes (max {} bytes)",
            toml_str.len(),
            MAX_SCENE_TOML_SIZE
        )));
    }
    toml::from_str(toml_str).map_err(|e| KiranError::Scene(e.to_string()))
}

/// Read and parse a scene file.
///
/// Fails if the path is not a regular file or holds more than 10 MB, without
/// reading it into memory. The path is not restricted to the working directory;
/// check untrusted paths with
/// [`validate_asset_path`](crate::asset::validate_asset_path).
pub fn load_scene_file(path: impl AsRef<Path>) -> Result<SceneDefinition, KiranError> {
    let path = path.as_ref();
    let failed = |e: &dyn std::fmt::Display| {
        KiranError::Scene(format!("failed to read {}: {e}", path.display()))
    };
    let bytes = read_limited(path, MAX_SCENE_TOML_SIZE as u64).map_err(|e| failed(&e))?;
    load_scene(std::str::from_utf8(&bytes).map_err(|e| failed(&e))?)
}

/// List the mistakes in a scene that spawning would paper over with a default.
///
/// Reports unknown prefabs, duplicate prefab names, unknown body types and
/// collider shapes, and numbers that are not finite or make no sense. Empty if
/// there is nothing to report.
///
/// # Examples
///
/// ```
/// use kiran::scene::{load_scene, validate_scene};
///
/// let scene = load_scene(r#"
/// name = "Level"
/// [[entities]]
/// name = "Lamp"
/// prefab = "lmap"
/// "#).unwrap();
/// assert_eq!(validate_scene(&scene), ["entity 'Lamp': unknown prefab 'lmap'"]);
/// ```
#[must_use]
pub fn validate_scene(scene: &SceneDefinition) -> Vec<String> {
    let mut problems = Vec::new();
    let mut prefab_names = HashSet::new();
    for prefab in &scene.prefabs {
        let first = problems.len();
        if !prefab_names.insert(prefab.name.as_str()) {
            problems.push("name is used more than once".into());
        }
        check_numbers(
            &prefab.position,
            prefab.light_intensity,
            prefab.material.as_ref(),
            &mut problems,
        );
        if problems.len() > first {
            name_owner(&mut problems[first..], &format!("prefab '{}'", prefab.name));
        }
    }

    let mut visited: Vec<(Option<usize>, &EntityDef)> = Vec::new();
    let mut stack: Vec<(Option<usize>, &EntityDef)> =
        scene.entities.iter().rev().map(|def| (None, def)).collect();
    while let Some((parent, def)) = stack.pop() {
        let index = visited.len();
        visited.push((parent, def));
        let first = problems.len();
        if let Some(prefab) = &def.prefab
            && !prefab_names.contains(prefab.as_str())
        {
            problems.push(format!("unknown prefab '{prefab}'"));
        }
        check_numbers(
            &def.position,
            def.light_intensity,
            def.material.as_ref(),
            &mut problems,
        );
        if let Some(sound) = &def.sound
            && !(sound.volume.is_finite() && sound.volume >= 0.0)
        {
            problems.push(format!("bad sound volume {}", sound.volume));
        }
        if let Some(physics) = &def.physics {
            check_physics(physics, &mut problems);
        }
        // The path is only built when it is needed: names can be long and many.
        if problems.len() > first {
            let path = entity_path(&visited, index);
            name_owner(&mut problems[first..], &format!("entity '{path}'"));
        }
        stack.extend(def.children.iter().rev().map(|child| (Some(index), child)));
    }
    problems
}

/// Put the owner in front of each problem.
fn name_owner(problems: &mut [String], owner: &str) {
    for problem in problems {
        problem.insert_str(0, ": ");
        problem.insert_str(0, owner);
    }
}

/// The names from the root down to an entity. If that gets long, a name is cut at its
/// end and the ones in front are left out, both marked with `…`.
fn entity_path(visited: &[(Option<usize>, &EntityDef)], index: usize) -> String {
    let mut room = 200;
    let mut names = Vec::new();
    let mut current = Some(index);
    while let Some(index) = current {
        if room == 0 {
            names.push(Cow::Borrowed("…"));
            break;
        }
        let (parent, def) = visited[index];
        let name = match def.name.char_indices().nth(room) {
            Some((end, _)) => {
                room = 0;
                Cow::Owned(format!("{}…", &def.name[..end]))
            }
            None => {
                room -= def.name.chars().count();
                Cow::Borrowed(def.name.as_str())
            }
        };
        names.push(name);
        current = parent;
    }
    names.reverse();
    names.join("/")
}

fn check_numbers(
    position: &[f32; 3],
    light: Option<f32>,
    material: Option<&Material>,
    problems: &mut Vec<String>,
) {
    if !position.iter().all(|v| v.is_finite()) {
        problems.push(format!("position {position:?} is not finite"));
    }
    if let Some(light) = light
        && !(light.is_finite() && light >= 0.0)
    {
        problems.push(format!("bad light intensity {light}"));
    }
    if let Some(material) = material
        && !material
            .color
            .iter()
            .chain([&material.metallic, &material.roughness])
            .all(|v| v.is_finite())
    {
        problems.push("material has a value that is not finite".into());
    }
}

fn check_physics(physics: &PhysicsDef, problems: &mut Vec<String>) {
    if !BODY_TYPES.contains(&physics.body_type.as_str()) {
        problems.push(format!("unknown body type '{}'", physics.body_type));
    }
    let collider = &physics.collider;
    if !COLLIDER_SHAPES.contains(&collider.shape.as_str()) {
        problems.push(format!("unknown collider shape '{}'", collider.shape));
    }
    let sizes = [collider.radius, collider.half_height]
        .into_iter()
        .flatten()
        .chain(collider.half_extents.into_iter().flatten());
    if !sizes.into_iter().all(|v| v.is_finite() && v > 0.0) {
        problems.push("collider sizes must be positive".into());
    }
    let mut points = [collider.point_a, collider.point_b].into_iter().flatten();
    if !points.all(|p| p.iter().all(|v| v.is_finite())) {
        problems.push("collider point is not finite".into());
    }
}

/// How many levels of entities [`save_scene`] writes. The `toml` crate reads keys of
/// fewer than 80 parts back, and an entity needs up to two more for its details.
const MAX_SAVE_DEPTH: usize = 77;

/// Save a world's entities back to a TOML scene string.
///
/// Children are saved below their parent, whether or not they are in `entities`.
/// Written are the name, position, light, tags, material, sound and physics body
/// of an entity, as far as the scene format covers them.
///
/// The position is that of the [`Position`] component. Without one, it is that of
/// the `PhysicsPosition` or else the [`Transform`]. Physics does not update
/// [`Position`]: copy it over first to save where a body has moved to.
///
/// Returns an error if the hierarchy is more than 77 levels deep: [`load_scene`]
/// might not read it back.
pub fn save_scene(
    world: &World,
    entities: &[Entity],
    name: &str,
) -> std::result::Result<String, KiranError> {
    let listed: Vec<Entity> = entities
        .iter()
        .copied()
        .filter(|&entity| world.is_alive(entity))
        .collect();
    // An entity below another one of the list is saved there.
    let mut below = HashSet::new();
    let mut stack = listed.clone();
    while let Some(entity) = stack.pop() {
        for child in linked_children(world, entity) {
            if below.insert(child) {
                stack.push(child);
            }
        }
    }
    // The second pass only finds something if Parent and Children were written by
    // hand and form a circle.
    let roots = listed.iter().filter(|entity| !below.contains(entity));
    let mut saved = HashSet::new();
    let mut entity_defs = Vec::new();
    for &entity in roots.chain(&listed) {
        if saved.insert(entity) {
            entity_defs.push(entity_def(world, entity, 1, &mut saved)?);
        }
    }

    let scene = SceneDefinition {
        name: name.to_string(),
        description: String::new(),
        prefabs: vec![],
        entities: entity_defs,
    };

    toml::to_string(&scene).map_err(|e| KiranError::Scene(e.to_string()))
}

/// The live entities on an entity's [`Children`] list that name it as their parent.
fn linked_children(world: &World, entity: Entity) -> impl Iterator<Item = Entity> {
    world
        .get_component::<Children>(entity)
        .into_iter()
        .flat_map(|children| children.0.iter().copied())
        .filter(move |&child| is_child_of(world, child, entity))
}

/// Describe an entity and its descendants in terms of the scene format.
fn entity_def(
    world: &World,
    entity: Entity,
    depth: usize,
    saved: &mut HashSet<Entity>,
) -> Result<EntityDef, KiranError> {
    if depth > MAX_SAVE_DEPTH {
        return Err(KiranError::Scene(format!(
            "cannot save entity {entity}: more than {MAX_SAVE_DEPTH} levels deep"
        )));
    }
    let mut children = Vec::new();
    for child in linked_children(world, entity) {
        if saved.insert(child) {
            children.push(entity_def(world, child, depth + 1, saved)?);
        }
    }

    Ok(EntityDef {
        name: world
            .get_component::<Name>(entity)
            .map(|n| n.0.clone())
            .unwrap_or_else(|| format!("entity_{}", entity.index())),
        position: world
            .get_component::<Position>(entity)
            .map(|p| p.0.to_array())
            .or_else(|| body_position(world, entity))
            .or_else(|| {
                world
                    .get_component::<Transform>(entity)
                    .map(|t| t.position.to_array())
            })
            .unwrap_or_default(),
        light_intensity: world
            .get_component::<LightComponent>(entity)
            .map(|l| l.intensity),
        tags: world
            .get_component::<Tags>(entity)
            .map(|t| t.0.clone())
            .unwrap_or_default(),
        material: world.get_component::<Material>(entity).cloned(),
        children,
        prefab: None,
        sound: sound_def(world, entity),
        physics: physics_def(world, entity),
    })
}

#[cfg(feature = "physics")]
fn body_position(world: &World, entity: Entity) -> Option<[f32; 3]> {
    world
        .get_component::<crate::physics::PhysicsPosition>(entity)
        .map(|p| p.position.map(|v| v as f32))
}

#[cfg(not(feature = "physics"))]
fn body_position(_world: &World, _entity: Entity) -> Option<[f32; 3]> {
    None
}

#[cfg(feature = "audio")]
fn sound_def(world: &World, entity: Entity) -> Option<SoundDef> {
    let sound = world.get_component::<crate::audio::SoundSource>(entity)?;
    Some(SoundDef {
        source: sound.source.clone(),
        volume: sound.volume,
        spatial: sound.spatial,
        looping: sound.looping,
    })
}

#[cfg(not(feature = "audio"))]
fn sound_def(_world: &World, _entity: Entity) -> Option<SoundDef> {
    None
}

#[cfg(feature = "physics")]
fn physics_def(world: &World, entity: Entity) -> Option<PhysicsDef> {
    use crate::physics::{Collider, RigidBody};
    use impetus::{BodyType, ColliderShape};

    let body = world.get_component::<RigidBody>(entity)?;
    let shape = &world.get_component::<Collider>(entity)?.shape;
    let mut collider = ColliderDef {
        shape: String::new(),
        radius: None,
        half_extents: None,
        half_height: None,
        point_a: None,
        point_b: None,
    };
    collider.shape = match shape {
        ColliderShape::Ball { radius } => {
            collider.radius = Some(*radius);
            "ball"
        }
        ColliderShape::Box { half_extents } => {
            collider.half_extents = Some(*half_extents);
            "box"
        }
        ColliderShape::Capsule {
            half_height,
            radius,
        } => {
            collider.half_height = Some(*half_height);
            collider.radius = Some(*radius);
            "capsule"
        }
        ColliderShape::Segment { a, b } => {
            collider.point_a = Some(*a);
            collider.point_b = Some(*b);
            "segment"
        }
        _ => {
            tracing::warn!(%entity, "collider shape has no scene format, physics body not saved");
            return None;
        }
    }
    .into();
    let body_type = match body.body_type {
        BodyType::Static => "static",
        BodyType::Kinematic => "kinematic",
        _ => "dynamic",
    };
    Some(PhysicsDef {
        body_type: body_type.into(),
        collider,
    })
}

#[cfg(not(feature = "physics"))]
fn physics_def(_world: &World, _entity: Entity) -> Option<PhysicsDef> {
    None
}

/// Spawn a prefab (scene definition) as a child of an existing entity at runtime.
///
/// Returns an error, and spawns nothing, if `parent` is not alive.
pub fn instance_scene(
    world: &mut World,
    scene: &SceneDefinition,
    parent: Option<Entity>,
) -> std::result::Result<Vec<Entity>, KiranError> {
    if let Some(parent) = parent
        && !world.is_alive(parent)
    {
        return Err(KiranError::EntityNotFound(parent));
    }
    let mut spawned = Vec::with_capacity(scene.entities.len());
    for (index, def) in scene.entities.iter().enumerate() {
        let entity = spawn_entity_def(world, def, &scene.prefabs, None, index)?;
        // Set here and not by the definition: a diff of the parent's scene must not
        // take the instance for one of its own children.
        if let Some(parent) = parent {
            set_parent(world, entity, parent)?;
        }
        spawned.push(entity);
    }
    tracing::debug!(scene = %scene.name, roots = spawned.len(), "spawned scene");
    Ok(spawned)
}

/// Spawn all entities from a scene definition into a world.
///
/// Returns the list of top-level spawned [`Entity`] handles.
/// Child entities are spawned recursively with Parent/Children components.
///
/// A mistake in the definition, such as an unknown prefab, is logged and replaced
/// by a default. Use [`validate_scene`] to find them beforehand.
pub fn spawn_scene(world: &mut World, scene: &SceneDefinition) -> Result<Vec<Entity>, KiranError> {
    instance_scene(world, scene, None)
}

/// Marks an entity that a scene definition spawned, and records where it belongs. A
/// changed sound or physics definition is compared with the one recorded here and not
/// with the current state, so that what the game changed about them at runtime stays.
#[derive(Debug, Clone, PartialEq)]
struct SceneOrigin {
    /// The top-level entity that this one was defined below, or itself. Leads to it
    /// even if the game despawned the entities in between.
    root: Entity,
    /// The entity whose definition this one is a child of. The game may have given it
    /// another [`Parent`] since.
    parent: Option<Entity>,
    /// Place among the definitions of the same parent.
    index: usize,
    /// The sound definition of the entity.
    sound: Option<SoundDef>,
    /// The physics definition and the position of the entity.
    physics: Option<(PhysicsDef, [f32; 3])>,
}

/// The entities a scene defines as children of others, by parent, in the order of
/// their definitions.
fn defined_children(world: &World) -> HashMap<Entity, Vec<Entity>> {
    let mut by_parent: HashMap<Entity, Vec<(usize, Entity)>> = HashMap::new();
    for (entity, origin) in world.query::<SceneOrigin>() {
        if let Some(parent) = origin.parent {
            let children = by_parent.entry(parent).or_default();
            children.push((origin.index, entity));
        }
    }
    by_parent
        .into_iter()
        .map(|(parent, mut children)| {
            children.sort_unstable_by_key(|&(index, _)| index);
            (parent, children.into_iter().map(|(_, e)| e).collect())
        })
        .collect()
}

/// Entities together with the descendants their scene defines, each once. Finds the
/// descendants of entities that are not alive any more, too.
fn with_defined_descendants(
    world: &World,
    entities: &[Entity],
    defined: &HashMap<Entity, Vec<Entity>>,
) -> Vec<Entity> {
    let given: HashSet<Entity> = entities.iter().copied().collect();
    let mut stack = entities.to_vec();
    stack.extend(
        world
            .query::<SceneOrigin>()
            .into_iter()
            .filter(|(_, origin)| given.contains(&origin.root))
            .map(|(entity, _)| entity),
    );
    let mut seen = HashSet::new();
    let mut order = Vec::new();
    while let Some(entity) = stack.pop() {
        if seen.insert(entity) {
            order.push(entity);
            stack.extend(defined.get(&entity).into_iter().flatten());
        }
    }
    order
}

/// Despawn entities together with the descendants their scene defines. Entities the
/// game attached to one of them stay, without a parent.
pub(crate) fn despawn_defined(world: &mut World, entities: &[Entity]) -> Result<(), KiranError> {
    if entities.is_empty() {
        return Ok(());
    }
    let all = with_defined_descendants(world, entities, &defined_children(world));
    despawn_only(world, &all)
}

/// Despawn just these entities. Their other children stay, without a parent.
fn despawn_only(world: &mut World, entities: &[Entity]) -> Result<(), KiranError> {
    let gone: HashSet<Entity> = entities.iter().copied().collect();
    for &entity in entities {
        let attached: Vec<Entity> = linked_children(world, entity)
            .filter(|child| !gone.contains(child))
            .collect();
        for child in attached {
            remove_parent(world, child);
        }
        // The game may have despawned it already.
        if world.is_alive(entity) {
            remove_parent(world, entity);
            world.despawn(entity)?;
        }
    }
    unregister_bodies(world, entities);
    Ok(())
}

/// Spawn a single entity definition, resolving prefabs and recursing into children.
fn spawn_entity_def(
    world: &mut World,
    def: &EntityDef,
    prefabs: &[PrefabDef],
    parent: Option<Entity>,
    index: usize,
) -> Result<Entity, KiranError> {
    let entity = world.spawn();
    world.insert_component(entity, Name(def.name.clone()))?;
    if let Some(parent) = parent {
        set_parent(world, entity, parent)?;
    }
    apply_entity_def(world, entity, def, prefabs, parent, index)?;
    for (index, child_def) in def.children.iter().enumerate() {
        spawn_entity_def(world, child_def, prefabs, Some(entity), index)?;
    }
    Ok(entity)
}

/// Bring the entities of a scene in line with its changed definitions: update the
/// ones with a matching name in place, spawn the ones that are missing and despawn
/// the rest.
///
/// Entities of the same name are matched in order. Returns one entity per top-level
/// definition.
pub(crate) fn sync_scene(
    world: &mut World,
    existing: &[Entity],
    scene: &SceneDefinition,
) -> Result<Vec<Entity>, KiranError> {
    let defined = defined_children(world);
    let before = with_defined_descendants(world, existing, &defined);
    // A defined child that is listed next to its parent is handled there.
    let listed: HashSet<Entity> = existing.iter().copied().collect();
    let mut seen = HashSet::new();
    let roots: Vec<Entity> = existing
        .iter()
        .copied()
        .filter(|&entity| {
            let below_listed = world
                .get_component::<SceneOrigin>(entity)
                .is_some_and(|origin| {
                    origin.parent.is_some_and(|parent| {
                        listed.contains(&parent) || listed.contains(&origin.root)
                    })
                });
            !below_listed && seen.insert(entity)
        })
        .collect();
    let mut kept = HashSet::new();
    let result = sync_entity_defs(
        world,
        &roots,
        &scene.entities,
        &scene.prefabs,
        None,
        &defined,
        &mut kept,
    )?;
    let gone: Vec<Entity> = before.into_iter().filter(|e| !kept.contains(e)).collect();
    despawn_only(world, &gone)?;
    Ok(result)
}

/// One level of [`sync_scene`]. Collects the entities it updated in `kept`.
fn sync_entity_defs(
    world: &mut World,
    existing: &[Entity],
    defs: &[EntityDef],
    prefabs: &[PrefabDef],
    parent: Option<Entity>,
    defined: &HashMap<Entity, Vec<Entity>>,
    kept: &mut HashSet<Entity>,
) -> Result<Vec<Entity>, KiranError> {
    let mut by_name: HashMap<String, VecDeque<Entity>> = HashMap::new();
    for &entity in existing {
        if let Some(name) = world.get_component::<Name>(entity) {
            by_name.entry(name.0.clone()).or_default().push_back(entity);
        }
    }

    let mut result = Vec::with_capacity(defs.len());
    for (index, def) in defs.iter().enumerate() {
        let Some(entity) = by_name.get_mut(&def.name).and_then(VecDeque::pop_front) else {
            result.push(spawn_entity_def(world, def, prefabs, parent, index)?);
            continue;
        };
        apply_entity_def(world, entity, def, prefabs, parent, index)?;
        let children = defined.get(&entity).map_or(&[][..], Vec::as_slice);
        sync_entity_defs(
            world,
            children,
            &def.children,
            prefabs,
            Some(entity),
            defined,
            kept,
        )?;
        kept.insert(entity);
        result.push(entity);
    }
    Ok(result)
}

/// Set the components a definition describes, with its prefab resolved, and
/// remove the ones it does not have.
fn apply_entity_def(
    world: &mut World,
    entity: Entity,
    def: &EntityDef,
    prefabs: &[PrefabDef],
    parent: Option<Entity>,
    index: usize,
) -> Result<(), KiranError> {
    let prefab = def
        .prefab
        .as_ref()
        .and_then(|name| prefabs.iter().find(|p| &p.name == name));
    if prefab.is_none()
        && let Some(name) = &def.prefab
    {
        tracing::warn!(entity = %def.name, prefab = %name, "unknown prefab");
    }

    // Position — entity overrides prefab, except that the origin counts as "not set"
    let pos = match prefab {
        Some(prefab) if def.position == [0.0; 3] => prefab.position,
        _ => def.position,
    };
    world.insert_component(entity, Position(Vec3::from_array(pos)))?;

    // Light — entity overrides prefab
    match def
        .light_intensity
        .or(prefab.and_then(|p| p.light_intensity))
    {
        Some(intensity) => world.insert_component(entity, LightComponent { intensity })?,
        None => drop(world.remove_component::<LightComponent>(entity)),
    }

    // Tags — merge entity + prefab
    let mut tags = def.tags.clone();
    for tag in prefab.iter().flat_map(|p| &p.tags) {
        if !tags.contains(tag) {
            tags.push(tag.clone());
        }
    }
    if tags.is_empty() {
        world.remove_component::<Tags>(entity);
    } else {
        world.insert_component(entity, Tags(tags))?;
    }

    // Material — entity overrides prefab
    match def
        .material
        .as_ref()
        .or(prefab.and_then(|p| p.material.as_ref()))
    {
        Some(material) => world.insert_component(entity, material.clone())?,
        None => drop(world.remove_component::<Material>(entity)),
    }

    let before = world.remove_component::<SceneOrigin>(entity);
    let (old_sound, old_physics) = before.map_or((None, None), |o| (o.sound, o.physics));
    if def.sound != old_sound {
        apply_sound_def(world, entity, def.sound.as_ref())?;
    }
    let physics = def.physics.clone().map(|physics| (physics, pos));
    if physics != old_physics {
        apply_physics_def(world, entity, physics.as_ref(), old_physics.as_ref())?;
    }
    // The parent is always done first.
    let root = parent
        .and_then(|parent| world.get_component::<SceneOrigin>(parent))
        .map_or(entity, |origin| origin.root);
    world.insert_component(
        entity,
        SceneOrigin {
            root,
            parent,
            index,
            sound: def.sound.clone(),
            physics,
        },
    )
}

#[cfg(feature = "audio")]
fn apply_sound_def(
    world: &mut World,
    entity: Entity,
    def: Option<&SoundDef>,
) -> Result<(), KiranError> {
    use crate::audio::SoundSource;

    let Some(def) = def else {
        world.remove_component::<SoundSource>(entity);
        return Ok(());
    };
    // Keep the playback state of a source that is already there.
    let sound = world
        .remove_component::<SoundSource>(entity)
        .unwrap_or_default();
    world.insert_component(
        entity,
        SoundSource {
            source: def.source.clone(),
            volume: def.volume,
            spatial: def.spatial,
            looping: def.looping,
            ..sound
        },
    )
}

#[cfg(not(feature = "audio"))]
fn apply_sound_def(
    _world: &mut World,
    _entity: Entity,
    _def: Option<&SoundDef>,
) -> Result<(), KiranError> {
    Ok(())
}

/// Attach the physics components and register the body, if there is a
/// `PhysicsEngine` resource. If only the position is different from before, just move
/// the body.
#[cfg(feature = "physics")]
fn apply_physics_def(
    world: &mut World,
    entity: Entity,
    def: Option<&(PhysicsDef, [f32; 3])>,
    before: Option<&(PhysicsDef, [f32; 3])>,
) -> Result<(), KiranError> {
    use crate::physics::{Collider, PhysicsEngine, PhysicsPosition, RigidBody, Velocity};

    let Some((def, position)) = def else {
        if before.is_some() {
            if let Some(engine) = world.get_resource_mut::<PhysicsEngine>() {
                engine.unregister(entity);
            }
            world.remove_component::<RigidBody>(entity);
            world.remove_component::<Collider>(entity);
            world.remove_component::<PhysicsPosition>(entity);
            world.remove_component::<Velocity>(entity);
        }
        return Ok(());
    };
    if before.is_some_and(|(before, _)| before == def)
        && let Some(current) = world.get_component_mut::<PhysicsPosition>(entity)
    {
        current.position = position.map(f64::from);
        return Ok(());
    }

    let body = match def.body_type.as_str() {
        "static" => RigidBody::fixed(),
        "kinematic" => RigidBody::kinematic(),
        other => {
            if other != "dynamic" {
                tracing::warn!(%entity, body_type = other, "unknown body type, using dynamic");
            }
            RigidBody::dynamic()
        }
    };
    let shape = &def.collider;
    let collider = match shape.shape.as_str() {
        "ball" => Collider::ball(shape.radius.unwrap_or(0.5)),
        "box" => {
            let [hx, hy, hz] = shape.half_extents.unwrap_or([0.5; 3]);
            Collider::cuboid(hx, hy, hz)
        }
        "capsule" => Collider::capsule(
            shape.half_height.unwrap_or(0.5),
            shape.radius.unwrap_or(0.25),
        ),
        "segment" => Collider::segment(
            shape.point_a.unwrap_or([0.0, 0.0, 0.0]),
            shape.point_b.unwrap_or([1.0, 0.0, 0.0]),
        ),
        other => {
            tracing::warn!(%entity, shape = other, "unknown collider shape, using a ball");
            Collider::ball(0.5)
        }
    };
    let position = PhysicsPosition {
        position: position.map(f64::from),
        rotation: 0.0,
    };

    if let Some(engine) = world.get_resource_mut::<PhysicsEngine>() {
        engine.register(entity, &body, &position, &collider);
    }
    world.insert_component(entity, body)?;
    world.insert_component(entity, collider)?;
    world.insert_component(entity, position)?;
    world.insert_component(entity, Velocity::default())
}

#[cfg(not(feature = "physics"))]
fn apply_physics_def(
    _world: &mut World,
    _entity: Entity,
    _def: Option<&(PhysicsDef, [f32; 3])>,
    _before: Option<&(PhysicsDef, [f32; 3])>,
) -> Result<(), KiranError> {
    Ok(())
}

// ---------------------------------------------------------------------------
// Tests
// ---------------------------------------------------------------------------

#[cfg(test)]
mod tests {
    use super::*;

    const SAMPLE_SCENE: &str = r#"
name = "Test Level"
description = "A simple test scene"

[[entities]]
name = "Player"
position = [1.0, 2.0, 3.0]
tags = ["controllable", "hero"]

[[entities]]
name = "Sun"
position = [0.0, 100.0, 0.0]
light_intensity = 1.5

[[entities]]
name = "Rock"
position = [5.0, 0.0, -2.0]
"#;

    #[test]
    fn load_scene_basic() {
        let scene = load_scene(SAMPLE_SCENE).unwrap();
        assert_eq!(scene.name, "Test Level");
        assert_eq!(scene.entities.len(), 3);
    }

    #[test]
    fn load_scene_entity_fields() {
        let scene = load_scene(SAMPLE_SCENE).unwrap();
        let player = &scene.entities[0];
        assert_eq!(player.name, "Player");
        assert_eq!(player.position, [1.0, 2.0, 3.0]);
        assert_eq!(player.tags, vec!["controllable", "hero"]);
        assert!(player.light_intensity.is_none());

        let sun = &scene.entities[1];
        assert_eq!(sun.light_intensity, Some(1.5));
    }

    #[test]
    fn load_scene_invalid_toml() {
        let result = load_scene("not valid toml {{{{");
        assert!(result.is_err());
    }

    #[test]
    fn load_scene_missing_name() {
        let result = load_scene(r#"description = "no name field""#);
        assert!(result.is_err());
    }

    #[test]
    fn spawn_scene_entities() {
        let scene = load_scene(SAMPLE_SCENE).unwrap();
        let mut world = World::new();
        let entities = spawn_scene(&mut world, &scene).unwrap();

        assert_eq!(entities.len(), 3);
        assert_eq!(world.entity_count(), 3);
    }

    #[test]
    fn spawn_scene_components() {
        let scene = load_scene(SAMPLE_SCENE).unwrap();
        let mut world = World::new();
        let entities = spawn_scene(&mut world, &scene).unwrap();

        // Player
        let name = world.get_component::<Name>(entities[0]).unwrap();
        assert_eq!(name.0, "Player");

        let pos = world.get_component::<Position>(entities[0]).unwrap();
        assert_eq!(pos.0, Vec3::new(1.0, 2.0, 3.0));

        let tags = world.get_component::<Tags>(entities[0]).unwrap();
        assert_eq!(tags.0.len(), 2);

        // Sun has light
        let light = world.get_component::<LightComponent>(entities[1]).unwrap();
        assert_eq!(light.intensity, 1.5);

        // Rock has no light
        assert!(world.get_component::<LightComponent>(entities[2]).is_none());
    }

    #[test]
    fn spawn_empty_scene() {
        let scene = load_scene(r#"name = "Empty""#).unwrap();
        let mut world = World::new();
        let entities = spawn_scene(&mut world, &scene).unwrap();
        assert!(entities.is_empty());
        assert_eq!(world.entity_count(), 0);
    }

    #[test]
    fn scene_roundtrip_toml() {
        let scene = SceneDefinition {
            name: "Roundtrip".into(),
            description: String::new(),
            prefabs: vec![],
            entities: vec![EntityDef {
                name: "A".into(),
                position: [1.0, 2.0, 3.0],
                light_intensity: None,
                tags: vec![],
                material: None,
                children: vec![],
                prefab: None,
                sound: None,
                physics: None,
            }],
        };
        let serialized = toml::to_string(&scene).unwrap();
        let deserialized = load_scene(&serialized).unwrap();
        assert_eq!(deserialized.name, "Roundtrip");
        assert_eq!(deserialized.entities.len(), 1);
    }

    #[test]
    fn spawn_scene_tags_absent() {
        let toml_str = r#"
name = "NoTags"
[[entities]]
name = "Plain"
position = [0.0, 0.0, 0.0]
"#;
        let scene = load_scene(toml_str).unwrap();
        let mut world = World::new();
        let entities = spawn_scene(&mut world, &scene).unwrap();
        assert!(world.get_component::<Tags>(entities[0]).is_none());
    }

    #[test]
    fn unicode_entity_names() {
        let toml_str = r#"
name = "ユニコード"
[[entities]]
name = "主人公"
position = [0.0, 0.0, 0.0]
tags = ["プレイヤー"]
"#;
        let scene = load_scene(toml_str).unwrap();
        assert_eq!(scene.name, "ユニコード");
        assert_eq!(scene.entities[0].name, "主人公");

        let mut world = World::new();
        let entities = spawn_scene(&mut world, &scene).unwrap();
        let name = world.get_component::<Name>(entities[0]).unwrap();
        assert_eq!(name.0, "主人公");
    }

    #[test]
    fn scene_default_position() {
        let toml_str = r#"
name = "Defaults"
[[entities]]
name = "Origin"
"#;
        let scene = load_scene(toml_str).unwrap();
        assert_eq!(scene.entities[0].position, [0.0, 0.0, 0.0]);
    }

    // -- Hierarchy tests --

    #[test]
    fn set_parent_creates_relationship() {
        let mut world = World::new();
        let parent = world.spawn();
        let child = world.spawn();

        set_parent(&mut world, child, parent).unwrap();

        assert_eq!(world.get_component::<Parent>(child).unwrap().0, parent);
        let children = world.get_component::<Children>(parent).unwrap();
        assert_eq!(children.0, vec![child]);
    }

    #[test]
    fn set_parent_reparent() {
        let mut world = World::new();
        let p1 = world.spawn();
        let p2 = world.spawn();
        let child = world.spawn();

        set_parent(&mut world, child, p1).unwrap();
        set_parent(&mut world, child, p2).unwrap();

        // Old parent has no children
        let c1 = world.get_component::<Children>(p1).unwrap();
        assert!(c1.0.is_empty());

        // New parent has the child
        let c2 = world.get_component::<Children>(p2).unwrap();
        assert_eq!(c2.0, vec![child]);

        assert_eq!(world.get_component::<Parent>(child).unwrap().0, p2);
    }

    #[test]
    fn remove_parent_clears() {
        let mut world = World::new();
        let parent = world.spawn();
        let child = world.spawn();

        set_parent(&mut world, child, parent).unwrap();
        remove_parent(&mut world, child);

        assert!(world.get_component::<Parent>(child).is_none());
        let children = world.get_component::<Children>(parent).unwrap();
        assert!(children.0.is_empty());
    }

    #[test]
    fn multiple_children() {
        let mut world = World::new();
        let parent = world.spawn();
        let c1 = world.spawn();
        let c2 = world.spawn();
        let c3 = world.spawn();

        set_parent(&mut world, c1, parent).unwrap();
        set_parent(&mut world, c2, parent).unwrap();
        set_parent(&mut world, c3, parent).unwrap();

        let children = world.get_component::<Children>(parent).unwrap();
        assert_eq!(children.0.len(), 3);
    }

    // -- Material tests --

    #[test]
    fn scene_with_material() {
        let toml_str = r#"
name = "Material Test"
[[entities]]
name = "Cube"
position = [0.0, 0.0, 0.0]
[entities.material]
color = [1.0, 0.0, 0.0, 1.0]
texture = "textures/brick.png"
"#;
        let scene = load_scene(toml_str).unwrap();
        let mat = scene.entities[0].material.as_ref().unwrap();
        assert_eq!(mat.color, [1.0, 0.0, 0.0, 1.0]);
        assert_eq!(mat.texture.as_deref(), Some("textures/brick.png"));

        let mut world = World::new();
        let entities = spawn_scene(&mut world, &scene).unwrap();
        let spawned_mat = world.get_component::<Material>(entities[0]).unwrap();
        assert_eq!(spawned_mat.color, [1.0, 0.0, 0.0, 1.0]);
    }

    #[test]
    fn material_default() {
        let mat = Material::default();
        assert_eq!(mat.color, [1.0, 1.0, 1.0, 1.0]);
        assert!(mat.texture.is_none());
    }

    // -- Hierarchy in TOML --

    #[test]
    fn scene_with_children() {
        let toml_str = r#"
name = "Hierarchy"
[[entities]]
name = "Parent"
position = [0.0, 0.0, 0.0]
[[entities.children]]
name = "Child1"
position = [1.0, 0.0, 0.0]
[[entities.children]]
name = "Child2"
position = [2.0, 0.0, 0.0]
"#;
        let scene = load_scene(toml_str).unwrap();
        assert_eq!(scene.entities[0].children.len(), 2);

        let mut world = World::new();
        let entities = spawn_scene(&mut world, &scene).unwrap();

        // Only top-level entity returned
        assert_eq!(entities.len(), 1);
        // But 3 entities total (parent + 2 children)
        assert_eq!(world.entity_count(), 3);

        // Verify hierarchy
        let parent = entities[0];
        let children = world.get_component::<Children>(parent).unwrap();
        assert_eq!(children.0.len(), 2);

        let child1 = children.0[0];
        assert_eq!(world.get_component::<Parent>(child1).unwrap().0, parent);
        assert_eq!(world.get_component::<Name>(child1).unwrap().0, "Child1");
    }

    // -- Prefab tests --

    #[test]
    fn prefab_template() {
        let toml_str = r#"
name = "Prefab Test"

[[prefabs]]
name = "tree"
light_intensity = 0.1
tags = ["vegetation", "static"]
[prefabs.material]
color = [0.2, 0.8, 0.1, 1.0]

[[entities]]
name = "Oak"
position = [5.0, 0.0, 3.0]
prefab = "tree"
tags = ["large"]

[[entities]]
name = "Pine"
position = [10.0, 0.0, 7.0]
prefab = "tree"
"#;
        let scene = load_scene(toml_str).unwrap();
        let mut world = World::new();
        let entities = spawn_scene(&mut world, &scene).unwrap();

        // Oak inherits light from prefab
        let light = world.get_component::<LightComponent>(entities[0]).unwrap();
        assert_eq!(light.intensity, 0.1);

        // Oak has merged tags (own + prefab)
        let tags = world.get_component::<Tags>(entities[0]).unwrap();
        assert!(tags.0.contains(&"large".to_string()));
        assert!(tags.0.contains(&"vegetation".to_string()));

        // Oak inherits material from prefab
        let mat = world.get_component::<Material>(entities[0]).unwrap();
        assert_eq!(mat.color[1], 0.8);

        // Pine also gets prefab defaults
        let pine_light = world.get_component::<LightComponent>(entities[1]).unwrap();
        assert_eq!(pine_light.intensity, 0.1);
    }

    #[test]
    fn prefab_entity_overrides() {
        let toml_str = r#"
name = "Override"
[[prefabs]]
name = "base"
light_intensity = 1.0

[[entities]]
name = "Custom"
light_intensity = 5.0
prefab = "base"
"#;
        let scene = load_scene(toml_str).unwrap();
        let mut world = World::new();
        let entities = spawn_scene(&mut world, &scene).unwrap();

        // Entity's own value overrides prefab
        let light = world.get_component::<LightComponent>(entities[0]).unwrap();
        assert_eq!(light.intensity, 5.0);
    }

    #[test]
    fn unknown_prefab_ignored() {
        let toml_str = r#"
name = "Missing Prefab"
[[entities]]
name = "Orphan"
prefab = "nonexistent"
"#;
        let scene = load_scene(toml_str).unwrap();
        let mut world = World::new();
        let entities = spawn_scene(&mut world, &scene).unwrap();
        assert_eq!(entities.len(), 1);
        // No crash, just no prefab applied
        assert!(world.get_component::<LightComponent>(entities[0]).is_none());
    }

    #[test]
    fn prefab_with_children() {
        let toml_str = r#"
name = "Prefab + Hierarchy"
[[prefabs]]
name = "lamp"
light_intensity = 2.0
tags = ["light-source"]

[[entities]]
name = "StreetLamp"
position = [10.0, 0.0, 0.0]
prefab = "lamp"
[[entities.children]]
name = "LampBulb"
position = [0.0, 3.0, 0.0]
prefab = "lamp"
"#;
        let scene = load_scene(toml_str).unwrap();
        let mut world = World::new();
        let entities = spawn_scene(&mut world, &scene).unwrap();

        assert_eq!(entities.len(), 1); // only top-level
        assert_eq!(world.entity_count(), 2); // parent + child

        // Parent has prefab light
        let parent = entities[0];
        let light = world.get_component::<LightComponent>(parent).unwrap();
        assert_eq!(light.intensity, 2.0);

        // Child also has prefab light
        let children = world.get_component::<Children>(parent).unwrap();
        let child = children.0[0];
        let child_light = world.get_component::<LightComponent>(child).unwrap();
        assert_eq!(child_light.intensity, 2.0);

        // Child has parent set
        assert_eq!(world.get_component::<Parent>(child).unwrap().0, parent);
    }

    #[test]
    fn deep_hierarchy() {
        let toml_str = r#"
name = "Deep"
[[entities]]
name = "Root"
[[entities.children]]
name = "L1"
[[entities.children.children]]
name = "L2"
"#;
        let scene = load_scene(toml_str).unwrap();
        let mut world = World::new();
        let entities = spawn_scene(&mut world, &scene).unwrap();

        assert_eq!(entities.len(), 1);
        assert_eq!(world.entity_count(), 3);

        let root = entities[0];
        let l1 = world.get_component::<Children>(root).unwrap().0[0];
        let l2 = world.get_component::<Children>(l1).unwrap().0[0];
        assert_eq!(world.get_component::<Name>(l2).unwrap().0, "L2");
        assert_eq!(world.get_component::<Parent>(l2).unwrap().0, l1);
    }

    #[test]
    fn serialization_skips_empty_fields() {
        let scene = SceneDefinition {
            name: "Clean".into(),
            description: String::new(),
            prefabs: vec![],
            entities: vec![EntityDef {
                name: "Simple".into(),
                position: [0.0, 0.0, 0.0],
                light_intensity: None,
                tags: vec![],
                material: None,
                children: vec![],
                prefab: None,
                sound: None,
                physics: None,
            }],
        };
        let toml_str = toml::to_string(&scene).unwrap();
        // Empty optional fields should not appear
        assert!(!toml_str.contains("light_intensity"));
        assert!(!toml_str.contains("material"));
        assert!(!toml_str.contains("prefab"));
        assert!(!toml_str.contains("children"));
        assert!(!toml_str.contains("prefabs"));
        assert!(!toml_str.contains("sound"));
    }

    #[test]
    fn scene_with_sound() {
        let toml_str = r#"
name = "Sound Test"
[[entities]]
name = "Radio"
position = [5.0, 1.0, 0.0]
[entities.sound]
source = "sounds/music.ogg"
volume = 0.7
spatial = true
looping = true
"#;
        let scene = load_scene(toml_str).unwrap();
        let sound = scene.entities[0].sound.as_ref().unwrap();
        assert_eq!(sound.source, "sounds/music.ogg");
        assert_eq!(sound.volume, 0.7);
        assert!(sound.spatial);
        assert!(sound.looping);
    }

    #[test]
    fn sound_def_defaults() {
        let toml_str = r#"
name = "Defaults"
[[entities]]
name = "Beep"
[entities.sound]
source = "beep.wav"
"#;
        let scene = load_scene(toml_str).unwrap();
        let sound = scene.entities[0].sound.as_ref().unwrap();
        assert_eq!(sound.volume, 1.0);
        assert!(sound.spatial);
        assert!(!sound.looping);
    }

    // -- Physics in TOML tests --

    #[test]
    fn scene_with_physics() {
        let toml_str = r#"
name = "Physics Test"
[[entities]]
name = "Ball"
position = [0.0, 10.0, 0.0]
[entities.physics]
body_type = "dynamic"
[entities.physics.collider]
shape = "ball"
radius = 0.5

[[entities]]
name = "Floor"
position = [0.0, 0.0, 0.0]
[entities.physics]
body_type = "static"
[entities.physics.collider]
shape = "box"
half_extents = [50.0, 0.5, 50.0]
"#;
        let scene = load_scene(toml_str).unwrap();
        assert_eq!(scene.entities.len(), 2);

        let ball_phys = scene.entities[0].physics.as_ref().unwrap();
        assert_eq!(ball_phys.body_type, "dynamic");
        assert_eq!(ball_phys.collider.shape, "ball");
        assert_eq!(ball_phys.collider.radius, Some(0.5));

        let floor_phys = scene.entities[1].physics.as_ref().unwrap();
        assert_eq!(floor_phys.body_type, "static");
        assert_eq!(floor_phys.collider.shape, "box");
        assert_eq!(floor_phys.collider.half_extents, Some([50.0, 0.5, 50.0]));
    }

    #[test]
    fn scene_physics_capsule() {
        let toml_str = r#"
name = "Capsule"
[[entities]]
name = "Character"
[entities.physics]
body_type = "kinematic"
[entities.physics.collider]
shape = "capsule"
half_height = 0.8
radius = 0.3
"#;
        let scene = load_scene(toml_str).unwrap();
        let phys = scene.entities[0].physics.as_ref().unwrap();
        assert_eq!(phys.body_type, "kinematic");
        assert_eq!(phys.collider.half_height, Some(0.8));
        assert_eq!(phys.collider.radius, Some(0.3));
    }

    #[test]
    fn full_featured_entity() {
        let toml_str = r#"
name = "Full Feature"
[[prefabs]]
name = "base"
tags = ["prefab-tag"]

[[entities]]
name = "FullEntity"
position = [1.0, 2.0, 3.0]
light_intensity = 0.9
tags = ["custom-tag"]
prefab = "base"
[entities.material]
color = [1.0, 0.0, 0.0, 1.0]
texture = "tex.png"
[entities.sound]
source = "sound.wav"
volume = 0.5
[entities.physics]
body_type = "dynamic"
[entities.physics.collider]
shape = "ball"
radius = 1.0
[[entities.children]]
name = "Child"
position = [0.0, 1.0, 0.0]
"#;
        let scene = load_scene(toml_str).unwrap();
        let mut world = World::new();
        let entities = spawn_scene(&mut world, &scene).unwrap();

        assert_eq!(entities.len(), 1); // top-level only
        assert_eq!(world.entity_count(), 2); // + child

        let e = entities[0];
        assert_eq!(world.get_component::<Name>(e).unwrap().0, "FullEntity");
        assert_eq!(
            world.get_component::<Position>(e).unwrap().0,
            Vec3::new(1.0, 2.0, 3.0)
        );
        assert_eq!(
            world.get_component::<LightComponent>(e).unwrap().intensity,
            0.9
        );

        // Tags merged from entity + prefab
        let tags = world.get_component::<Tags>(e).unwrap();
        assert!(tags.0.contains(&"custom-tag".to_string()));
        assert!(tags.0.contains(&"prefab-tag".to_string()));

        // Material
        let mat = world.get_component::<Material>(e).unwrap();
        assert_eq!(mat.color[0], 1.0);
        assert_eq!(mat.texture.as_deref(), Some("tex.png"));

        // Children
        let children = world.get_component::<Children>(e).unwrap();
        assert_eq!(children.0.len(), 1);
    }

    #[test]
    fn scene_definition_partial_eq() {
        let a = load_scene(r#"name = "A""#).unwrap();
        let b = load_scene(r#"name = "A""#).unwrap();
        let c = load_scene(r#"name = "C""#).unwrap();
        assert_eq!(a, b);
        assert_ne!(a, c);
    }

    #[cfg(feature = "physics")]
    #[test]
    fn toml_driven_physics_spawn() {
        use crate::physics::{Collider, PhysicsEngine, PhysicsPosition, RigidBody, Velocity};

        let toml_str = r#"
name = "Physics Spawn"
[[entities]]
name = "Ball"
position = [0.0, 10.0, 0.0]
[entities.physics]
body_type = "dynamic"
[entities.physics.collider]
shape = "ball"
radius = 0.5

[[entities]]
name = "Floor"
position = [0.0, 0.0, 0.0]
[entities.physics]
body_type = "static"
[entities.physics.collider]
shape = "box"
half_extents = [50.0, 0.5, 50.0]
"#;
        let scene = load_scene(toml_str).unwrap();
        let mut world = World::new();
        world.insert_resource(PhysicsEngine::new());

        let entities = spawn_scene(&mut world, &scene).unwrap();
        assert_eq!(entities.len(), 2);

        // Ball should have physics components
        let ball = entities[0];
        assert!(world.has_component::<RigidBody>(ball));
        assert!(world.has_component::<Collider>(ball));
        assert!(world.has_component::<PhysicsPosition>(ball));
        assert!(world.has_component::<Velocity>(ball));

        // Floor too
        let floor = entities[1];
        assert!(world.has_component::<RigidBody>(floor));

        // PhysicsEngine should have both registered
        let engine = world.get_resource::<PhysicsEngine>().unwrap();
        assert_eq!(engine.entity_count(), 2);
        assert!(engine.body_handle(ball).is_some());
        assert!(engine.body_handle(floor).is_some());
    }

    #[cfg(feature = "physics")]
    #[test]
    fn toml_driven_physics_capsule_and_kinematic() {
        use crate::physics::{PhysicsEngine, RigidBody};

        let toml_str = r#"
name = "Capsule"
[[entities]]
name = "Character"
position = [5.0, 0.0, 0.0]
[entities.physics]
body_type = "kinematic"
[entities.physics.collider]
shape = "capsule"
half_height = 0.8
radius = 0.3
"#;
        let scene = load_scene(toml_str).unwrap();
        let mut world = World::new();
        world.insert_resource(PhysicsEngine::new());

        let entities = spawn_scene(&mut world, &scene).unwrap();
        let rb = world.get_component::<RigidBody>(entities[0]).unwrap();
        assert_eq!(rb.body_type, impetus::BodyType::Kinematic);
    }

    #[cfg(feature = "physics")]
    #[test]
    fn toml_driven_physics_segment() {
        use crate::physics::{Collider, PhysicsEngine};

        let toml_str = r#"
name = "Segment"
[[entities]]
name = "Wall"
position = [0.0, 0.0, 0.0]
[entities.physics]
body_type = "static"
[entities.physics.collider]
shape = "segment"
point_a = [0.0, 0.0, 0.0]
point_b = [10.0, 0.0, 0.0]
"#;
        let scene = load_scene(toml_str).unwrap();
        let mut world = World::new();
        world.insert_resource(PhysicsEngine::new());

        let entities = spawn_scene(&mut world, &scene).unwrap();
        let col = world.get_component::<Collider>(entities[0]).unwrap();
        match &col.shape {
            impetus::ColliderShape::Segment { a, b } => {
                assert_eq!(*a, [0.0, 0.0, 0.0]);
                assert_eq!(*b, [10.0, 0.0, 0.0]);
            }
            _ => panic!("expected segment collider"),
        }
    }

    #[cfg(feature = "physics")]
    #[test]
    fn toml_driven_physics_3d_position() {
        use crate::physics::{PhysicsEngine, PhysicsPosition};

        let toml_str = r#"
name = "3D"
[[entities]]
name = "Floating"
position = [5.0, 20.0, -10.0]
[entities.physics]
body_type = "dynamic"
[entities.physics.collider]
shape = "ball"
radius = 1.0
"#;
        let scene = load_scene(toml_str).unwrap();
        let mut world = World::new();
        world.insert_resource(PhysicsEngine::new());

        let entities = spawn_scene(&mut world, &scene).unwrap();
        let pos = world.get_component::<PhysicsPosition>(entities[0]).unwrap();
        assert_eq!(pos.position[0], 5.0);
        assert_eq!(pos.position[1], 20.0);
        assert_eq!(pos.position[2], -10.0);
    }

    // -- Edge case tests --

    #[test]
    fn set_parent_self_parenting_rejected() {
        let mut world = World::new();
        let e = world.spawn();
        let result = set_parent(&mut world, e, e);
        assert!(result.is_err());
    }

    #[test]
    fn set_parent_already_same_parent() {
        let mut world = World::new();
        let parent = world.spawn();
        let child = world.spawn();
        set_parent(&mut world, child, parent).unwrap();
        // Setting same parent again should not duplicate
        set_parent(&mut world, child, parent).unwrap();
        let children = world.get_component::<Children>(parent).unwrap();
        assert_eq!(children.0.len(), 1);
    }

    #[test]
    fn spawn_scene_1000_entities() {
        let mut toml = String::from("name = \"Stress\"\n");
        for i in 0..1000 {
            toml.push_str(&format!(
                "[[entities]]\nname = \"E{i}\"\nposition = [{}.0, 0.0, 0.0]\n",
                i % 100
            ));
        }
        let scene = load_scene(&toml).unwrap();
        let mut world = World::new();
        let entities = spawn_scene(&mut world, &scene).unwrap();
        assert_eq!(entities.len(), 1000);
        assert_eq!(world.entity_count(), 1000);
    }

    // -- Transform tests --

    #[test]
    fn transform_default() {
        let t = Transform::default();
        assert_eq!(t.position, Vec3::ZERO);
        assert_eq!(t.rotation, hisab::Quat::IDENTITY);
        assert_eq!(t.scale, Vec3::ONE);
    }

    #[test]
    fn transform_from_position() {
        let t = Transform::from_position(Vec3::new(1.0, 2.0, 3.0));
        assert_eq!(t.position, Vec3::new(1.0, 2.0, 3.0));
        assert_eq!(t.scale, Vec3::ONE);
    }

    #[test]
    fn transform_builder() {
        let t =
            Transform::from_position(Vec3::new(1.0, 0.0, 0.0)).with_scale(Vec3::new(2.0, 2.0, 2.0));
        assert_eq!(t.scale, Vec3::new(2.0, 2.0, 2.0));
    }

    #[test]
    fn transform_matrix_identity() {
        let t = Transform::default();
        let m = t.matrix();
        assert_eq!(m, hisab::Mat4::IDENTITY);
    }

    #[test]
    fn transform_matrix_translation() {
        let t = Transform::from_position(Vec3::new(5.0, 10.0, 15.0));
        let m = t.matrix();
        // Translation is in the last column
        let col3 = m.col(3);
        assert_eq!(col3.x, 5.0);
        assert_eq!(col3.y, 10.0);
        assert_eq!(col3.z, 15.0);
    }

    #[test]
    fn global_transform_default() {
        let gt = GlobalTransform::default();
        assert_eq!(gt.0, hisab::Mat4::IDENTITY);
    }

    #[test]
    fn propagate_transforms_basic() {
        let mut world = World::new();
        let e = world.spawn();
        world
            .insert_component(e, Transform::from_position(Vec3::new(3.0, 4.0, 5.0)))
            .unwrap();

        propagate_transforms(&mut world);

        let gt = world.get_component::<GlobalTransform>(e).unwrap();
        let col3 = gt.0.col(3);
        assert_eq!(col3.x, 3.0);
        assert_eq!(col3.y, 4.0);
        assert_eq!(col3.z, 5.0);
    }

    #[test]
    fn propagate_transforms_hierarchy() {
        let mut world = World::new();
        let parent = world.spawn();
        let child = world.spawn();
        world
            .insert_component(parent, Transform::from_position(Vec3::new(10.0, 0.0, 0.0)))
            .unwrap();
        world
            .insert_component(child, Transform::from_position(Vec3::new(5.0, 0.0, 0.0)))
            .unwrap();
        set_parent(&mut world, child, parent).unwrap();

        propagate_transforms(&mut world);

        // Child's global position should be parent + child = 15.0
        let gt = world.get_component::<GlobalTransform>(child).unwrap();
        let col3 = gt.0.col(3);
        assert!((col3.x - 15.0).abs() < 0.001);
    }

    #[test]
    fn propagate_transforms_no_transform() {
        let mut world = World::new();
        let e = world.spawn();
        // Entity without Transform — propagate should not crash
        world
            .insert_component(e, Name("no_transform".into()))
            .unwrap();
        propagate_transforms(&mut world); // no panic
    }

    #[test]
    fn transform_as_component() {
        let mut world = World::new();
        let e = world.spawn();
        world
            .insert_component(e, Transform::from_position(Vec3::new(1.0, 2.0, 3.0)))
            .unwrap();
        assert!(world.has_component::<Transform>(e));

        let t = world.get_component::<Transform>(e).unwrap();
        assert_eq!(t.position, Vec3::new(1.0, 2.0, 3.0));
    }

    // -- Hierarchy hardening --

    #[test]
    fn set_parent_rejects_cycles_and_dead_entities() {
        let mut world = World::new();
        let [a, b, c] = std::array::from_fn(|_| world.spawn());
        set_parent(&mut world, b, a).unwrap();
        set_parent(&mut world, c, b).unwrap();
        assert!(set_parent(&mut world, a, c).is_err());
        assert!(set_parent(&mut world, a, a).is_err());

        let dead = world.spawn();
        world.despawn(dead).unwrap();
        assert!(set_parent(&mut world, c, dead).is_err());
        assert!(set_parent(&mut world, dead, a).is_err());

        // Nothing changed.
        assert!(!world.has_component::<Parent>(a));
        assert_eq!(world.get_component::<Parent>(c), Some(&Parent(b)));
        assert_eq!(world.get_component::<Children>(b).unwrap().0, [c]);
        assert_eq!(world.get_component::<Children>(a).unwrap().0, [b]);
    }

    #[test]
    fn despawn_recursive_takes_the_whole_subtree() {
        let mut world = World::new();
        let [root, a, b, grandchild, other] = std::array::from_fn(|_| world.spawn());
        for (child, parent) in [(a, root), (b, root), (grandchild, a)] {
            set_parent(&mut world, child, parent).unwrap();
        }
        // A stale list entry must not take an unrelated entity along.
        world
            .get_component_mut::<Children>(a)
            .unwrap()
            .0
            .push(other);

        despawn_recursive(&mut world, a).unwrap();
        assert!(!world.is_alive(a) && !world.is_alive(grandchild));
        assert!(world.is_alive(root) && world.is_alive(b) && world.is_alive(other));
        assert_eq!(world.get_component::<Children>(root).unwrap().0, [b]);
        assert!(despawn_recursive(&mut world, a).is_err());
    }

    fn translation(world: &World, entity: Entity) -> Option<Vec3> {
        world
            .get_component::<GlobalTransform>(entity)
            .map(|g| g.0.w_axis.truncate())
    }

    #[test]
    fn transforms_propagate_below_plain_root() {
        let mut world = World::new();
        let [root, child, grandchild] = std::array::from_fn(|_| world.spawn());
        set_parent(&mut world, child, root).unwrap();
        set_parent(&mut world, grandchild, child).unwrap();
        for (entity, x) in [(child, 1.0), (grandchild, 2.0)] {
            world
                .insert_component(entity, Transform::from_position(Vec3::X * x))
                .unwrap();
        }
        propagate_transforms(&mut world);
        assert_eq!(translation(&world, root), None);
        assert_eq!(translation(&world, child), Some(Vec3::X));
        assert_eq!(translation(&world, grandchild), Some(Vec3::X * 3.0));

        // The child becomes a root when its parent is gone.
        world.despawn(root).unwrap();
        world
            .get_component_mut::<Transform>(child)
            .unwrap()
            .position = Vec3::Y;
        propagate_transforms(&mut world);
        assert_eq!(translation(&world, child), Some(Vec3::Y));
    }

    #[test]
    fn transforms_propagate_through_deep_hierarchy() {
        let mut world = World::new();
        let mut entities = vec![world.spawn()];
        for i in 1..100_000 {
            let entity = world.spawn();
            // Not set_parent: it walks up to the root each time.
            world
                .insert_component(entity, Parent(entities[i - 1]))
                .unwrap();
            world
                .insert_component(entities[i - 1], Children(vec![entity]))
                .unwrap();
            entities.push(entity);
        }
        world
            .insert_component(entities[0], Transform::from_position(Vec3::X))
            .unwrap();
        propagate_transforms(&mut world);
        let last = *entities.last().unwrap();
        assert_eq!(translation(&world, last), Some(Vec3::X));
        despawn_recursive(&mut world, entities[0]).unwrap();
        assert_eq!(world.entity_count(), 0);
    }

    #[test]
    fn instance_scene_with_dead_parent_spawns_nothing() {
        let scene = load_scene("name = \"S\"\n[[entities]]\nname = \"E\"").unwrap();
        let mut world = World::new();
        let dead = world.spawn();
        world.despawn(dead).unwrap();
        assert!(instance_scene(&mut world, &scene, Some(dead)).is_err());
        assert_eq!(world.entity_count(), 0);
    }

    // -- Saving --

    #[test]
    fn save_keeps_children_once() {
        let scene = load_scene(
            r#"
name = "Tree"
[[entities]]
name = "Root"
position = [1.0, 0.0, 0.0]
[[entities.children]]
name = "Child"
light_intensity = 2.0
[[entities.children.children]]
name = "Grandchild"
tags = ["leaf"]
"#,
        )
        .unwrap();
        let mut world = World::new();
        let mut entities = spawn_scene(&mut world, &scene).unwrap();
        // List the child as well, and the root twice.
        entities.push(world.get_component::<Children>(entities[0]).unwrap().0[0]);
        entities.push(entities[0]);
        let saved = save_scene(&world, &entities, "Tree").unwrap();
        assert_eq!(load_scene(&saved).unwrap(), scene);
    }

    #[test]
    fn save_uses_transform_without_position() {
        let mut world = World::new();
        let e = world.spawn();
        world
            .insert_component(e, Transform::from_position(Vec3::new(1.0, 2.0, 3.0)))
            .unwrap();
        let saved = save_scene(&world, &[e], "T").unwrap();
        let def = &load_scene(&saved).unwrap().entities[0];
        assert_eq!(def.position, [1.0, 2.0, 3.0]);
    }

    #[cfg(all(feature = "physics", feature = "audio"))]
    #[test]
    fn save_keeps_physics_and_sound() {
        let scene = load_scene(
            r#"
name = "Things"
[[entities]]
name = "Ball"
sound = { source = "ball.wav", volume = 0.5, spatial = false, looping = true }
physics = { body_type = "dynamic", collider = { shape = "ball", radius = 0.75 } }
[[entities]]
name = "Floor"
physics = { body_type = "static", collider = { shape = "box", half_extents = [5.0, 1.0, 5.0] } }
[[entities]]
name = "Lift"
physics = { body_type = "kinematic", collider = { shape = "capsule", radius = 0.5, half_height = 1.0 } }
[[entities]]
name = "Edge"
physics = { body_type = "static", collider = { shape = "segment", point_a = [0.0, 0.0, 0.0], point_b = [3.0, 0.0, 0.0] } }
"#,
        )
        .unwrap();
        let mut world = World::new();
        let entities = spawn_scene(&mut world, &scene).unwrap();
        let saved = save_scene(&world, &entities, "Things").unwrap();
        assert_eq!(load_scene(&saved).unwrap(), scene);
    }

    // -- Validation --

    #[test]
    fn validate_scene_lists_mistakes() {
        let scene = load_scene(
            r#"
name = "Broken"
[[prefabs]]
name = "Lamp"
[[prefabs]]
name = "Lamp"
position = [nan, 0.0, 0.0]
[[entities]]
name = "A"
light_intensity = -1.0
[[entities.children]]
name = "B"
prefab = "Lmap"
sound = { source = "a.wav", volume = nan }
[[entities]]
name = "C"
position = [inf, 0.0, 0.0]
physics = { body_type = "dynmic", collider = { shape = "bal", radius = -1.0 } }
"#,
        )
        .unwrap();
        let problems = validate_scene(&scene);
        for expected in [
            "prefab 'Lamp': name is used more than once",
            "prefab 'Lamp': position",
            "entity 'A': bad light intensity",
            "entity 'A/B': unknown prefab 'Lmap'",
            "entity 'A/B': bad sound volume",
            "entity 'C': position",
            "entity 'C': unknown body type 'dynmic'",
            "entity 'C': unknown collider shape 'bal'",
            "entity 'C': collider sizes",
        ] {
            assert!(
                problems.iter().any(|p| p.starts_with(expected)),
                "missing {expected:?} in {problems:#?}"
            );
        }
        assert_eq!(problems.len(), 9, "{problems:#?}");

        // Spawning still works.
        assert_eq!(spawn_scene(&mut World::new(), &scene).unwrap().len(), 2);
    }

    #[test]
    fn scene_file_errors_name_the_file() {
        for path in ["does/not/exist.toml", "src", "README.md"] {
            assert!(load_scene_file(path).is_err(), "{path}");
        }
        let error = load_scene_file("does/not/exist.toml").unwrap_err();
        assert!(error.to_string().contains("does/not/exist.toml"));
    }

    #[test]
    fn save_covers_every_listed_live_entity() {
        let mut world = World::new();
        let [root, mid, leaf, stray] = std::array::from_fn(|i| {
            let e = world.spawn();
            world.insert_component(e, Name(format!("E{i}"))).unwrap();
            e
        });
        set_parent(&mut world, mid, root).unwrap();
        set_parent(&mut world, leaf, mid).unwrap();
        // The leaf keeps a parent that no longer exists.
        world.despawn(mid).unwrap();
        // Written by hand: not on the parent's list.
        world.insert_component(stray, Parent(root)).unwrap();

        let saved = save_scene(&world, &[root, mid, leaf, stray], "S").unwrap();
        let names = |defs: &[EntityDef]| defs.iter().map(|d| d.name.clone()).collect::<Vec<_>>();
        assert_eq!(
            names(&load_scene(&saved).unwrap().entities),
            ["E0", "E2", "E3"]
        );

        // A circle and a repeated entry end, too.
        world.insert_component(root, Parent(stray)).unwrap();
        world
            .insert_component(root, Children(vec![stray, stray]))
            .unwrap();
        world.insert_component(stray, Children(vec![root])).unwrap();
        let saved = save_scene(&world, &[root], "S").unwrap();
        let scene = load_scene(&saved).unwrap();
        assert_eq!(names(&scene.entities), ["E0"]);
        assert_eq!(names(&scene.entities[0].children), ["E3"]);
    }

    #[test]
    fn save_depth_matches_what_loads() {
        let mut world = World::new();
        let root = world.spawn();
        let mut last = root;
        for _ in 1..MAX_SAVE_DEPTH {
            let child = world.spawn();
            set_parent(&mut world, child, last).unwrap();
            last = child;
        }
        world.insert_component(last, Material::default()).unwrap();
        #[cfg(feature = "physics")]
        {
            use crate::physics::{Collider, RigidBody};
            world.insert_component(last, RigidBody::dynamic()).unwrap();
            world.insert_component(last, Collider::ball(1.0)).unwrap();
        }
        let saved = save_scene(&world, &[root], "Deep").unwrap();
        let mut def = &load_scene(&saved).unwrap().entities[0];
        while let Some(child) = def.children.first() {
            def = child;
        }
        assert!(def.material.is_some());
        #[cfg(feature = "physics")]
        assert!(def.physics.is_some());

        let child = world.spawn();
        set_parent(&mut world, child, last).unwrap();
        assert!(save_scene(&world, &[root], "Deep").is_err());
    }

    #[cfg(feature = "physics")]
    #[test]
    fn save_uses_body_position_without_position() {
        use crate::physics::PhysicsPosition;
        let mut world = World::new();
        let e = world.spawn();
        let body = PhysicsPosition {
            position: [1.0, 2.0, 3.0],
            rotation: 0.0,
        };
        world.insert_component(e, body).unwrap();
        world.insert_component(e, Transform::default()).unwrap();
        let position = |world: &World| {
            let saved = save_scene(world, &[e], "S").unwrap();
            load_scene(&saved).unwrap().entities[0].position
        };
        assert_eq!(position(&world), [1.0, 2.0, 3.0]);
        world.insert_component(e, Position(Vec3::ONE)).unwrap();
        assert_eq!(position(&world), [1.0; 3]);
    }

    #[test]
    fn validate_scene_shortens_long_paths() {
        let mut def = load_scene("name = \"S\"\n[[entities]]\nname = \"E\"\nprefab = \"P\"")
            .unwrap()
            .entities
            .remove(0);
        for _ in 0..20 {
            let mut parent = def.clone();
            parent.name = "ü".repeat(1000);
            parent.prefab = None;
            parent.children = vec![def];
            def = parent;
        }
        let scene = SceneDefinition {
            name: "S".into(),
            description: String::new(),
            prefabs: vec![],
            entities: vec![def],
        };
        let problems = validate_scene(&scene);
        assert_eq!(problems.len(), 1);
        assert!(problems[0].starts_with("entity '…/ü"), "{}", problems[0]);
        assert!(problems[0].ends_with("/E': unknown prefab 'P'"));
        assert!(problems[0].chars().count() < 250);
    }
}
