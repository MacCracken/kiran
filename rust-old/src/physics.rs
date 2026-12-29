//! Impetus physics engine bridge
//!
//! Connects the impetus physics engine to kiran's ECS. Provides:
//! - Physics components (`RigidBody`, `Collider`, `Velocity`, `PhysicsPosition`)
//! - A `PhysicsEngine` resource wrapping `impetus::PhysicsWorld`
//! - A `physics_step` system function for the game loop

use std::collections::{HashMap, HashSet};

use crate::world::{Entity, EventBus, World};

// ---------------------------------------------------------------------------
// Physics components (stored on kiran entities)
// ---------------------------------------------------------------------------

/// Rigid body component — marks an entity as physics-simulated.
#[derive(Debug, Clone)]
pub struct RigidBody {
    /// Body type (dynamic, static, or kinematic).
    pub body_type: impetus::BodyType,
    /// Linear damping coefficient.
    pub linear_damping: f64,
    /// Angular damping coefficient.
    pub angular_damping: f64,
    /// Whether rotation is locked.
    pub fixed_rotation: bool,
    /// Gravity scale override (None = default).
    pub gravity_scale: Option<f64>,
}

impl RigidBody {
    /// Dynamic body — affected by gravity and forces.
    pub fn dynamic() -> Self {
        Self {
            body_type: impetus::BodyType::Dynamic,
            linear_damping: 0.0,
            angular_damping: 0.0,
            fixed_rotation: false,
            gravity_scale: None,
        }
    }

    /// Static body — immovable.
    pub fn fixed() -> Self {
        Self {
            body_type: impetus::BodyType::Static,
            linear_damping: 0.0,
            angular_damping: 0.0,
            fixed_rotation: false,
            gravity_scale: None,
        }
    }

    /// Kinematic body — moved by you, not by forces: write its
    /// [`PhysicsPosition`] or [`Velocity`] component.
    pub fn kinematic() -> Self {
        Self {
            body_type: impetus::BodyType::Kinematic,
            linear_damping: 0.0,
            angular_damping: 0.0,
            fixed_rotation: false,
            gravity_scale: None,
        }
    }

    /// Set linear and angular damping.
    pub fn with_damping(mut self, linear: f64, angular: f64) -> Self {
        self.linear_damping = linear;
        self.angular_damping = angular;
        self
    }

    /// Lock rotation so the body cannot rotate.
    pub fn with_fixed_rotation(mut self) -> Self {
        self.fixed_rotation = true;
        self
    }

    /// Override the gravity scale for this body.
    pub fn with_gravity_scale(mut self, scale: f64) -> Self {
        self.gravity_scale = Some(scale);
        self
    }
}

/// Collider component — defines the collision shape for a physics entity.
#[derive(Debug, Clone)]
pub struct Collider {
    /// Collision shape geometry.
    pub shape: impetus::ColliderShape,
    /// Local offset from the body origin.
    pub offset: [f64; 3],
    /// Physics material (friction, restitution).
    pub material: impetus::PhysicsMaterial,
    /// If true, detects overlaps but does not generate contacts.
    pub is_sensor: bool,
    /// Explicit mass override (None = computed from shape).
    pub mass: Option<f64>,
    /// Collision layer bitmask (which layers this collider belongs to).
    pub collision_layer: u32,
    /// Collision mask bitmask (which layers this collider interacts with).
    pub collision_mask: u32,
}

impl Collider {
    /// Create a sphere collider with the given radius.
    pub fn ball(radius: f64) -> Self {
        Self {
            shape: impetus::ColliderShape::Ball { radius },
            offset: [0.0, 0.0, 0.0],
            material: impetus::PhysicsMaterial::default(),
            is_sensor: false,
            mass: None,
            collision_layer: 0xFFFF_FFFF,
            collision_mask: 0xFFFF_FFFF,
        }
    }

    /// Create a box collider from half-extents.
    pub fn cuboid(hx: f64, hy: f64, hz: f64) -> Self {
        Self {
            shape: impetus::ColliderShape::Box {
                half_extents: [hx, hy, hz],
            },
            offset: [0.0, 0.0, 0.0],
            material: impetus::PhysicsMaterial::default(),
            is_sensor: false,
            mass: None,
            collision_layer: 0xFFFF_FFFF,
            collision_mask: 0xFFFF_FFFF,
        }
    }

    /// Create a capsule collider from half-height and radius.
    pub fn capsule(half_height: f64, radius: f64) -> Self {
        Self {
            shape: impetus::ColliderShape::Capsule {
                half_height,
                radius,
            },
            offset: [0.0, 0.0, 0.0],
            material: impetus::PhysicsMaterial::default(),
            is_sensor: false,
            mass: None,
            collision_layer: 0xFFFF_FFFF,
            collision_mask: 0xFFFF_FFFF,
        }
    }

    /// Segment collider — a line between two points.
    pub fn segment(a: [f64; 3], b: [f64; 3]) -> Self {
        Self {
            shape: impetus::ColliderShape::Segment { a, b },
            offset: [0.0, 0.0, 0.0],
            material: impetus::PhysicsMaterial::default(),
            is_sensor: false,
            mass: None,
            collision_layer: 0xFFFF_FFFF,
            collision_mask: 0xFFFF_FFFF,
        }
    }

    /// Convex hull from a set of points.
    pub fn convex_hull(points: Vec<[f64; 3]>) -> Self {
        Self {
            shape: impetus::ColliderShape::ConvexHull { points },
            offset: [0.0, 0.0, 0.0],
            material: impetus::PhysicsMaterial::default(),
            is_sensor: false,
            mass: None,
            collision_layer: 0xFFFF_FFFF,
            collision_mask: 0xFFFF_FFFF,
        }
    }

    /// Set the physics material.
    pub fn with_material(mut self, material: impetus::PhysicsMaterial) -> Self {
        self.material = material;
        self
    }

    /// Set the local offset from the body origin.
    pub fn with_offset(mut self, offset: [f64; 3]) -> Self {
        self.offset = offset;
        self
    }

    /// Mark this collider as a sensor (overlap-only, no contacts).
    pub fn sensor(mut self) -> Self {
        self.is_sensor = true;
        self
    }

    /// Override the computed mass with an explicit value.
    pub fn with_mass(mut self, mass: f64) -> Self {
        self.mass = Some(mass);
        self
    }

    /// Set the collision layer bitmask.
    pub fn with_layer(mut self, layer: u32) -> Self {
        self.collision_layer = layer;
        self
    }

    /// Set the collision mask bitmask.
    pub fn with_mask(mut self, mask: u32) -> Self {
        self.collision_mask = mask;
        self
    }
}

/// Velocity component — readable/writable linear and angular velocity.
///
/// [`physics_step`] hands a changed value to the physics engine before stepping
/// and writes the new velocity back afterwards.
///
/// With the `physics-3d` feature, impetus exposes rotation as one angle about the
/// z axis. Writing this component or [`PhysicsPosition`] therefore resets the
/// body's rotation and spin about x and y.
#[derive(Debug, Clone, Default)]
pub struct Velocity {
    /// Linear velocity vector.
    pub linear: [f64; 3],
    /// Angular velocity (radians/second).
    pub angular: f64,
}

// ---------------------------------------------------------------------------
// Position component (f64 precision for physics)
// ---------------------------------------------------------------------------

/// Physics position — f64 precision. Updated by the physics engine each step.
///
/// Writing a new value moves the body there on the next [`physics_step`]. See
/// [`Velocity`] for a limitation with `physics-3d`.
#[derive(Debug, Clone)]
pub struct PhysicsPosition {
    /// World-space position.
    pub position: [f64; 3],
    /// Rotation angle in radians.
    pub rotation: f64,
}

impl Default for PhysicsPosition {
    fn default() -> Self {
        Self {
            position: [0.0, 0.0, 0.0],
            rotation: 0.0,
        }
    }
}

// ---------------------------------------------------------------------------
// Physics engine resource
// ---------------------------------------------------------------------------

/// Position and velocity of a body as last exchanged with its components.
#[derive(Debug, Clone, Copy, PartialEq)]
struct Motion {
    position: [f64; 3],
    rotation: f64,
    linear: [f64; 3],
    angular: f64,
}

/// A registered entity's body.
struct Body {
    handle: impetus::BodyHandle,
    synced: Motion,
    /// Whether the entity's [`PhysicsPosition`] holds `synced`. Not the case for a
    /// component that was added after the first step.
    position_synced: bool,
    /// The same for [`Velocity`].
    velocity_synced: bool,
    kinematic: bool,
}

impl Body {
    /// Whether this moves without being affected by what it touches.
    fn is_moving_platform(&self) -> bool {
        self.kinematic && (self.synced.linear != [0.0; 3] || self.synced.angular != 0.0)
    }
}

/// What the game changed in the components of an entity since the last step. Each
/// axis counts on its own: setting the horizontal speed must not undo a jump impulse.
#[derive(Debug, Default)]
struct Change {
    position: [Option<f64>; 3],
    rotation: Option<f64>,
    linear: [Option<f64>; 3],
    angular: Option<f64>,
}

impl Change {
    fn find(body: &Body, pos: Option<&PhysicsPosition>, vel: Option<&Velocity>) -> Self {
        // Without the third dimension, bodies always report 0 for it. A game that
        // keeps something else there, such as a layer, does not move the body.
        let dimensions = if cfg!(feature = "physics-3d") { 3 } else { 2 };
        let differing = |now: [f64; 3], synced: [f64; 3]| {
            std::array::from_fn(|i| (i < dimensions && now[i] != synced[i]).then_some(now[i]))
        };
        let synced = &body.synced;
        let pos = pos.filter(|_| body.position_synced);
        let vel = vel.filter(|_| body.velocity_synced);
        Self {
            position: pos
                .map(|p| differing(p.position, synced.position))
                .unwrap_or_default(),
            rotation: pos.map(|p| p.rotation).filter(|r| *r != synced.rotation),
            linear: vel
                .map(|v| differing(v.linear, synced.linear))
                .unwrap_or_default(),
            angular: vel.map(|v| v.angular).filter(|a| *a != synced.angular),
        }
    }

    fn values(&self) -> impl Iterator<Item = f64> {
        let vectors = self.position.into_iter().chain(self.linear);
        vectors.chain([self.rotation, self.angular]).flatten()
    }

    /// The given state with the changed values replaced.
    fn apply(&self, state: impetus::BodyState) -> impetus::BodyState {
        let merge = |changed: [Option<f64>; 3], current: [f64; 3]| {
            std::array::from_fn(|i| changed[i].unwrap_or(current[i]))
        };
        impetus::BodyState {
            position: merge(self.position, state.position),
            rotation: self.rotation.unwrap_or(state.rotation),
            linear_velocity: merge(self.linear, state.linear_velocity),
            angular_velocity: self.angular.unwrap_or(state.angular_velocity),
            ..state
        }
    }
}

/// The physics engine resource — wraps an impetus PhysicsWorld.
/// Stored as a kiran resource via `world.insert_resource(PhysicsEngine::new())`.
pub struct PhysicsEngine {
    /// The underlying impetus physics world.
    pub physics: impetus::PhysicsWorld,
    /// Maps kiran entity -> impetus body
    entity_to_body: HashMap<Entity, Body>,
    /// Maps impetus BodyHandle -> kiran entity
    body_to_entity: HashMap<impetus::BodyHandle, Entity>,
    /// Maps kiran entity -> impetus ColliderHandle
    entity_to_collider: HashMap<Entity, impetus::ColliderHandle>,
    /// Maps impetus ColliderHandle -> kiran entity (reverse lookup, O(1))
    collider_to_entity: HashMap<impetus::ColliderHandle, Entity>,
    /// Contacts that ended because a body was unregistered, for the next step.
    ended_contacts: Vec<PhysicsCollisionEvent>,
}

impl PhysicsEngine {
    /// Create a new physics engine with default configuration.
    pub fn new() -> Self {
        Self::with_config(impetus::WorldConfig::default())
    }

    /// Create with custom configuration.
    pub fn with_config(config: impetus::WorldConfig) -> Self {
        Self {
            physics: impetus::PhysicsWorld::new(config),
            entity_to_body: HashMap::new(),
            body_to_entity: HashMap::new(),
            entity_to_collider: HashMap::new(),
            collider_to_entity: HashMap::new(),
            ended_contacts: Vec::new(),
        }
    }

    /// Register a kiran entity with the physics engine.
    ///
    /// Registering an entity again replaces its body. The body starts at rest; on
    /// the first [`physics_step`] it takes over the entity's [`Velocity`] and
    /// [`PhysicsPosition`] components, if there are any. One that is added later is
    /// filled in by the next step; change it after that.
    pub fn register(
        &mut self,
        entity: Entity,
        rb: &RigidBody,
        pos: &PhysicsPosition,
        collider: &Collider,
    ) {
        self.unregister(entity);
        let body_handle = self.physics.add_body(impetus::BodyDesc {
            body_type: rb.body_type,
            position: pos.position,
            rotation: pos.rotation,
            linear_velocity: [0.0, 0.0, 0.0],
            angular_velocity: 0.0,
            linear_damping: rb.linear_damping,
            angular_damping: rb.angular_damping,
            fixed_rotation: rb.fixed_rotation,
            gravity_scale: rb.gravity_scale,
        });

        let collider_handle = self.physics.add_collider(
            body_handle,
            impetus::ColliderDesc {
                shape: collider.shape.clone(),
                offset: collider.offset,
                material: collider.material.clone(),
                is_sensor: collider.is_sensor,
                mass: collider.mass,
                collision_layer: collider.collision_layer,
                collision_mask: collider.collision_mask,
            },
        );

        self.entity_to_body.insert(
            entity,
            Body {
                handle: body_handle,
                synced: Motion {
                    position: pos.position,
                    rotation: pos.rotation,
                    linear: [0.0; 3],
                    angular: 0.0,
                },
                position_synced: true,
                velocity_synced: true,
                kinematic: rb.body_type == impetus::BodyType::Kinematic,
            },
        );
        self.body_to_entity.insert(body_handle, entity);
        self.entity_to_collider.insert(entity, collider_handle);
        self.collider_to_entity.insert(collider_handle, entity);
    }

    /// Unregister a kiran entity from the physics engine.
    ///
    /// [`physics_step`] does this for entities that were despawned. What the entity
    /// touched is woken up, and the next [`physics_step`] publishes
    /// [`PhysicsCollisionEvent::Stopped`] for it. [`collision_events`] does not
    /// return these.
    ///
    /// [`collision_events`]: Self::collision_events
    pub fn unregister(&mut self, entity: Entity) {
        self.unregister_all(&[entity]);
    }

    /// [`unregister`](Self::unregister) several entities. The contacts of the last
    /// step are searched only once.
    pub(crate) fn unregister_all(&mut self, entities: &[Entity]) {
        let colliders = entities
            .iter()
            .filter_map(|entity| self.entity_to_collider.get(entity).copied())
            .collect();
        for (entity_a, entity_b) in self.wake_touching(&colliders) {
            let stopped = PhysicsCollisionEvent::Stopped { entity_a, entity_b };
            self.ended_contacts.push(stopped);
        }
        for &entity in entities {
            self.remove(entity);
        }
    }

    fn remove(&mut self, entity: Entity) {
        if let Some(body) = self.entity_to_body.remove(&entity) {
            if let Err(error) = self.physics.remove_body(body.handle) {
                tracing::warn!(%entity, %error, "failed to remove physics body");
            }
            self.body_to_entity.remove(&body.handle);
        }
        if let Some(collider_handle) = self.entity_to_collider.remove(&entity) {
            self.collider_to_entity.remove(&collider_handle);
        }
    }

    /// Wake the bodies that touch one of the given colliders since the last step, and
    /// return the pairs of entities. impetus itself does not notice when the ground
    /// below a sleeping body is moved away.
    fn wake_touching(
        &mut self,
        colliders: &HashSet<impetus::ColliderHandle>,
    ) -> Vec<(Entity, Entity)> {
        use impetus::CollisionEvent::{Ongoing, Started, Stopped};

        if colliders.is_empty() {
            return Vec::new();
        }
        // A step of several sub-steps can report a pair more than once. The last
        // event tells whether the two still touch.
        let mut seen = HashSet::new();
        let mut touching = Vec::new();
        for event in self.physics.collision_events().iter().rev() {
            let (a, b, touches) = match *event {
                Started {
                    collider_a,
                    collider_b,
                }
                | Ongoing {
                    collider_a,
                    collider_b,
                } => (collider_a, collider_b, true),
                Stopped {
                    collider_a,
                    collider_b,
                } => (collider_a, collider_b, false),
                _ => continue,
            };
            if (colliders.contains(&a) || colliders.contains(&b))
                && seen.insert((a.min(b), a.max(b)))
                && touches
                && let Some(entity_a) = self.find_entity_for_collider(a)
                && let Some(entity_b) = self.find_entity_for_collider(b)
            {
                touching.push((entity_a, entity_b));
            }
        }
        for entity in touching.iter().flat_map(|&(a, b)| [a, b]) {
            if let Some(body) = self.entity_to_body.get(&entity) {
                let nothing = impetus::Force::new(0.0, 0.0, 0.0);
                self.physics.apply_force(body.handle, nothing);
            }
        }
        touching
    }

    /// Number of registered entities.
    #[must_use]
    pub fn entity_count(&self) -> usize {
        self.entity_to_body.len()
    }

    /// Apply a force to an entity's physics body.
    pub fn apply_force(&mut self, entity: Entity, force: impetus::Force) {
        if let Some(body) = self.entity_to_body.get(&entity) {
            self.physics.apply_force(body.handle, force);
        }
    }

    /// Apply an impulse to an entity's physics body.
    pub fn apply_impulse(&mut self, entity: Entity, impulse: impetus::Impulse) {
        if let Some(body) = self.entity_to_body.get(&entity) {
            self.physics.apply_impulse(body.handle, impulse);
        }
    }

    /// Get the impetus body handle for a kiran entity.
    #[must_use]
    pub fn body_handle(&self, entity: Entity) -> Option<impetus::BodyHandle> {
        self.entity_to_body.get(&entity).map(|body| body.handle)
    }

    /// Get the kiran entity ID for an impetus body handle.
    #[must_use]
    pub fn entity_for_body(&self, handle: impetus::BodyHandle) -> Option<Entity> {
        self.body_to_entity.get(&handle).copied()
    }

    /// Cast a ray and return the first entity hit.
    pub fn raycast(
        &self,
        origin: [f64; 3],
        direction: [f64; 3],
        max_dist: f64,
    ) -> Option<RaycastHit> {
        let hit = self.physics.raycast(origin, direction, max_dist)?;
        let entity = self.find_entity_for_collider(hit.collider)?;
        Some(RaycastHit {
            entity,
            point: hit.point,
            normal: hit.normal,
            distance: hit.distance,
        })
    }

    /// Spawn a particle in the physics world.
    pub fn spawn_particle(&mut self, particle: impetus::Particle) -> impetus::ParticleHandle {
        self.physics.spawn_particle(particle)
    }

    /// Get collision events from the last step, mapped to kiran entity IDs.
    ///
    /// Contacts that ended because a body was removed are missing here: only
    /// [`physics_step`] publishes them.
    pub fn collision_events(&self) -> Vec<PhysicsCollisionEvent> {
        self.physics
            .collision_events()
            .iter()
            .filter_map(|event| match event {
                impetus::CollisionEvent::Started {
                    collider_a,
                    collider_b,
                } => {
                    let entity_a = self.find_entity_for_collider(*collider_a)?;
                    let entity_b = self.find_entity_for_collider(*collider_b)?;
                    Some(PhysicsCollisionEvent::Started { entity_a, entity_b })
                }
                impetus::CollisionEvent::Stopped {
                    collider_a,
                    collider_b,
                } => {
                    let entity_a = self.find_entity_for_collider(*collider_a)?;
                    let entity_b = self.find_entity_for_collider(*collider_b)?;
                    Some(PhysicsCollisionEvent::Stopped { entity_a, entity_b })
                }
                _ => None,
            })
            .collect()
    }

    fn find_entity_for_collider(&self, collider: impetus::ColliderHandle) -> Option<Entity> {
        self.collider_to_entity.get(&collider).copied()
    }
}

impl Default for PhysicsEngine {
    fn default() -> Self {
        Self::new()
    }
}

// ---------------------------------------------------------------------------
// Collision events (kiran-facing)
// ---------------------------------------------------------------------------

/// Physics collision event — uses kiran entity IDs instead of impetus handles.
#[derive(Debug, Clone)]
#[non_exhaustive]
pub enum PhysicsCollisionEvent {
    /// Two entities began colliding.
    Started {
        /// First entity in the collision pair.
        entity_a: Entity,
        /// Second entity in the collision pair.
        entity_b: Entity,
    },
    /// Two entities stopped colliding.
    Stopped {
        /// First entity in the collision pair.
        entity_a: Entity,
        /// Second entity in the collision pair.
        entity_b: Entity,
    },
}

// ---------------------------------------------------------------------------
// Debug rendering
// ---------------------------------------------------------------------------

/// A debug wireframe shape for visualization.
#[derive(Debug, Clone)]
pub struct DebugShape {
    /// The entity this shape belongs to.
    pub entity: Entity,
    /// Shape geometry type.
    pub kind: DebugShapeKind,
    /// World-space position, including the collider's offset from the body.
    pub position: [f64; 3],
    /// Rotation angle in radians.
    pub rotation: f64,
}

/// The kind of debug wireframe shape.
#[derive(Debug, Clone)]
#[non_exhaustive]
pub enum DebugShapeKind {
    /// Circle wireframe.
    Circle {
        /// Circle radius.
        radius: f64,
    },
    /// Box wireframe.
    Box {
        /// Half-extents along each axis.
        half_extents: [f64; 3],
    },
    /// Capsule wireframe.
    Capsule {
        /// Half the height of the cylindrical section.
        half_height: f64,
        /// Radius of the hemispherical caps.
        radius: f64,
    },
    /// Line segment wireframe.
    Segment {
        /// Start point.
        a: [f64; 3],
        /// End point.
        b: [f64; 3],
    },
}

impl PhysicsEngine {
    /// Generate debug wireframe shapes for all registered colliders.
    pub fn debug_shapes(&self, world: &World) -> Vec<DebugShape> {
        let mut shapes = Vec::new();

        for &entity in self.entity_to_body.keys() {
            let Some(collider) = world.get_component::<Collider>(entity) else {
                continue;
            };

            let (position, rotation) = world
                .get_component::<PhysicsPosition>(entity)
                .map(|p| (p.position, p.rotation))
                .unwrap_or(([0.0, 0.0, 0.0], 0.0));

            let kind = match &collider.shape {
                impetus::ColliderShape::Ball { radius } => {
                    DebugShapeKind::Circle { radius: *radius }
                }
                impetus::ColliderShape::Box { half_extents } => DebugShapeKind::Box {
                    half_extents: *half_extents,
                },
                impetus::ColliderShape::Capsule {
                    half_height,
                    radius,
                } => DebugShapeKind::Capsule {
                    half_height: *half_height,
                    radius: *radius,
                },
                impetus::ColliderShape::Segment { a, b } => {
                    DebugShapeKind::Segment { a: *a, b: *b }
                }
                _ => continue,
            };

            // The offset is local to the body, so it turns with it (about z).
            let [ox, oy, oz] = collider.offset;
            let (sin, cos) = rotation.sin_cos();
            shapes.push(DebugShape {
                entity,
                kind,
                position: [
                    position[0] + ox * cos - oy * sin,
                    position[1] + ox * sin + oy * cos,
                    position[2] + oz,
                ],
                rotation,
            });
        }

        shapes
    }
}

// ---------------------------------------------------------------------------
// Raycast result
// ---------------------------------------------------------------------------

/// Result of a raycast query, mapped to kiran entity IDs.
#[derive(Debug, Clone)]
pub struct RaycastHit {
    /// The entity that was hit.
    pub entity: Entity,
    /// World-space hit point.
    pub point: [f64; 3],
    /// Surface normal at the hit point.
    pub normal: [f64; 3],
    /// Distance from the ray origin to the hit point.
    pub distance: f64,
}

// ---------------------------------------------------------------------------
// System function
// ---------------------------------------------------------------------------

/// Step the physics simulation and sync it with kiran components.
///
/// Before the step, bodies of despawned entities are removed, and values of
/// [`PhysicsPosition`] and [`Velocity`] components that changed since the last
/// step are handed to the engine. After it, both are written back and collision
/// events are published to the [`EventBus`]. An event can name an entity that was
/// despawned since the last step.
///
/// Call this from your game loop:
/// ```ignore
/// while clock.consume_fixed() {
///     physics_step(&mut world);
/// }
/// ```
pub fn physics_step(world: &mut World) {
    let Some(engine) = world.get_resource::<PhysicsEngine>() else {
        return;
    };

    // Find what the game changed since the last step.
    let mut moving: HashSet<impetus::ColliderHandle> = HashSet::new();
    let mut dead: Vec<Entity> = Vec::new();
    let mut changes: Vec<(Entity, Change)> = Vec::new();
    let mut presence: Vec<(Entity, bool, bool)> = Vec::new();
    for (&entity, body) in &engine.entity_to_body {
        if !world.is_alive(entity) {
            dead.push(entity);
            continue;
        }
        let pos = world.get_component::<PhysicsPosition>(entity);
        let vel = world.get_component::<Velocity>(entity);
        // The components found now are the ones written back below.
        if (pos.is_some(), vel.is_some()) != (body.position_synced, body.velocity_synced) {
            presence.push((entity, pos.is_some(), vel.is_some()));
        }
        let change = Change::find(body, pos, vel);
        let mut changed = change.values().next().is_some();
        if changed && !change.values().all(f64::is_finite) {
            tracing::warn!(%entity, "ignored non-finite physics position or velocity");
            changed = false;
        }
        if changed || body.is_moving_platform() {
            moving.extend(engine.entity_to_collider.get(&entity));
        }
        if changed {
            changes.push((entity, change));
        }
    }

    let Some(engine) = world.get_resource_mut::<PhysicsEngine>() else {
        return;
    };
    if !dead.is_empty() {
        tracing::debug!(
            count = dead.len(),
            "removing physics bodies of despawned entities"
        );
        engine.unregister_all(&dead);
    }
    for (entity, position_synced, velocity_synced) in presence {
        if let Some(body) = engine.entity_to_body.get_mut(&entity) {
            body.position_synced = position_synced;
            body.velocity_synced = velocity_synced;
        }
    }
    engine.wake_touching(&moving);
    for (entity, change) in changes {
        let Some(handle) = engine.body_handle(entity) else {
            continue;
        };
        // Start from the current state: it includes impulses since the last step.
        let result = engine
            .physics
            .get_body_state(handle)
            .and_then(|state| engine.physics.set_body_state(handle, &change.apply(state)));
        if let Err(error) = result {
            tracing::warn!(%entity, %error, "failed to move physics body");
        }
    }

    engine.physics.step();
    let mut events = std::mem::take(&mut engine.ended_contacts);
    events.extend(engine.collision_events());

    // Read the new state back into a buffer, then into the components.
    let mut updates: Vec<(Entity, Motion)> = Vec::with_capacity(engine.entity_to_body.len());
    for (&entity, body) in &mut engine.entity_to_body {
        if let Ok(state) = engine.physics.get_body_state(body.handle) {
            body.synced = Motion {
                position: state.position,
                rotation: state.rotation,
                linear: state.linear_velocity,
                angular: state.angular_velocity,
            };
            updates.push((entity, body.synced));
        }
    }
    for (entity, motion) in updates {
        if let Some(pos) = world.get_component_mut::<PhysicsPosition>(entity) {
            pos.position = motion.position;
            pos.rotation = motion.rotation;
        }
        if let Some(vel) = world.get_component_mut::<Velocity>(entity) {
            vel.linear = motion.linear;
            vel.angular = motion.angular;
        }
    }

    // Publish collision events to kiran event bus
    if let Some(bus) = world.get_resource_mut::<EventBus>() {
        for event in events {
            bus.publish(event);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn create_physics_engine() {
        let engine = PhysicsEngine::new();
        assert_eq!(engine.physics.body_count(), 0);
    }

    fn test_entity(index: u32) -> Entity {
        Entity::new(index, 0)
    }

    #[test]
    fn register_entity() {
        let mut engine = PhysicsEngine::new();
        let e = test_entity(42);

        engine.register(
            e,
            &RigidBody::dynamic(),
            &PhysicsPosition {
                position: [0.0, 10.0, 0.0],
                rotation: 0.0,
            },
            &Collider::ball(0.5),
        );

        assert_eq!(engine.physics.body_count(), 1);
        assert!(engine.body_handle(e).is_some());
        assert_eq!(
            engine.entity_for_body(engine.body_handle(e).unwrap()),
            Some(e)
        );
    }

    #[test]
    fn unregister_entity() {
        let mut engine = PhysicsEngine::new();
        let e = test_entity(1);
        engine.register(
            e,
            &RigidBody::dynamic(),
            &PhysicsPosition::default(),
            &Collider::ball(1.0),
        );
        assert_eq!(engine.physics.body_count(), 1);

        engine.unregister(e);
        assert_eq!(engine.physics.body_count(), 0);
        assert!(engine.body_handle(e).is_none());
    }

    #[test]
    fn physics_step_updates_position() {
        let mut world = World::new();
        world.insert_resource(PhysicsEngine::new());
        world.insert_resource(EventBus::new());

        let entity = world.spawn();
        world
            .insert_component(
                entity,
                PhysicsPosition {
                    position: [0.0, 10.0, 0.0],
                    rotation: 0.0,
                },
            )
            .unwrap();
        world.insert_component(entity, Velocity::default()).unwrap();

        {
            let engine = world.get_resource_mut::<PhysicsEngine>().unwrap();
            engine.register(
                entity,
                &RigidBody::dynamic(),
                &PhysicsPosition {
                    position: [0.0, 10.0, 0.0],
                    rotation: 0.0,
                },
                &Collider::ball(0.5),
            );
        }

        for _ in 0..60 {
            physics_step(&mut world);
        }

        let pos = world.get_component::<PhysicsPosition>(entity).unwrap();
        assert!(
            pos.position[1] < 10.0,
            "body should have fallen under gravity"
        );
    }

    #[test]
    fn component_builders() {
        let rb = RigidBody::dynamic()
            .with_damping(0.1, 0.05)
            .with_fixed_rotation()
            .with_gravity_scale(0.5);
        assert_eq!(rb.linear_damping, 0.1);
        assert!(rb.fixed_rotation);
        assert_eq!(rb.gravity_scale, Some(0.5));

        let col = Collider::cuboid(1.0, 2.0, 3.0)
            .with_material(impetus::PhysicsMaterial::rubber())
            .with_offset([0.0, 1.0, 0.0])
            .sensor();
        assert!(col.is_sensor);
        assert_eq!(col.offset, [0.0, 1.0, 0.0]);
    }

    #[test]
    fn apply_force_to_entity() {
        let mut engine = PhysicsEngine::new();
        let e = test_entity(1);
        engine.register(
            e,
            &RigidBody::dynamic(),
            &PhysicsPosition::default(),
            &Collider::ball(1.0),
        );

        engine.apply_force(e, impetus::Force::new(10.0, 0.0, 0.0));
        engine.apply_impulse(e, impetus::Impulse::new(0.0, 5.0, 0.0));
        engine.physics.step();
    }

    #[test]
    fn entity_count() {
        let mut engine = PhysicsEngine::new();
        assert_eq!(engine.entity_count(), 0);

        let e1 = test_entity(1);
        engine.register(
            e1,
            &RigidBody::dynamic(),
            &PhysicsPosition::default(),
            &Collider::ball(1.0),
        );
        assert_eq!(engine.entity_count(), 1);

        let e2 = test_entity(2);
        engine.register(
            e2,
            &RigidBody::fixed(),
            &PhysicsPosition::default(),
            &Collider::cuboid(1.0, 1.0, 1.0),
        );
        assert_eq!(engine.entity_count(), 2);

        engine.unregister(e1);
        assert_eq!(engine.entity_count(), 1);
    }

    #[test]
    fn debug_shapes_basic() {
        let mut world = World::new();
        let mut engine = PhysicsEngine::new();

        let e = world.spawn();
        let rb = RigidBody::dynamic();
        let col = Collider::ball(2.0);
        let pos = PhysicsPosition {
            position: [5.0, 10.0, 0.0],
            rotation: 0.5,
        };

        world.insert_component(e, col.clone()).unwrap();
        world.insert_component(e, pos.clone()).unwrap();

        engine.register(e, &rb, &pos, &col);
        world.insert_resource(engine);

        let engine = world.get_resource::<PhysicsEngine>().unwrap();
        let shapes = engine.debug_shapes(&world);
        assert_eq!(shapes.len(), 1);
        assert_eq!(shapes[0].entity, e);
        assert_eq!(shapes[0].position, [5.0, 10.0, 0.0]);

        match &shapes[0].kind {
            DebugShapeKind::Circle { radius } => assert_eq!(*radius, 2.0),
            _ => panic!("expected circle"),
        }
    }

    #[test]
    fn debug_shapes_multiple_types() {
        let mut world = World::new();
        let mut engine = PhysicsEngine::new();

        // Ball
        let e1 = world.spawn();
        let rb1 = RigidBody::dynamic();
        let col1 = Collider::ball(1.0);
        let pos1 = PhysicsPosition::default();
        world.insert_component(e1, col1.clone()).unwrap();
        world.insert_component(e1, pos1.clone()).unwrap();
        engine.register(e1, &rb1, &pos1, &col1);

        // Box
        let e2 = world.spawn();
        let rb2 = RigidBody::fixed();
        let col2 = Collider::cuboid(2.0, 3.0, 4.0);
        let pos2 = PhysicsPosition::default();
        world.insert_component(e2, col2.clone()).unwrap();
        world.insert_component(e2, pos2.clone()).unwrap();
        engine.register(e2, &rb2, &pos2, &col2);

        world.insert_resource(engine);

        let engine = world.get_resource::<PhysicsEngine>().unwrap();
        let shapes = engine.debug_shapes(&world);
        assert_eq!(shapes.len(), 2);
    }

    #[test]
    fn collider_with_layer_mask() {
        let col = Collider::ball(1.0).with_layer(0x01).with_mask(0x02);
        assert_eq!(col.collision_layer, 0x01);
        assert_eq!(col.collision_mask, 0x02);
    }

    #[test]
    fn collider_with_mass_builder() {
        let col = Collider::ball(1.0).with_mass(5.0);
        assert_eq!(col.mass, Some(5.0));
    }

    #[test]
    fn debug_shapes_capsule() {
        let mut world = World::new();
        let mut engine = PhysicsEngine::new();

        let e = world.spawn();
        let rb = RigidBody::dynamic();
        let col = Collider::capsule(0.8, 0.3);
        let pos = PhysicsPosition::default();

        world.insert_component(e, col.clone()).unwrap();
        world.insert_component(e, pos.clone()).unwrap();
        engine.register(e, &rb, &pos, &col);
        world.insert_resource(engine);

        let engine = world.get_resource::<PhysicsEngine>().unwrap();
        let shapes = engine.debug_shapes(&world);
        assert_eq!(shapes.len(), 1);

        match &shapes[0].kind {
            DebugShapeKind::Capsule {
                half_height,
                radius,
            } => {
                assert_eq!(*half_height, 0.8);
                assert_eq!(*radius, 0.3);
            }
            _ => panic!("expected capsule"),
        }
    }

    #[test]
    fn debug_shapes_empty_engine() {
        let world = World::new();
        let engine = PhysicsEngine::new();
        let shapes = engine.debug_shapes(&world);
        assert!(shapes.is_empty());
    }

    #[test]
    fn debug_shapes_no_collider_component() {
        let mut world = World::new();
        let mut engine = PhysicsEngine::new();

        let e = world.spawn();
        let rb = RigidBody::dynamic();
        let col = Collider::ball(1.0);
        let pos = PhysicsPosition::default();

        // Register with engine but don't store Collider as ECS component
        world.insert_component(e, pos.clone()).unwrap();
        engine.register(e, &rb, &pos, &col);
        world.insert_resource(engine);

        let engine = world.get_resource::<PhysicsEngine>().unwrap();
        let shapes = engine.debug_shapes(&world);
        // No collider component → no debug shape
        assert!(shapes.is_empty());
    }

    #[test]
    fn raycast_miss() {
        let engine = PhysicsEngine::new();
        // No bodies → no hit
        let hit = engine.raycast([0.0, 0.0, 0.0], [1.0, 0.0, 0.0], 100.0);
        assert!(hit.is_none());
    }

    #[test]
    fn raycast_hit() {
        let mut engine = PhysicsEngine::new();
        let e = test_entity(1);
        engine.register(
            e,
            &RigidBody::fixed(),
            &PhysicsPosition {
                position: [10.0, 0.0, 0.0],
                rotation: 0.0,
            },
            &Collider::ball(1.0),
        );

        // Ray from origin toward +x should hit the ball at x=10
        let hit = engine.raycast([0.0, 0.0, 0.0], [1.0, 0.0, 0.0], 100.0);
        assert!(hit.is_some());
        let hit = hit.unwrap();
        assert_eq!(hit.entity, e);
        assert!(hit.distance > 0.0);
        assert!(hit.distance < 100.0);
    }

    #[test]
    fn spawn_particle_basic() {
        let mut engine = PhysicsEngine::new();
        let _handle = engine.spawn_particle(impetus::Particle::new(
            [0.0, 10.0, 0.0],
            [0.0, 0.0, 0.0],
            5.0,
        ));
        // Should not panic
    }

    #[test]
    fn physics_step_updates_velocity() {
        let mut world = World::new();
        world.insert_resource(PhysicsEngine::new());
        world.insert_resource(EventBus::new());

        let entity = world.spawn();
        world
            .insert_component(
                entity,
                PhysicsPosition {
                    position: [0.0, 10.0, 0.0],
                    rotation: 0.0,
                },
            )
            .unwrap();
        world.insert_component(entity, Velocity::default()).unwrap();

        {
            let engine = world.get_resource_mut::<PhysicsEngine>().unwrap();
            engine.register(
                entity,
                &RigidBody::dynamic(),
                &PhysicsPosition {
                    position: [0.0, 10.0, 0.0],
                    rotation: 0.0,
                },
                &Collider::ball(0.5),
            );
        }

        // Step once — gravity should give velocity
        physics_step(&mut world);

        let vel = world.get_component::<Velocity>(entity).unwrap();
        // Should have negative y velocity (falling)
        assert!(vel.linear[1] < 0.0, "body should have downward velocity");
    }

    #[test]
    fn apply_force_to_nonexistent_entity() {
        let mut engine = PhysicsEngine::new();
        let fake = test_entity(999);
        // Should not panic
        engine.apply_force(fake, impetus::Force::new(1.0, 0.0, 0.0));
        engine.apply_impulse(fake, impetus::Impulse::new(0.0, 1.0, 0.0));
    }

    #[test]
    fn unregister_nonexistent_entity() {
        let mut engine = PhysicsEngine::new();
        let fake = test_entity(999);
        engine.unregister(fake); // should not panic
        assert_eq!(engine.entity_count(), 0);
    }

    #[test]
    fn lookup_unregistered_entity() {
        let engine = PhysicsEngine::new();
        let fake = test_entity(42);
        assert!(engine.body_handle(fake).is_none());
        assert!(engine.entity_for_body(impetus::BodyHandle(999)).is_none());
    }

    /// A world with one registered entity that has position and velocity components.
    fn world_with_body(rb: &RigidBody, position: [f64; 3]) -> (World, Entity) {
        let mut world = World::new();
        let entity = world.spawn();
        let pos = PhysicsPosition {
            position,
            rotation: 0.0,
        };
        let mut engine = PhysicsEngine::new();
        engine.register(entity, rb, &pos, &Collider::ball(0.5));
        world.insert_resource(engine);
        world.insert_component(entity, pos).unwrap();
        world.insert_component(entity, Velocity::default()).unwrap();
        (world, entity)
    }

    #[test]
    fn register_twice_replaces_body() {
        let mut engine = PhysicsEngine::new();
        let e = test_entity(1);
        for _ in 0..2 {
            engine.register(
                e,
                &RigidBody::dynamic(),
                &PhysicsPosition::default(),
                &Collider::ball(1.0),
            );
        }
        assert_eq!(engine.physics.body_count(), 1);
        engine.unregister(e);
        assert_eq!(engine.physics.body_count(), 0);
    }

    #[test]
    fn despawned_entity_loses_its_body() {
        let (mut world, entity) = world_with_body(&RigidBody::fixed(), [0.0; 3]);
        world.despawn(entity).unwrap();
        physics_step(&mut world);
        let engine = world.get_resource::<PhysicsEngine>().unwrap();
        assert_eq!(engine.physics.body_count(), 0);
        assert_eq!(engine.entity_count(), 0);
    }

    #[test]
    fn velocity_component_moves_body() {
        let (mut world, entity) = world_with_body(&RigidBody::dynamic(), [0.0; 3]);
        world.get_component_mut::<Velocity>(entity).unwrap().linear = [6.0, 0.0, 0.0];
        for _ in 0..30 {
            physics_step(&mut world);
        }
        let x = world
            .get_component::<PhysicsPosition>(entity)
            .unwrap()
            .position[0];
        assert!(x > 1.0, "body did not move: x = {x}");
    }

    #[test]
    fn position_component_moves_kinematic_body() {
        let (mut world, entity) = world_with_body(&RigidBody::kinematic(), [0.0; 3]);
        physics_step(&mut world);
        world
            .get_component_mut::<PhysicsPosition>(entity)
            .unwrap()
            .position = [7.0, 3.0, 0.0];
        physics_step(&mut world);
        let pos = world.get_component::<PhysicsPosition>(entity).unwrap();
        assert_eq!(pos.position, [7.0, 3.0, 0.0]);

        let engine = world.get_resource::<PhysicsEngine>().unwrap();
        let hit = engine
            .raycast([0.0, 3.0, 0.0], [1.0, 0.0, 0.0], 100.0)
            .unwrap();
        assert_eq!(hit.entity, entity);
    }

    #[test]
    fn non_finite_component_does_not_reach_engine() {
        let (mut world, entity) = world_with_body(&RigidBody::dynamic(), [0.0, 5.0, 0.0]);
        world
            .get_component_mut::<PhysicsPosition>(entity)
            .unwrap()
            .position[0] = f64::NAN;
        physics_step(&mut world);
        let pos = world.get_component::<PhysicsPosition>(entity).unwrap();
        assert!(pos.position.iter().all(|v| v.is_finite()));
    }

    #[test]
    fn debug_shape_includes_collider_offset() {
        let mut world = World::new();
        let mut engine = PhysicsEngine::new();
        let e = world.spawn();
        let col = Collider::ball(1.0).with_offset([1.0, 0.0, 0.0]);
        let pos = PhysicsPosition {
            position: [5.0, 0.0, 0.0],
            rotation: std::f64::consts::FRAC_PI_2,
        };
        world.insert_component(e, col.clone()).unwrap();
        world.insert_component(e, pos.clone()).unwrap();
        engine.register(e, &RigidBody::fixed(), &pos, &col);

        let shape = &engine.debug_shapes(&world)[0];
        assert!((shape.position[0] - 5.0).abs() < 1e-9);
        assert!((shape.position[1] - 1.0).abs() < 1e-9);
    }

    #[test]
    fn static_body_does_not_fall() {
        let mut world = World::new();
        world.insert_resource(PhysicsEngine::new());
        world.insert_resource(EventBus::new());

        let entity = world.spawn();
        let pos = PhysicsPosition {
            position: [0.0, 5.0, 0.0],
            rotation: 0.0,
        };
        world.insert_component(entity, pos.clone()).unwrap();
        world.insert_component(entity, Velocity::default()).unwrap();

        {
            let engine = world.get_resource_mut::<PhysicsEngine>().unwrap();
            engine.register(entity, &RigidBody::fixed(), &pos, &Collider::ball(1.0));
        }

        for _ in 0..60 {
            physics_step(&mut world);
        }

        let final_pos = world.get_component::<PhysicsPosition>(entity).unwrap();
        assert!(
            (final_pos.position[1] - 5.0).abs() < 0.001,
            "static body should not move"
        );
    }

    #[test]
    fn physics_step_no_engine_resource() {
        let mut world = World::new();
        // No PhysicsEngine resource — should not panic
        physics_step(&mut world);
    }

    #[test]
    fn register_multiple_body_types() {
        let mut engine = PhysicsEngine::new();

        let e1 = test_entity(1);
        engine.register(
            e1,
            &RigidBody::dynamic(),
            &PhysicsPosition::default(),
            &Collider::ball(1.0),
        );
        let e2 = test_entity(2);
        engine.register(
            e2,
            &RigidBody::fixed(),
            &PhysicsPosition::default(),
            &Collider::cuboid(1.0, 1.0, 1.0),
        );
        let e3 = test_entity(3);
        engine.register(
            e3,
            &RigidBody::kinematic(),
            &PhysicsPosition::default(),
            &Collider::capsule(0.5, 0.25),
        );

        assert_eq!(engine.entity_count(), 3);
        assert_eq!(engine.physics.body_count(), 3);
    }

    // -- 3D-specific tests --

    #[test]
    fn collider_segment() {
        let col = Collider::segment([0.0, 0.0, 0.0], [10.0, 5.0, 0.0]);
        match &col.shape {
            impetus::ColliderShape::Segment { a, b } => {
                assert_eq!(*a, [0.0, 0.0, 0.0]);
                assert_eq!(*b, [10.0, 5.0, 0.0]);
            }
            _ => panic!("expected segment"),
        }
    }

    #[test]
    fn collider_convex_hull() {
        let points = vec![[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.5, 1.0, 0.0]];
        let col = Collider::convex_hull(points.clone());
        match &col.shape {
            impetus::ColliderShape::ConvexHull { points: pts } => {
                assert_eq!(pts.len(), 3);
            }
            _ => panic!("expected convex hull"),
        }
    }

    #[test]
    #[cfg(feature = "physics-3d")]
    fn register_entity_3d_position() {
        let mut engine = PhysicsEngine::new();
        let e = test_entity(1);
        engine.register(
            e,
            &RigidBody::dynamic(),
            &PhysicsPosition {
                position: [5.0, 10.0, 15.0],
                rotation: 0.0,
            },
            &Collider::ball(1.0),
        );

        let state = engine
            .physics
            .get_body_state(engine.body_handle(e).unwrap())
            .unwrap();
        assert_eq!(state.position[0], 5.0);
        assert_eq!(state.position[1], 10.0);
        assert_eq!(state.position[2], 15.0);
    }

    #[test]
    #[cfg(feature = "physics-3d")]
    fn physics_step_3d_gravity() {
        let mut world = World::new();
        world.insert_resource(PhysicsEngine::new());
        world.insert_resource(EventBus::new());

        let entity = world.spawn();
        let pos = PhysicsPosition {
            position: [5.0, 20.0, -3.0],
            rotation: 0.0,
        };
        world.insert_component(entity, pos.clone()).unwrap();
        world.insert_component(entity, Velocity::default()).unwrap();

        {
            let engine = world.get_resource_mut::<PhysicsEngine>().unwrap();
            engine.register(entity, &RigidBody::dynamic(), &pos, &Collider::ball(0.5));
        }

        for _ in 0..60 {
            physics_step(&mut world);
        }

        let final_pos = world.get_component::<PhysicsPosition>(entity).unwrap();
        // Y should have fallen, X and Z should be unchanged
        assert!(final_pos.position[1] < 20.0, "should fall under gravity");
        assert!((final_pos.position[0] - 5.0).abs() < 0.01, "X unchanged");
        assert!((final_pos.position[2] - (-3.0)).abs() < 0.01, "Z unchanged");
    }

    #[test]
    fn debug_shapes_segment() {
        let mut world = World::new();
        let mut engine = PhysicsEngine::new();

        let e = world.spawn();
        let rb = RigidBody::fixed();
        let col = Collider::segment([0.0, 0.0, 0.0], [10.0, 0.0, 0.0]);
        let pos = PhysicsPosition::default();

        world.insert_component(e, col.clone()).unwrap();
        world.insert_component(e, pos.clone()).unwrap();
        engine.register(e, &rb, &pos, &col);
        world.insert_resource(engine);

        let engine = world.get_resource::<PhysicsEngine>().unwrap();
        let shapes = engine.debug_shapes(&world);
        assert_eq!(shapes.len(), 1);

        match &shapes[0].kind {
            DebugShapeKind::Segment { a, b } => {
                assert_eq!(*a, [0.0, 0.0, 0.0]);
                assert_eq!(*b, [10.0, 0.0, 0.0]);
            }
            _ => panic!("expected segment debug shape"),
        }
    }

    /// Spawn an entity with a registered body and all physics components.
    fn spawn_body(
        world: &mut World,
        body: &RigidBody,
        position: [f64; 3],
        collider: &Collider,
    ) -> Entity {
        let entity = world.spawn();
        let position = PhysicsPosition {
            position,
            rotation: 0.0,
        };
        let engine = world.get_resource_mut::<PhysicsEngine>().unwrap();
        engine.register(entity, body, &position, collider);
        world.insert_component(entity, position).unwrap();
        world.insert_component(entity, Velocity::default()).unwrap();
        entity
    }

    fn physics_world() -> World {
        let mut world = World::new();
        world.insert_resource(PhysicsEngine::new());
        world.insert_resource(EventBus::new());
        world
    }

    fn height(world: &World, entity: Entity) -> f64 {
        world
            .get_component::<PhysicsPosition>(entity)
            .unwrap()
            .position[1]
    }

    #[test]
    fn moving_a_body_keeps_impulses() {
        let mut world = physics_world();
        let ball = Collider::ball(0.5).with_mass(1.0);
        let e = spawn_body(&mut world, &RigidBody::dynamic(), [0.0; 3], &ball);
        physics_step(&mut world);
        world
            .get_component_mut::<PhysicsPosition>(e)
            .unwrap()
            .position[0] = 5.0;
        world
            .get_resource_mut::<PhysicsEngine>()
            .unwrap()
            .apply_impulse(e, impetus::Impulse::new(0.0, 100.0, 0.0));
        // The horizontal speed is the player's input, the jump stays.
        world.get_component_mut::<Velocity>(e).unwrap().linear[0] = 3.0;
        physics_step(&mut world);
        let velocity = world.get_component::<Velocity>(e).unwrap();
        assert!(velocity.linear[1] > 1.0, "{velocity:?}");
        assert!((velocity.linear[0] - 3.0).abs() < 0.1, "{velocity:?}");
        let x = world.get_component::<PhysicsPosition>(e).unwrap().position[0];
        assert!((x - 5.0).abs() < 0.1, "{x}");
    }

    #[test]
    fn added_components_are_filled_in() {
        let mut world = physics_world();
        let ball = Collider::ball(0.5);
        let e = spawn_body(&mut world, &RigidBody::dynamic(), [3.0, 9.0, 0.0], &ball);
        world.remove_component::<PhysicsPosition>(e);
        world.remove_component::<Velocity>(e);
        for _ in 0..10 {
            physics_step(&mut world);
        }
        world.insert_component(e, Velocity::default()).unwrap();
        world
            .insert_component(e, PhysicsPosition::default())
            .unwrap();
        physics_step(&mut world);
        assert!(world.get_component::<Velocity>(e).unwrap().linear[1] < -0.5);
        let position = world.get_component_mut::<PhysicsPosition>(e).unwrap();
        assert_eq!(position.position[0], 3.0);

        // From now on, changes count.
        position.position[0] = 4.0;
        physics_step(&mut world);
        let position = world.get_component::<PhysicsPosition>(e).unwrap();
        assert_eq!(position.position[0], 4.0);
    }

    /// A crate at rest on a kinematic platform.
    fn crate_on_platform() -> (World, Entity, Entity) {
        let mut world = physics_world();
        let slab = Collider::cuboid(5.0, 0.5, 5.0);
        let platform = spawn_body(&mut world, &RigidBody::kinematic(), [0.0; 3], &slab);
        let cube = Collider::cuboid(0.5, 0.5, 0.5).with_mass(1.0);
        let above = [0.0, 1.0, 0.0];
        let load = spawn_body(&mut world, &RigidBody::dynamic(), above, &cube);
        let asleep = |world: &World| {
            let engine = world.get_resource::<PhysicsEngine>().unwrap();
            let handle = engine.body_handle(load).unwrap();
            engine.physics.get_body_state(handle).unwrap().is_sleeping
        };
        for _ in 0..2000 {
            physics_step(&mut world);
            if asleep(&world) {
                break;
            }
        }
        assert!(asleep(&world), "the crate did not come to rest");
        assert!((height(&world, load) - 1.0).abs() < 0.1);
        world.get_resource_mut::<EventBus>().unwrap().clear();
        (world, platform, load)
    }

    #[test]
    fn sleeping_body_falls_when_platform_leaves() {
        let (mut world, platform, load) = crate_on_platform();
        world
            .get_component_mut::<PhysicsPosition>(platform)
            .unwrap()
            .position[1] = -50.0;
        for _ in 0..60 {
            physics_step(&mut world);
        }
        assert!(height(&world, load) < 0.0, "{}", height(&world, load));
    }

    #[test]
    fn despawned_platform_ends_contact_and_drops_load() {
        let (mut world, platform, load) = crate_on_platform();
        world.despawn(platform).unwrap();
        for _ in 0..60 {
            physics_step(&mut world);
        }
        assert!(height(&world, load) < 0.0, "{}", height(&world, load));
        let events = world
            .get_resource_mut::<EventBus>()
            .unwrap()
            .drain::<PhysicsCollisionEvent>();
        let stopped = |event: &&PhysicsCollisionEvent| match event {
            PhysicsCollisionEvent::Stopped { entity_a, entity_b } => {
                [*entity_a, *entity_b] == [platform, load]
            }
            _ => false,
        };
        assert_eq!(events.iter().filter(stopped).count(), 1, "{events:?}");
    }

    #[cfg(not(feature = "physics-3d"))]
    #[test]
    fn layer_in_unused_dimension_does_not_wake() {
        let (mut world, _, load) = crate_on_platform();
        world
            .get_component_mut::<PhysicsPosition>(load)
            .unwrap()
            .position[2] = 4.0;
        physics_step(&mut world);
        let engine = world.get_resource::<PhysicsEngine>().unwrap();
        let handle = engine.body_handle(load).unwrap();
        assert!(engine.physics.get_body_state(handle).unwrap().is_sleeping);
    }

    #[test]
    fn moving_platform_pushes_sleeping_body() {
        let mut world = physics_world();
        let slab = Collider::cuboid(50.0, 0.5, 5.0);
        spawn_body(&mut world, &RigidBody::fixed(), [0.0; 3], &slab);
        let cube = Collider::cuboid(0.5, 0.5, 0.5).with_mass(1.0);
        let load = spawn_body(&mut world, &RigidBody::dynamic(), [0.0, 1.0, 0.0], &cube);
        let start = [-3.0, 1.1, 0.0];
        let pusher = spawn_body(&mut world, &RigidBody::kinematic(), start, &cube);
        let asleep = |world: &World| {
            let engine = world.get_resource::<PhysicsEngine>().unwrap();
            let handle = engine.body_handle(load).unwrap();
            engine.physics.get_body_state(handle).unwrap().is_sleeping
        };
        for _ in 0..2000 {
            physics_step(&mut world);
            if asleep(&world) {
                break;
            }
        }
        assert!(asleep(&world), "the crate did not come to rest");
        // Set once, long before the two meet.
        world.get_component_mut::<Velocity>(pusher).unwrap().linear[0] = 2.0;
        for _ in 0..180 {
            physics_step(&mut world);
        }
        let x = |e| world.get_component::<PhysicsPosition>(e).unwrap().position[0];
        assert!(x(pusher) > 1.0, "{}", x(pusher));
        assert!(x(load) > x(pusher), "{} {}", x(load), x(pusher));
    }

    #[test]
    fn contacts_end_once() {
        let mut world = physics_world();
        // Four sub-steps: a ball can hit the wall and leave it within one step.
        let config = impetus::WorldConfig {
            gravity: [0.0; 3],
            sub_steps: 4,
            ..Default::default()
        };
        world.insert_resource(PhysicsEngine::with_config(config));
        let slab = Collider::cuboid(0.5, 50.0, 50.0);
        let wall = spawn_body(&mut world, &RigidBody::fixed(), [0.0; 3], &slab);
        let mut ball = Collider::ball(0.5).with_mass(1.0);
        ball.material.restitution = 1.0;
        let (mut started, mut stopped) = (0, 0);
        for i in 0..40 {
            let from = [3.0 + 0.05 * f64::from(i), 0.0, 0.0];
            let e = spawn_body(&mut world, &RigidBody::dynamic(), from, &ball);
            world.get_component_mut::<Velocity>(e).unwrap().linear[0] = -60.0;
            let mut hit = false;
            for _ in 0..30 {
                physics_step(&mut world);
                let bus = world.get_resource_mut::<EventBus>().unwrap();
                for event in bus.drain::<PhysicsCollisionEvent>() {
                    match event {
                        PhysicsCollisionEvent::Started { .. } => {
                            started += 1;
                            hit = true;
                        }
                        PhysicsCollisionEvent::Stopped { .. } => stopped += 1,
                    }
                }
                if hit && world.is_alive(e) {
                    world.despawn(e).unwrap();
                }
            }
            assert!(hit, "ball {i} missed the wall");
        }
        assert!(world.is_alive(wall));
        assert_eq!(started, stopped);
    }

    #[test]
    fn removing_both_partners_ends_contact_once() {
        let (mut world, platform, load) = crate_on_platform();
        world.despawn(platform).unwrap();
        world.despawn(load).unwrap();
        physics_step(&mut world);
        let events = world
            .get_resource_mut::<EventBus>()
            .unwrap()
            .drain::<PhysicsCollisionEvent>();
        assert_eq!(events.len(), 1, "{events:?}");
        assert!(matches!(events[0], PhysicsCollisionEvent::Stopped { .. }));
    }
}
