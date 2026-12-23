//! ECS world, generational entity allocator, game clock, event bus
//!
//! Provides the fundamental building blocks for the Kiran game engine:
//! - Entity allocation with generational indices
//! - Component storage (type-erased, per-entity)
//! - Singleton resources
//! - Typed event bus
//! - Game clock with fixed timestep support

use std::any::{Any, TypeId};
use std::collections::HashMap;

use thiserror::Error;

// ---------------------------------------------------------------------------
// Errors
// ---------------------------------------------------------------------------

/// Errors produced by kiran.
#[derive(Debug, Error)]
#[non_exhaustive]
pub enum KiranError {
    /// Entity does not exist in the world.
    #[error("entity {0:?} does not exist")]
    EntityNotFound(Entity),

    /// Component not found on the entity.
    #[error("component not found for entity {0:?}")]
    ComponentNotFound(Entity),

    /// Singleton resource not found.
    #[error("resource of type `{0}` not found")]
    ResourceNotFound(&'static str),

    /// Entity was already despawned (stale handle).
    #[error("entity {0:?} has already been despawned")]
    EntityDespawned(Entity),

    /// Scene-related error.
    #[error("scene error: {0}")]
    Scene(String),

    /// Rendering error.
    #[error("render error: {0}")]
    Render(String),

    /// Catch-all for other errors.
    #[error(transparent)]
    Other(#[from] anyhow::Error),
}

/// Convenience alias for `std::result::Result<T, KiranError>`.
pub type Result<T> = std::result::Result<T, KiranError>;

// ---------------------------------------------------------------------------
// Entity
// ---------------------------------------------------------------------------

/// A handle to an entity in the ECS world.
///
/// Upper 32 bits = generation, lower 32 bits = index.
#[derive(Clone, Copy, PartialEq, Eq, Hash)]
pub struct Entity(u64);

impl Entity {
    /// Create an entity from an index and generation.
    #[inline]
    pub fn new(index: u32, generation: u32) -> Self {
        Self((generation as u64) << 32 | index as u64)
    }

    /// Index portion (lower 32 bits).
    #[inline]
    pub fn index(self) -> u32 {
        self.0 as u32
    }

    /// Generation portion (upper 32 bits).
    #[inline]
    pub fn generation(self) -> u32 {
        (self.0 >> 32) as u32
    }

    /// Raw u64 id.
    #[inline]
    pub fn id(self) -> u64 {
        self.0
    }

    /// Reconstruct an entity from a raw u64 id.
    #[inline]
    pub fn from_id(id: u64) -> Self {
        Self(id)
    }
}

impl std::fmt::Debug for Entity {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "Entity({}v{})", self.index(), self.generation())
    }
}

impl std::fmt::Display for Entity {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "{}v{}", self.index(), self.generation())
    }
}

// ---------------------------------------------------------------------------
// EntityAllocator
// ---------------------------------------------------------------------------

/// Allocates and recycles entity indices with generational safety.
#[derive(Debug, Default)]
pub struct EntityAllocator {
    /// Next fresh index (used when free list is empty).
    next_index: u32,
    /// Generation per index slot.
    generations: Vec<u32>,
    /// Recycled indices available for reuse.
    free_list: Vec<u32>,
    /// Tracks which entities are alive.
    alive: Vec<bool>,
    /// Cached count of alive entities (avoids O(n) scan).
    alive_count: usize,
}

impl EntityAllocator {
    /// Allocate a new entity.
    pub fn spawn(&mut self) -> Entity {
        self.alive_count += 1;
        if let Some(index) = self.free_list.pop() {
            self.alive[index as usize] = true;
            Entity::new(index, self.generations[index as usize])
        } else {
            let index = self.next_index;
            self.next_index += 1;
            self.generations.push(0);
            self.alive.push(true);
            Entity::new(index, 0)
        }
    }

    /// Despawn an entity, bumping its generation for reuse.
    pub fn despawn(&mut self, entity: Entity) -> Result<()> {
        let idx = entity.index() as usize;
        if idx >= self.alive.len() || !self.alive[idx] {
            return Err(KiranError::EntityNotFound(entity));
        }
        if self.generations[idx] != entity.generation() {
            return Err(KiranError::EntityDespawned(entity));
        }
        self.alive[idx] = false;
        self.alive_count -= 1;
        // A slot whose generations are used up is retired: reusing it would make
        // the oldest stale handles valid again.
        if let Some(next) = self.generations[idx].checked_add(1) {
            self.generations[idx] = next;
            self.free_list.push(entity.index());
        }
        Ok(())
    }

    /// Check whether an entity handle is still alive.
    #[must_use]
    #[inline]
    pub fn is_alive(&self, entity: Entity) -> bool {
        let idx = entity.index() as usize;
        idx < self.alive.len() && self.alive[idx] && self.generations[idx] == entity.generation()
    }

    /// Number of currently alive entities (O(1)).
    #[must_use]
    #[inline]
    pub fn alive_count(&self) -> usize {
        self.alive_count
    }

    /// The live entity in slot `idx`, if there is one.
    #[inline]
    fn live_entity(&self, idx: usize) -> Option<Entity> {
        if *self.alive.get(idx)? {
            Some(Entity::new(idx as u32, self.generations[idx]))
        } else {
            None
        }
    }
}

// ---------------------------------------------------------------------------
// World
// ---------------------------------------------------------------------------

/// Dense component storage indexed by entity index (O(1) access).
type ComponentVec = Vec<Option<Box<dyn Any + Send + Sync>>>;

/// A resource entry: value + change tracking.
struct ResourceEntry {
    value: Box<dyn Any + Send + Sync>,
    /// Whether the resource was inserted or mutably borrowed since the last
    /// `clear_resource_changed`.
    changed: bool,
}

/// The central ECS container — entities, components, and resources.
pub struct World {
    allocator: EntityAllocator,
    /// component storage: TypeId -> vec indexed by entity index
    components: HashMap<TypeId, ComponentVec>,
    /// singleton resources with integrated change tracking (single HashMap lookup)
    resources: HashMap<TypeId, ResourceEntry>,
    /// Global change tick (incremented via `increment_tick()`).
    tick: u64,
}

impl Default for World {
    fn default() -> Self {
        Self::new()
    }
}

impl World {
    /// Create an empty world.
    ///
    /// # Examples
    ///
    /// ```
    /// use kiran::World;
    ///
    /// let mut world = World::new();
    /// let entity = world.spawn();
    /// world.insert_component(entity, 42_u32).unwrap();
    /// assert_eq!(world.entity_count(), 1);
    /// let results = world.query::<u32>();
    /// assert_eq!(results.len(), 1);
    /// ```
    pub fn new() -> Self {
        Self {
            allocator: EntityAllocator::default(),
            components: HashMap::new(),
            resources: HashMap::new(),
            tick: 0,
        }
    }

    /// Spawn a new entity.
    pub fn spawn(&mut self) -> Entity {
        self.allocator.spawn()
    }

    /// Despawn an entity and remove all its components.
    pub fn despawn(&mut self, entity: Entity) -> Result<()> {
        self.allocator.despawn(entity)?;
        let idx = entity.index() as usize;
        for storage in self.components.values_mut() {
            if idx < storage.len() {
                storage[idx] = None;
            }
        }
        Ok(())
    }

    /// Check if an entity is alive.
    #[must_use]
    #[inline]
    pub fn is_alive(&self, entity: Entity) -> bool {
        self.allocator.is_alive(entity)
    }

    /// Insert a component on an entity.
    pub fn insert_component<T: 'static + Send + Sync>(
        &mut self,
        entity: Entity,
        component: T,
    ) -> Result<()> {
        if !self.allocator.is_alive(entity) {
            return Err(KiranError::EntityNotFound(entity));
        }
        self.set_slot(entity, TypeId::of::<T>(), Box::new(component));
        Ok(())
    }

    /// Store a boxed component. The caller has checked that `entity` is alive.
    fn set_slot(&mut self, entity: Entity, tid: TypeId, value: Box<dyn Any + Send + Sync>) {
        let idx = entity.index() as usize;
        let storage = self.components.entry(tid).or_default();
        if idx >= storage.len() {
            storage.resize_with(idx + 1, || None);
        }
        storage[idx] = Some(value);
    }

    /// Check if an entity has a component of the given type.
    ///
    /// Always `false` for a despawned entity, also when its slot was reused.
    #[must_use]
    #[inline]
    pub fn has_component<T: 'static + Send + Sync>(&self, entity: Entity) -> bool {
        let idx = entity.index() as usize;
        self.allocator.is_alive(entity)
            && self
                .components
                .get(&TypeId::of::<T>())
                .is_some_and(|storage| storage.get(idx).is_some_and(|slot| slot.is_some()))
    }

    /// Get a reference to an entity's component.
    ///
    /// Always `None` for a despawned entity, also when its slot was reused.
    #[must_use]
    #[inline]
    pub fn get_component<T: 'static + Send + Sync>(&self, entity: Entity) -> Option<&T> {
        if !self.allocator.is_alive(entity) {
            return None;
        }
        let idx = entity.index() as usize;
        self.components
            .get(&TypeId::of::<T>())?
            .get(idx)?
            .as_ref()?
            .downcast_ref::<T>()
    }

    /// Get a mutable reference to an entity's component.
    ///
    /// Always `None` for a despawned entity, also when its slot was reused.
    #[must_use]
    #[inline]
    pub fn get_component_mut<T: 'static + Send + Sync>(
        &mut self,
        entity: Entity,
    ) -> Option<&mut T> {
        if !self.allocator.is_alive(entity) {
            return None;
        }
        let idx = entity.index() as usize;
        self.components
            .get_mut(&TypeId::of::<T>())?
            .get_mut(idx)?
            .as_mut()?
            .downcast_mut::<T>()
    }

    /// Remove a component from an entity, returning it if it existed.
    ///
    /// Does nothing for a despawned entity, also when its slot was reused.
    pub fn remove_component<T: 'static + Send + Sync>(&mut self, entity: Entity) -> Option<T> {
        if !self.allocator.is_alive(entity) {
            return None;
        }
        let idx = entity.index() as usize;
        let storage = self.components.get_mut(&TypeId::of::<T>())?;
        let boxed = storage.get_mut(idx)?.take()?;
        boxed.downcast::<T>().ok().map(|b| *b)
    }

    /// Insert a singleton resource.
    pub fn insert_resource<T: 'static + Send + Sync>(&mut self, resource: T) {
        self.resources.insert(
            TypeId::of::<T>(),
            ResourceEntry {
                value: Box::new(resource),
                changed: true,
            },
        );
    }

    /// Get a reference to a singleton resource.
    pub fn get_resource<T: 'static + Send + Sync>(&self) -> Option<&T> {
        self.resources
            .get(&TypeId::of::<T>())?
            .value
            .downcast_ref::<T>()
    }

    /// Get a mutable reference to a singleton resource.
    /// Marks the resource as changed.
    pub fn get_resource_mut<T: 'static + Send + Sync>(&mut self) -> Option<&mut T> {
        let entry = self.resources.get_mut(&TypeId::of::<T>())?;
        entry.changed = true;
        entry.value.downcast_mut::<T>()
    }

    /// Check if a resource has changed since the last call to `clear_resource_changed`.
    ///
    /// A change counts from the moment it is made, also within the same tick.
    #[must_use]
    pub fn is_resource_changed<T: 'static + Send + Sync>(&self) -> bool {
        self.resources
            .get(&TypeId::of::<T>())
            .is_some_and(|entry| entry.changed)
    }

    /// Mark a resource as "seen" — future `is_resource_changed` returns false until modified again.
    pub fn clear_resource_changed<T: 'static + Send + Sync>(&mut self) {
        if let Some(entry) = self.resources.get_mut(&TypeId::of::<T>()) {
            entry.changed = false;
        }
    }

    /// Increment the global change tick. Call once per frame.
    pub fn increment_tick(&mut self) {
        self.tick += 1;
    }

    /// Current global tick.
    #[must_use]
    #[inline]
    pub fn tick(&self) -> u64 {
        self.tick
    }

    /// Number of alive entities.
    #[must_use]
    #[inline]
    pub fn entity_count(&self) -> usize {
        self.allocator.alive_count()
    }

    // -----------------------------------------------------------------------
    // Queries — iterate entities by component set
    // -----------------------------------------------------------------------

    /// Iterate all entities with component `A`.
    /// Returns `(Entity, &A)` for each matching entity.
    pub fn query<A: 'static + Send + Sync>(&self) -> Vec<(Entity, &A)> {
        let tid = TypeId::of::<A>();
        let Some(storage) = self.components.get(&tid) else {
            return Vec::new();
        };
        let mut results = Vec::new();
        for (idx, slot) in storage.iter().enumerate() {
            if let Some(boxed) = slot
                && let Some(component) = boxed.downcast_ref::<A>()
                && let Some(entity) = self.allocator.live_entity(idx)
            {
                results.push((entity, component));
            }
        }
        results
    }

    /// Iterate all entities with components `A` and `B`.
    pub fn query2<A: 'static + Send + Sync, B: 'static + Send + Sync>(
        &self,
    ) -> Vec<(Entity, &A, &B)> {
        let tid_a = TypeId::of::<A>();
        let tid_b = TypeId::of::<B>();
        let (Some(storage_a), Some(storage_b)) =
            (self.components.get(&tid_a), self.components.get(&tid_b))
        else {
            return Vec::new();
        };
        let mut results = Vec::new();
        for (idx, (slot_a, slot_b)) in storage_a.iter().zip(storage_b).enumerate() {
            if let (Some(box_a), Some(box_b)) = (slot_a, slot_b)
                && let (Some(a), Some(b)) = (box_a.downcast_ref::<A>(), box_b.downcast_ref::<B>())
                && let Some(entity) = self.allocator.live_entity(idx)
            {
                results.push((entity, a, b));
            }
        }
        results
    }

    /// Iterate all entities with components `A`, `B`, and `C`.
    pub fn query3<A: 'static + Send + Sync, B: 'static + Send + Sync, C: 'static + Send + Sync>(
        &self,
    ) -> Vec<(Entity, &A, &B, &C)> {
        let tid_a = TypeId::of::<A>();
        let tid_b = TypeId::of::<B>();
        let tid_c = TypeId::of::<C>();
        let (Some(sa), Some(sb), Some(sc)) = (
            self.components.get(&tid_a),
            self.components.get(&tid_b),
            self.components.get(&tid_c),
        ) else {
            return Vec::new();
        };
        let mut results = Vec::new();
        for (idx, ((slot_a, slot_b), slot_c)) in sa.iter().zip(sb).zip(sc).enumerate() {
            if let (Some(ba), Some(bb), Some(bc)) = (slot_a, slot_b, slot_c)
                && let (Some(a), Some(b), Some(c)) = (
                    ba.downcast_ref::<A>(),
                    bb.downcast_ref::<B>(),
                    bc.downcast_ref::<C>(),
                )
                && let Some(entity) = self.allocator.live_entity(idx)
            {
                results.push((entity, a, b, c));
            }
        }
        results
    }
}

// ---------------------------------------------------------------------------
// Entity Commands — deferred mutations
// ---------------------------------------------------------------------------

type InitFn = Box<dyn FnOnce(&mut World, Entity)>;

/// A deferred command to apply to the world between system stages.
enum Command {
    Spawn(Vec<InitFn>),
    Despawn(Entity),
    InsertComponent(Entity, TypeId, Box<dyn Any + Send + Sync>),
    RemoveComponent(Entity, TypeId),
}

/// Deferred command buffer — collect spawn/despawn/insert during systems,
/// apply between stages without requiring `&mut World`.
#[derive(Default)]
pub struct Commands {
    queue: Vec<Command>,
}

impl Commands {
    /// Create an empty command buffer.
    pub fn new() -> Self {
        Self::default()
    }

    /// Queue an entity spawn. Returns a placeholder entity ID.
    /// Components can be added via the returned builder.
    pub fn spawn(&mut self) -> CommandEntityBuilder<'_> {
        let idx = self.queue.len();
        self.queue.push(Command::Spawn(Vec::new()));
        CommandEntityBuilder {
            commands: self,
            spawn_idx: idx,
        }
    }

    /// Queue an entity despawn.
    pub fn despawn(&mut self, entity: Entity) {
        self.queue.push(Command::Despawn(entity));
    }

    /// Queue inserting a component on an entity.
    ///
    /// Skipped if the entity is no longer alive when the buffer is applied.
    pub fn insert<T: 'static + Send + Sync>(&mut self, entity: Entity, component: T) {
        self.queue.push(Command::InsertComponent(
            entity,
            TypeId::of::<T>(),
            Box::new(component),
        ));
    }

    /// Queue removing a component from an entity.
    ///
    /// Skipped if the entity is no longer alive when the buffer is applied.
    pub fn remove<T: 'static + Send + Sync>(&mut self, entity: Entity) {
        self.queue
            .push(Command::RemoveComponent(entity, TypeId::of::<T>()));
    }

    /// Number of pending commands.
    pub fn len(&self) -> usize {
        self.queue.len()
    }

    /// Whether the command buffer is empty.
    pub fn is_empty(&self) -> bool {
        self.queue.is_empty()
    }

    /// Apply all queued commands to the world, consuming the buffer.
    pub fn apply(self, world: &mut World) {
        for cmd in self.queue {
            match cmd {
                Command::Spawn(init_fns) => {
                    let entity = world.spawn();
                    for f in init_fns {
                        f(world, entity);
                    }
                }
                Command::Despawn(entity) => {
                    if world.despawn(entity).is_err() {
                        tracing::debug!(%entity, "skipped queued despawn: entity is not alive");
                    }
                }
                // The slot of a dead entity may belong to another entity by now.
                Command::InsertComponent(entity, tid, boxed) => {
                    if world.is_alive(entity) {
                        world.set_slot(entity, tid, boxed);
                    } else {
                        tracing::debug!(%entity, "skipped queued insert: entity is not alive");
                    }
                }
                Command::RemoveComponent(entity, tid) => {
                    if world.is_alive(entity)
                        && let Some(storage) = world.components.get_mut(&tid)
                        && let Some(slot) = storage.get_mut(entity.index() as usize)
                    {
                        *slot = None;
                    }
                }
            }
        }
    }
}

/// Builder for adding components to a spawned entity command.
pub struct CommandEntityBuilder<'a> {
    commands: &'a mut Commands,
    spawn_idx: usize,
}

impl<'a> CommandEntityBuilder<'a> {
    /// Add a component to the entity being spawned.
    pub fn with<T: 'static + Send + Sync>(self, component: T) -> Self {
        if let Command::Spawn(ref mut init_fns) = self.commands.queue[self.spawn_idx] {
            init_fns.push(Box::new(move |world: &mut World, entity: Entity| {
                let _ = world.insert_component(entity, component);
            }));
        }
        self
    }
}

// ---------------------------------------------------------------------------
// Component change detection
// ---------------------------------------------------------------------------

/// Tracks per-component change ticks for change detection.
///
/// Store as a resource. The [`World`] does not fill it in: code that modifies a
/// component has to call [`mark_changed`](Self::mark_changed) or
/// [`mark_added`](Self::mark_added), and [`clear_entity`](Self::clear_entity)
/// when it despawns an entity.
#[derive(Default)]
pub struct ChangeTracker {
    /// (TypeId, entity index) → entity, tick when last modified. An entity replaces
    /// an earlier one in the same slot, so this does not grow without limit.
    changed: HashMap<(TypeId, u32), (Entity, u64)>,
    /// (TypeId, entity index) → entity, tick when first added
    added: HashMap<(TypeId, u32), (Entity, u64)>,
}

impl ChangeTracker {
    /// Create an empty change tracker.
    pub fn new() -> Self {
        Self::default()
    }

    /// Mark a component as changed at the given tick.
    pub fn mark_changed<T: 'static>(&mut self, entity: Entity, tick: u64) {
        self.changed
            .insert((TypeId::of::<T>(), entity.index()), (entity, tick));
    }

    /// Mark a component as added at the given tick.
    pub fn mark_added<T: 'static>(&mut self, entity: Entity, tick: u64) {
        self.added
            .insert((TypeId::of::<T>(), entity.index()), (entity, tick));
    }

    /// Check if a component was changed since `since_tick`.
    pub fn is_changed<T: 'static>(&self, entity: Entity, since_tick: u64) -> bool {
        self.changed
            .get(&(TypeId::of::<T>(), entity.index()))
            .is_some_and(|&(e, tick)| e == entity && tick > since_tick)
    }

    /// Check if a component was added since `since_tick`.
    pub fn is_added<T: 'static>(&self, entity: Entity, since_tick: u64) -> bool {
        self.added
            .get(&(TypeId::of::<T>(), entity.index()))
            .is_some_and(|&(e, tick)| e == entity && tick > since_tick)
    }

    /// Clear tracking for a despawned entity.
    pub fn clear_entity(&mut self, entity: Entity) {
        self.changed.retain(|_, (e, _)| *e != entity);
        self.added.retain(|_, (e, _)| *e != entity);
    }
}

// ---------------------------------------------------------------------------
// System trait + scheduler
// ---------------------------------------------------------------------------

/// Pipeline stage for ordering systems.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, PartialOrd, Ord)]
#[non_exhaustive]
pub enum SystemStage {
    /// Read input events, update InputState.
    Input = 0,
    /// Fixed-timestep physics simulation.
    Physics = 1,
    /// Gameplay logic (AI, scripting, game rules).
    GameLogic = 2,
    /// Submit draw commands, update cameras.
    Render = 3,
}

/// A system that operates on the world each frame.
pub trait System: Send {
    /// Run this system against the world.
    fn run(&mut self, world: &mut World);

    /// Which stage this system belongs to.
    fn stage(&self) -> SystemStage;

    /// Human-readable name for debugging.
    fn name(&self) -> &str;

    /// Systems of the same stage this must run after (by name). Default: none.
    fn after(&self) -> &[&str] {
        &[]
    }

    /// Systems of the same stage this must run before (by name). Default: none.
    fn before(&self) -> &[&str] {
        &[]
    }
}

/// Insert multiple components on an entity atomically.
///
/// Fails without inserting anything if the entity is not alive, or if a value is
/// not of the type its [`TypeId`] names. [`Bundle`] builds matching pairs.
pub fn insert_bundle(
    world: &mut World,
    entity: Entity,
    components: Vec<(TypeId, Box<dyn Any + Send + Sync>)>,
) -> Result<()> {
    if !world.is_alive(entity) {
        return Err(KiranError::EntityNotFound(entity));
    }
    if components
        .iter()
        .any(|(tid, boxed)| (**boxed).type_id() != *tid)
    {
        return Err(KiranError::Other(anyhow::anyhow!(
            "bundle for entity {entity} has a value that does not match its TypeId"
        )));
    }
    for (tid, boxed) in components {
        world.set_slot(entity, tid, boxed);
    }
    Ok(())
}

/// Helper macro-free bundle builder.
pub struct Bundle {
    components: Vec<(TypeId, Box<dyn Any + Send + Sync>)>,
}

impl Bundle {
    /// Create an empty bundle.
    pub fn new() -> Self {
        Self {
            components: Vec::new(),
        }
    }

    /// Add a component to the bundle.
    pub fn with<T: 'static + Send + Sync>(mut self, component: T) -> Self {
        self.components
            .push((TypeId::of::<T>(), Box::new(component)));
        self
    }

    /// Insert all components onto an entity.
    pub fn apply(self, world: &mut World, entity: Entity) -> Result<()> {
        insert_bundle(world, entity, self.components)
    }
}

impl Default for Bundle {
    fn default() -> Self {
        Self::new()
    }
}

/// Runs systems in stage order: Input → Physics → GameLogic → Render.
///
/// Within each stage, respects `before`/`after` ordering constraints via
/// topological sort. Systems run one after another on the calling thread: every
/// system gets `&mut World`, so no two can run at the same time. Systems can
/// spread their own work over threads with a [`JobPool`](crate::job::JobPool).
pub struct Scheduler {
    systems: Vec<Box<dyn System>>,
    /// Cached execution order (indices into `systems`).
    order: Vec<usize>,
    dirty: bool,
    /// Reserved. Has no effect: systems always run one after another.
    pub run_parallel: bool,
}

impl Default for Scheduler {
    fn default() -> Self {
        Self::new()
    }
}

impl Scheduler {
    /// Create an empty scheduler.
    pub fn new() -> Self {
        Self {
            systems: Vec::new(),
            order: Vec::new(),
            dirty: true,
            run_parallel: false,
        }
    }

    /// Add a system to the scheduler.
    pub fn add_system(&mut self, system: Box<dyn System>) {
        self.systems.push(system);
        self.dirty = true;
    }

    /// Rebuild execution order: stage sort + topological sort within each stage.
    fn rebuild_order(&mut self) {
        let n = self.systems.len();
        if n == 0 {
            self.order.clear();
            self.dirty = false;
            return;
        }

        // Group system indices by stage
        let mut by_stage: std::collections::BTreeMap<SystemStage, Vec<usize>> =
            std::collections::BTreeMap::new();
        for (i, sys) in self.systems.iter().enumerate() {
            by_stage.entry(sys.stage()).or_default().push(i);
        }

        self.order.clear();
        self.order.reserve(n);

        for (_stage, indices) in &by_stage {
            if indices.len() <= 1 {
                self.order.extend(indices);
                continue;
            }

            // Build name → indices map for this stage. A constraint on a name that
            // several systems share applies to all of them.
            let mut by_name: HashMap<&str, Vec<usize>> = HashMap::new();
            for &i in indices {
                by_name.entry(self.systems[i].name()).or_default().push(i);
            }

            // Topological sort within this stage
            let mut in_degree: HashMap<usize, usize> = indices.iter().map(|&i| (i, 0)).collect();
            let mut edges: HashMap<usize, Vec<usize>> = HashMap::new();

            for &i in indices {
                // "after" means i runs after the named system → edge from named → i
                for &dep_name in self.systems[i].after() {
                    for &dep_idx in by_name.get(dep_name).into_iter().flatten() {
                        edges.entry(dep_idx).or_default().push(i);
                        *in_degree.entry(i).or_default() += 1;
                    }
                }
                // "before" means i runs before the named system → edge from i → named
                for &dep_name in self.systems[i].before() {
                    for &dep_idx in by_name.get(dep_name).into_iter().flatten() {
                        edges.entry(i).or_default().push(dep_idx);
                        *in_degree.entry(dep_idx).or_default() += 1;
                    }
                }
            }

            // Kahn's algorithm
            let mut queue: std::collections::VecDeque<usize> = indices
                .iter()
                .filter(|&&i| in_degree.get(&i).copied().unwrap_or(0) == 0)
                .copied()
                .collect();

            let mut sorted = Vec::with_capacity(indices.len());
            while let Some(node) = queue.pop_front() {
                sorted.push(node);
                if let Some(neighbors) = edges.get(&node) {
                    for &neighbor in neighbors {
                        if let Some(deg) = in_degree.get_mut(&neighbor) {
                            *deg -= 1;
                            if *deg == 0 {
                                queue.push_back(neighbor);
                            }
                        }
                    }
                }
            }

            // If cycle detected, fall back to original order
            if sorted.len() == indices.len() {
                self.order.extend(sorted);
            } else {
                tracing::warn!(
                    stage = ?_stage,
                    "cycle detected in system ordering, using insertion order"
                );
                self.order.extend(indices);
            }
        }

        self.dirty = false;
    }

    /// Run all systems in stage order against the world.
    pub fn run(&mut self, world: &mut World) {
        if self.dirty {
            self.rebuild_order();
        }
        for &idx in &self.order {
            self.systems[idx].run(world);
        }
    }

    /// Number of registered systems.
    #[must_use]
    #[inline]
    pub fn system_count(&self) -> usize {
        self.systems.len()
    }

    /// List system names in execution order.
    pub fn system_names(&mut self) -> Vec<&str> {
        if self.dirty {
            self.rebuild_order();
        }
        self.order.iter().map(|&i| self.systems[i].name()).collect()
    }
}

/// Convenience: wrap a closure as a system.
pub struct FnSystem<F: FnMut(&mut World) + Send> {
    func: F,
    stage: SystemStage,
    name: String,
}

impl<F: FnMut(&mut World) + Send> FnSystem<F> {
    /// Create a closure-based system with a name and stage.
    pub fn new(name: impl Into<String>, stage: SystemStage, func: F) -> Self {
        Self {
            func,
            stage,
            name: name.into(),
        }
    }
}

impl<F: FnMut(&mut World) + Send> System for FnSystem<F> {
    fn run(&mut self, world: &mut World) {
        (self.func)(world);
    }

    fn stage(&self) -> SystemStage {
        self.stage
    }

    fn name(&self) -> &str {
        &self.name
    }
}

// ---------------------------------------------------------------------------
// GameClock
// ---------------------------------------------------------------------------

/// Tracks frame timing and provides a fixed timestep accumulator.
#[derive(Debug, Clone)]
pub struct GameClock {
    /// Delta time for this frame (seconds).
    pub delta: f64,
    /// Total elapsed time (seconds).
    pub elapsed: f64,
    /// Frame counter.
    pub frame: u64,
    /// Fixed timestep interval (seconds).
    pub fixed_timestep: f64,
    /// Internal accumulator for fixed updates.
    accumulator: f64,
}

impl Default for GameClock {
    fn default() -> Self {
        Self {
            delta: 0.0,
            elapsed: 0.0,
            frame: 0,
            fixed_timestep: 1.0 / 60.0,
            accumulator: 0.0,
        }
    }
}

/// Kept out of [`GameClock::tick`] so that it can be inlined.
#[cold]
fn warn_invalid_frame_time(dt: f64) {
    tracing::warn!(dt, "invalid frame time, using 0");
}

impl GameClock {
    /// Create a clock with a given fixed timestep.
    ///
    /// Falls back to 1/60 s if `fixed_timestep` is not a positive, finite number.
    #[must_use]
    pub fn with_timestep(fixed_timestep: f64) -> Self {
        if !(fixed_timestep.is_finite() && fixed_timestep > 0.0) {
            tracing::warn!(fixed_timestep, "invalid fixed timestep, using 1/60 s");
            return Self::default();
        }
        Self {
            fixed_timestep,
            ..Default::default()
        }
    }

    /// Advance the clock by `dt` seconds.
    ///
    /// A negative or non-finite `dt` counts as 0: one bad frame must not stop the
    /// fixed updates for good.
    #[inline]
    pub fn tick(&mut self, dt: f64) {
        let dt = if dt.is_finite() && dt >= 0.0 {
            dt
        } else {
            warn_invalid_frame_time(dt);
            0.0
        };
        self.delta = dt;
        self.elapsed += dt;
        self.frame += 1;
        self.accumulator += dt;
    }

    /// Consume one fixed-timestep chunk if available. Returns true if consumed.
    ///
    /// Always false if `fixed_timestep` was set to zero or less, so that
    /// `while clock.consume_fixed()` ends.
    #[inline]
    pub fn consume_fixed(&mut self) -> bool {
        if self.fixed_timestep > 0.0 && self.accumulator >= self.fixed_timestep {
            self.accumulator -= self.fixed_timestep;
            true
        } else {
            false
        }
    }

    /// How many fixed steps are pending.
    #[must_use]
    pub fn pending_fixed_steps(&self) -> u32 {
        if self.fixed_timestep > 0.0 {
            (self.accumulator / self.fixed_timestep) as u32
        } else {
            0
        }
    }
}

// ---------------------------------------------------------------------------
// EventBus
// ---------------------------------------------------------------------------

/// A simple typed event bus: publish events, drain per type.
#[derive(Default)]
pub struct EventBus {
    channels: HashMap<TypeId, Vec<Box<dyn Any + Send + Sync>>>,
}

impl EventBus {
    /// Create an empty event bus.
    pub fn new() -> Self {
        Self::default()
    }

    /// Publish an event.
    pub fn publish<E: 'static + Send + Sync>(&mut self, event: E) {
        self.channels
            .entry(TypeId::of::<E>())
            .or_default()
            .push(Box::new(event));
    }

    /// Drain all events of a given type, returning them.
    pub fn drain<E: 'static + Send + Sync>(&mut self) -> Vec<E> {
        self.channels
            .remove(&TypeId::of::<E>())
            .unwrap_or_default()
            .into_iter()
            .filter_map(|b| b.downcast::<E>().ok().map(|b| *b))
            .collect()
    }

    /// Peek at the count of pending events of a given type.
    #[must_use]
    pub fn count<E: 'static + Send + Sync>(&self) -> usize {
        self.channels.get(&TypeId::of::<E>()).map_or(0, |v| v.len())
    }

    /// Clear all events across all types.
    pub fn clear(&mut self) {
        self.channels.clear();
    }
}

// ---------------------------------------------------------------------------
// Tests
// ---------------------------------------------------------------------------

#[cfg(test)]
mod tests {
    use super::*;

    // -- Entity tests --

    #[test]
    fn entity_index_generation() {
        let e = Entity::new(42, 7);
        assert_eq!(e.index(), 42);
        assert_eq!(e.generation(), 7);
    }

    #[test]
    fn entity_id_roundtrip() {
        let e = Entity::new(100, 3);
        let id = e.id();
        let e2 = Entity(id);
        assert_eq!(e, e2);
    }

    #[test]
    fn entity_display() {
        let e = Entity::new(5, 2);
        assert_eq!(format!("{e}"), "5v2");
        assert_eq!(format!("{e:?}"), "Entity(5v2)");
    }

    // -- EntityAllocator tests --

    #[test]
    fn allocator_spawn_sequential() {
        let mut alloc = EntityAllocator::default();
        let e0 = alloc.spawn();
        let e1 = alloc.spawn();
        assert_eq!(e0.index(), 0);
        assert_eq!(e1.index(), 1);
        assert_eq!(e0.generation(), 0);
        assert_eq!(alloc.alive_count(), 2);
    }

    #[test]
    fn allocator_despawn_and_recycle() {
        let mut alloc = EntityAllocator::default();
        let e0 = alloc.spawn();
        alloc.despawn(e0).unwrap();
        assert_eq!(alloc.alive_count(), 0);

        let e0_reused = alloc.spawn();
        assert_eq!(e0_reused.index(), 0);
        assert_eq!(e0_reused.generation(), 1);
        assert!(alloc.is_alive(e0_reused));
        assert!(!alloc.is_alive(e0)); // stale handle
    }

    #[test]
    fn allocator_despawn_invalid() {
        let mut alloc = EntityAllocator::default();
        let fake = Entity::new(999, 0);
        assert!(alloc.despawn(fake).is_err());
    }

    #[test]
    fn allocator_double_despawn() {
        let mut alloc = EntityAllocator::default();
        let e = alloc.spawn();
        alloc.despawn(e).unwrap();
        assert!(alloc.despawn(e).is_err());
    }

    // -- World tests --

    #[derive(Debug, Clone, PartialEq)]
    struct Health(i32);

    #[derive(Debug, Clone, PartialEq)]
    struct Velocity {
        x: f32,
        y: f32,
    }

    #[test]
    fn world_spawn_and_count() {
        let mut world = World::new();
        assert_eq!(world.entity_count(), 0);
        let _e = world.spawn();
        assert_eq!(world.entity_count(), 1);
        let _e2 = world.spawn();
        assert_eq!(world.entity_count(), 2);
    }

    #[test]
    fn world_insert_get_component() {
        let mut world = World::new();
        let e = world.spawn();
        world.insert_component(e, Health(100)).unwrap();

        let h = world.get_component::<Health>(e).unwrap();
        assert_eq!(h.0, 100);
    }

    #[test]
    fn world_get_missing_component() {
        let world = World::new();
        let e = Entity::new(0, 0);
        assert!(world.get_component::<Health>(e).is_none());
    }

    #[test]
    fn world_remove_component() {
        let mut world = World::new();
        let e = world.spawn();
        world.insert_component(e, Health(50)).unwrap();

        let removed = world.remove_component::<Health>(e);
        assert_eq!(removed, Some(Health(50)));
        assert!(world.get_component::<Health>(e).is_none());
    }

    #[test]
    fn world_despawn_removes_components() {
        let mut world = World::new();
        let e = world.spawn();
        world.insert_component(e, Health(75)).unwrap();
        world
            .insert_component(e, Velocity { x: 1.0, y: 2.0 })
            .unwrap();

        world.despawn(e).unwrap();
        assert_eq!(world.entity_count(), 0);
    }

    #[test]
    fn world_component_mut() {
        let mut world = World::new();
        let e = world.spawn();
        world.insert_component(e, Health(10)).unwrap();

        let h = world.get_component_mut::<Health>(e).unwrap();
        h.0 += 5;

        assert_eq!(world.get_component::<Health>(e).unwrap().0, 15);
    }

    #[test]
    fn world_insert_component_dead_entity() {
        let mut world = World::new();
        let e = world.spawn();
        world.despawn(e).unwrap();
        assert!(world.insert_component(e, Health(1)).is_err());
    }

    #[test]
    fn world_multiple_component_types() {
        let mut world = World::new();
        let e = world.spawn();
        world.insert_component(e, Health(100)).unwrap();
        world
            .insert_component(e, Velocity { x: 3.0, y: 4.0 })
            .unwrap();

        assert_eq!(world.get_component::<Health>(e).unwrap().0, 100);
        assert_eq!(world.get_component::<Velocity>(e).unwrap().x, 3.0);
    }

    // -- Resource tests --

    #[derive(Debug, PartialEq)]
    struct Gravity(f64);

    #[test]
    fn world_resources() {
        let mut world = World::new();
        world.insert_resource(Gravity(9.81));
        assert_eq!(world.get_resource::<Gravity>().unwrap().0, 9.81);

        let g = world.get_resource_mut::<Gravity>().unwrap();
        g.0 = 1.625;
        assert_eq!(world.get_resource::<Gravity>().unwrap().0, 1.625);
    }

    #[test]
    fn world_missing_resource() {
        let world = World::new();
        assert!(world.get_resource::<Gravity>().is_none());
    }

    // -- GameClock tests --

    #[test]
    fn clock_tick() {
        let mut clock = GameClock::default();
        clock.tick(0.016);
        assert_eq!(clock.frame, 1);
        assert!((clock.delta - 0.016).abs() < 1e-10);
        assert!((clock.elapsed - 0.016).abs() < 1e-10);
    }

    #[test]
    fn clock_fixed_step() {
        let mut clock = GameClock::with_timestep(1.0 / 60.0);
        clock.tick(0.033); // ~2 frames at 60fps
        assert_eq!(clock.pending_fixed_steps(), 1);
        assert!(clock.consume_fixed());
        assert_eq!(clock.pending_fixed_steps(), 0);
    }

    #[test]
    fn clock_no_fixed_step_when_below() {
        let mut clock = GameClock::with_timestep(1.0 / 60.0);
        clock.tick(0.001);
        assert!(!clock.consume_fixed());
    }

    // -- EventBus tests --

    #[derive(Debug, PartialEq)]
    struct Collision {
        a: u64,
        b: u64,
    }

    #[derive(Debug, PartialEq)]
    struct ScoreChanged(i32);

    #[test]
    fn event_bus_publish_drain() {
        let mut bus = EventBus::new();
        bus.publish(Collision { a: 1, b: 2 });
        bus.publish(Collision { a: 3, b: 4 });

        assert_eq!(bus.count::<Collision>(), 2);
        let events = bus.drain::<Collision>();
        assert_eq!(events.len(), 2);
        assert_eq!(events[0], Collision { a: 1, b: 2 });
        assert_eq!(bus.count::<Collision>(), 0);
    }

    #[test]
    fn event_bus_different_types() {
        let mut bus = EventBus::new();
        bus.publish(Collision { a: 1, b: 2 });
        bus.publish(ScoreChanged(10));

        assert_eq!(bus.count::<Collision>(), 1);
        assert_eq!(bus.count::<ScoreChanged>(), 1);

        let scores = bus.drain::<ScoreChanged>();
        assert_eq!(scores.len(), 1);
        assert_eq!(scores[0].0, 10);
    }

    #[test]
    fn event_bus_drain_empty() {
        let mut bus = EventBus::new();
        let events = bus.drain::<Collision>();
        assert!(events.is_empty());
    }

    #[test]
    fn event_bus_clear() {
        let mut bus = EventBus::new();
        bus.publish(Collision { a: 0, b: 0 });
        bus.publish(ScoreChanged(5));
        bus.clear();
        assert_eq!(bus.count::<Collision>(), 0);
        assert_eq!(bus.count::<ScoreChanged>(), 0);
    }

    // -- Stress / edge case tests --

    #[test]
    fn stress_spawn_despawn_1000() {
        let mut world = World::new();
        let mut entities = Vec::new();
        for _ in 0..1000 {
            entities.push(world.spawn());
        }
        assert_eq!(world.entity_count(), 1000);

        // Despawn odd-indexed
        for i in (1..1000).step_by(2) {
            world.despawn(entities[i]).unwrap();
        }
        assert_eq!(world.entity_count(), 500);

        // Respawn into recycled slots
        for _ in 0..500 {
            let e = world.spawn();
            assert_eq!(e.generation(), 1); // recycled
        }
        assert_eq!(world.entity_count(), 1000);
    }

    #[test]
    fn has_component() {
        let mut world = World::new();
        let e = world.spawn();
        assert!(!world.has_component::<Health>(e));
        world.insert_component(e, Health(42)).unwrap();
        assert!(world.has_component::<Health>(e));
        world.remove_component::<Health>(e);
        assert!(!world.has_component::<Health>(e));
    }

    #[test]
    fn resource_replacement() {
        let mut world = World::new();
        world.insert_resource(Gravity(9.81));
        assert_eq!(world.get_resource::<Gravity>().unwrap().0, 9.81);

        world.insert_resource(Gravity(1.625));
        assert_eq!(world.get_resource::<Gravity>().unwrap().0, 1.625);
    }

    #[test]
    fn clock_spike_frame() {
        let mut clock = GameClock::with_timestep(1.0 / 60.0);
        clock.tick(0.5); // 500ms spike — 30 fixed steps pending
        assert_eq!(clock.pending_fixed_steps(), 30);
        let mut count = 0;
        while clock.consume_fixed() {
            count += 1;
        }
        assert_eq!(count, 30);
    }

    #[test]
    fn clock_zero_dt() {
        let mut clock = GameClock::default();
        clock.tick(0.0);
        assert_eq!(clock.frame, 1);
        assert_eq!(clock.delta, 0.0);
        assert!(!clock.consume_fixed());
    }

    #[test]
    fn event_bus_publish_after_drain() {
        let mut bus = EventBus::new();
        bus.publish(ScoreChanged(1));
        let _ = bus.drain::<ScoreChanged>();
        assert_eq!(bus.count::<ScoreChanged>(), 0);

        bus.publish(ScoreChanged(2));
        assert_eq!(bus.count::<ScoreChanged>(), 1);
        let events = bus.drain::<ScoreChanged>();
        assert_eq!(events[0].0, 2);
    }

    #[test]
    fn entity_boundary_values() {
        let e = Entity::new(u32::MAX, u32::MAX);
        assert_eq!(e.index(), u32::MAX);
        assert_eq!(e.generation(), u32::MAX);

        let e_zero = Entity::new(0, 0);
        assert_eq!(e_zero.id(), 0);
    }

    #[test]
    fn world_component_overwrite() {
        let mut world = World::new();
        let e = world.spawn();
        world.insert_component(e, Health(100)).unwrap();
        world.insert_component(e, Health(200)).unwrap();
        assert_eq!(world.get_component::<Health>(e).unwrap().0, 200);
    }

    #[test]
    fn alive_count_consistency() {
        let mut alloc = EntityAllocator::default();
        assert_eq!(alloc.alive_count(), 0);

        let e0 = alloc.spawn();
        let e1 = alloc.spawn();
        let e2 = alloc.spawn();
        assert_eq!(alloc.alive_count(), 3);

        alloc.despawn(e1).unwrap();
        assert_eq!(alloc.alive_count(), 2);

        alloc.despawn(e0).unwrap();
        alloc.despawn(e2).unwrap();
        assert_eq!(alloc.alive_count(), 0);

        // Respawn and verify
        let _ = alloc.spawn();
        assert_eq!(alloc.alive_count(), 1);
    }

    // -- System / Scheduler tests --

    #[test]
    fn scheduler_runs_in_stage_order() {
        use std::sync::{Arc, Mutex};

        let log: Arc<Mutex<Vec<&'static str>>> = Arc::new(Mutex::new(Vec::new()));

        let log1 = log.clone();
        let log2 = log.clone();
        let log3 = log.clone();

        let mut scheduler = Scheduler::new();

        // Add in reverse order to verify sorting
        scheduler.add_system(Box::new(FnSystem::new(
            "render",
            SystemStage::Render,
            move |_| {
                log3.lock().unwrap().push("render");
            },
        )));
        scheduler.add_system(Box::new(FnSystem::new(
            "input",
            SystemStage::Input,
            move |_| {
                log1.lock().unwrap().push("input");
            },
        )));
        scheduler.add_system(Box::new(FnSystem::new(
            "logic",
            SystemStage::GameLogic,
            move |_| {
                log2.lock().unwrap().push("logic");
            },
        )));

        let mut world = World::new();
        scheduler.run(&mut world);

        let order = log.lock().unwrap();
        assert_eq!(*order, vec!["input", "logic", "render"]);
    }

    #[test]
    fn scheduler_system_names() {
        let mut scheduler = Scheduler::new();
        scheduler.add_system(Box::new(FnSystem::new(
            "physics",
            SystemStage::Physics,
            |_| {},
        )));
        scheduler.add_system(Box::new(FnSystem::new("input", SystemStage::Input, |_| {})));

        let names = scheduler.system_names();
        assert_eq!(names, vec!["input", "physics"]);
    }

    #[test]
    fn scheduler_system_modifies_world() {
        let mut scheduler = Scheduler::new();
        scheduler.add_system(Box::new(FnSystem::new(
            "spawner",
            SystemStage::GameLogic,
            |world: &mut World| {
                world.spawn();
            },
        )));

        let mut world = World::new();
        assert_eq!(world.entity_count(), 0);
        scheduler.run(&mut world);
        assert_eq!(world.entity_count(), 1);
        scheduler.run(&mut world);
        assert_eq!(world.entity_count(), 2);
    }

    #[test]
    fn system_stage_ordering() {
        assert!(SystemStage::Input < SystemStage::Physics);
        assert!(SystemStage::Physics < SystemStage::GameLogic);
        assert!(SystemStage::GameLogic < SystemStage::Render);
    }

    #[test]
    fn fn_system_basics() {
        let sys = FnSystem::new("test_sys", SystemStage::Input, |_: &mut World| {});
        assert_eq!(sys.name(), "test_sys");
        assert_eq!(sys.stage(), SystemStage::Input);
    }

    #[test]
    fn scheduler_all_four_stages() {
        use std::sync::{Arc, Mutex};

        let log: Arc<Mutex<Vec<&'static str>>> = Arc::new(Mutex::new(Vec::new()));
        let (l1, l2, l3, l4) = (log.clone(), log.clone(), log.clone(), log.clone());

        let mut scheduler = Scheduler::new();
        scheduler.add_system(Box::new(FnSystem::new(
            "render",
            SystemStage::Render,
            move |_| {
                l4.lock().unwrap().push("render");
            },
        )));
        scheduler.add_system(Box::new(FnSystem::new(
            "physics",
            SystemStage::Physics,
            move |_| {
                l2.lock().unwrap().push("physics");
            },
        )));
        scheduler.add_system(Box::new(FnSystem::new(
            "input",
            SystemStage::Input,
            move |_| {
                l1.lock().unwrap().push("input");
            },
        )));
        scheduler.add_system(Box::new(FnSystem::new(
            "logic",
            SystemStage::GameLogic,
            move |_| {
                l3.lock().unwrap().push("logic");
            },
        )));

        let mut world = World::new();
        scheduler.run(&mut world);

        let order = log.lock().unwrap();
        assert_eq!(*order, vec!["input", "physics", "logic", "render"]);
    }

    #[test]
    fn scheduler_empty() {
        let mut scheduler = Scheduler::new();
        let mut world = World::new();
        scheduler.run(&mut world); // should not panic
        assert_eq!(scheduler.system_count(), 0);
    }

    #[test]
    fn scheduler_multiple_runs() {
        use std::sync::{Arc, Mutex};

        let count: Arc<Mutex<u32>> = Arc::new(Mutex::new(0));
        let c = count.clone();

        let mut scheduler = Scheduler::new();
        scheduler.add_system(Box::new(FnSystem::new(
            "counter",
            SystemStage::GameLogic,
            move |_| {
                *c.lock().unwrap() += 1;
            },
        )));

        let mut world = World::new();
        for _ in 0..5 {
            scheduler.run(&mut world);
        }
        assert_eq!(*count.lock().unwrap(), 5);
    }

    #[test]
    fn scheduler_after_ordering() {
        use std::sync::{Arc, Mutex};
        let order: Arc<Mutex<Vec<String>>> = Arc::new(Mutex::new(Vec::new()));

        struct OrderedSystem {
            name: String,
            after_deps: Vec<&'static str>,
            order: Arc<Mutex<Vec<String>>>,
        }

        impl System for OrderedSystem {
            fn run(&mut self, _world: &mut World) {
                self.order.lock().unwrap().push(self.name.clone());
            }
            fn stage(&self) -> SystemStage {
                SystemStage::GameLogic
            }
            fn name(&self) -> &str {
                &self.name
            }
            fn after(&self) -> &[&str] {
                &self.after_deps
            }
        }

        let mut scheduler = Scheduler::new();
        // B runs after A
        scheduler.add_system(Box::new(OrderedSystem {
            name: "B".into(),
            after_deps: vec!["A"],
            order: order.clone(),
        }));
        scheduler.add_system(Box::new(OrderedSystem {
            name: "A".into(),
            after_deps: vec![],
            order: order.clone(),
        }));

        let mut world = World::new();
        scheduler.run(&mut world);

        let result = order.lock().unwrap();
        assert_eq!(result[0], "A");
        assert_eq!(result[1], "B");
    }

    #[test]
    fn scheduler_before_ordering() {
        use std::sync::{Arc, Mutex};
        let order: Arc<Mutex<Vec<String>>> = Arc::new(Mutex::new(Vec::new()));

        struct BeforeSystem {
            name: String,
            before_deps: Vec<&'static str>,
            order: Arc<Mutex<Vec<String>>>,
        }

        impl System for BeforeSystem {
            fn run(&mut self, _world: &mut World) {
                self.order.lock().unwrap().push(self.name.clone());
            }
            fn stage(&self) -> SystemStage {
                SystemStage::GameLogic
            }
            fn name(&self) -> &str {
                &self.name
            }
            fn before(&self) -> &[&str] {
                &self.before_deps
            }
        }

        let mut scheduler = Scheduler::new();
        // A runs before B (added in reverse)
        scheduler.add_system(Box::new(BeforeSystem {
            name: "B".into(),
            before_deps: vec![],
            order: order.clone(),
        }));
        scheduler.add_system(Box::new(BeforeSystem {
            name: "A".into(),
            before_deps: vec!["B"],
            order: order.clone(),
        }));

        let mut world = World::new();
        scheduler.run(&mut world);

        let result = order.lock().unwrap();
        assert_eq!(result[0], "A");
        assert_eq!(result[1], "B");
    }

    #[test]
    fn scheduler_chain_ordering() {
        use std::sync::{Arc, Mutex};
        let order: Arc<Mutex<Vec<String>>> = Arc::new(Mutex::new(Vec::new()));

        struct ChainSys {
            name: String,
            after_deps: Vec<&'static str>,
            order: Arc<Mutex<Vec<String>>>,
        }

        impl System for ChainSys {
            fn run(&mut self, _world: &mut World) {
                self.order.lock().unwrap().push(self.name.clone());
            }
            fn stage(&self) -> SystemStage {
                SystemStage::GameLogic
            }
            fn name(&self) -> &str {
                &self.name
            }
            fn after(&self) -> &[&str] {
                &self.after_deps
            }
        }

        let mut scheduler = Scheduler::new();
        // C after B, B after A (added out of order)
        scheduler.add_system(Box::new(ChainSys {
            name: "C".into(),
            after_deps: vec!["B"],
            order: order.clone(),
        }));
        scheduler.add_system(Box::new(ChainSys {
            name: "A".into(),
            after_deps: vec![],
            order: order.clone(),
        }));
        scheduler.add_system(Box::new(ChainSys {
            name: "B".into(),
            after_deps: vec!["A"],
            order: order.clone(),
        }));

        let mut world = World::new();
        scheduler.run(&mut world);

        let result = order.lock().unwrap();
        assert_eq!(*result, vec!["A", "B", "C"]);
    }

    #[test]
    fn scheduler_cross_stage_independence() {
        // Ordering constraints only apply within the same stage
        let mut scheduler = Scheduler::new();
        scheduler.add_system(Box::new(FnSystem::new(
            "input_sys",
            SystemStage::Input,
            |_: &mut World| {},
        )));
        scheduler.add_system(Box::new(FnSystem::new(
            "render_sys",
            SystemStage::Render,
            |_: &mut World| {},
        )));

        let names = scheduler.system_names();
        assert_eq!(names[0], "input_sys");
        assert_eq!(names[1], "render_sys");
    }

    #[test]
    fn entity_from_id_roundtrip() {
        let e = Entity::new(42, 7);
        let id = e.id();
        let reconstructed = Entity::from_id(id);
        assert_eq!(e, reconstructed);
        assert_eq!(reconstructed.index(), 42);
        assert_eq!(reconstructed.generation(), 7);
    }

    #[test]
    fn get_component_mut_dead_entity() {
        let mut world = World::new();
        let e = world.spawn();
        world.insert_component(e, Health(100)).unwrap();
        world.despawn(e).unwrap();
        assert!(world.get_component_mut::<Health>(e).is_none());
    }

    #[test]
    fn resource_get_wrong_type() {
        let mut world = World::new();
        world.insert_resource(Gravity(9.81));
        assert!(world.get_resource::<Health>().is_none());
    }

    #[test]
    fn world_is_alive() {
        let mut world = World::new();
        let e = world.spawn();
        assert!(world.is_alive(e));
        world.despawn(e).unwrap();
        assert!(!world.is_alive(e));
    }

    #[test]
    fn remove_component_returns_none_if_missing() {
        let mut world = World::new();
        let e = world.spawn();
        assert!(world.remove_component::<Health>(e).is_none());
    }

    #[test]
    fn event_bus_large_batch() {
        let mut bus = EventBus::new();
        for i in 0..10000 {
            bus.publish(ScoreChanged(i));
        }
        assert_eq!(bus.count::<ScoreChanged>(), 10000);
        let events = bus.drain::<ScoreChanged>();
        assert_eq!(events.len(), 10000);
    }

    // -- Change detection tests --

    #[test]
    fn resource_change_detection_basic() {
        let mut world = World::new();
        world.insert_resource(Gravity(9.81));

        // Just inserted — changed
        assert!(world.is_resource_changed::<Gravity>());

        // Clear — no longer changed
        world.clear_resource_changed::<Gravity>();
        assert!(!world.is_resource_changed::<Gravity>());
    }

    #[test]
    fn resource_change_on_mut_access() {
        let mut world = World::new();
        world.insert_resource(Gravity(9.81));
        world.clear_resource_changed::<Gravity>();

        // Mutable access marks changed
        world.increment_tick();
        let g = world.get_resource_mut::<Gravity>().unwrap();
        g.0 = 1.625;

        assert!(world.is_resource_changed::<Gravity>());
    }

    #[test]
    fn resource_change_read_only_no_change() {
        let mut world = World::new();
        world.insert_resource(Gravity(9.81));
        world.clear_resource_changed::<Gravity>();

        // Read-only access does NOT mark changed
        world.increment_tick();
        let _ = world.get_resource::<Gravity>();

        assert!(!world.is_resource_changed::<Gravity>());
    }

    #[test]
    fn resource_change_multi_tick() {
        let mut world = World::new();
        world.insert_resource(Gravity(9.81));

        // Tick 0: inserted
        world.clear_resource_changed::<Gravity>();

        // Tick 1: no mutation → not changed
        world.increment_tick();
        assert!(!world.is_resource_changed::<Gravity>());

        // Tick 2: mutate → changed
        world.increment_tick();
        world.get_resource_mut::<Gravity>().unwrap().0 = 0.0;
        assert!(world.is_resource_changed::<Gravity>());

        // Clear and tick 3: not changed
        world.clear_resource_changed::<Gravity>();
        world.increment_tick();
        assert!(!world.is_resource_changed::<Gravity>());
    }

    #[test]
    fn resource_change_untracked_type() {
        let world = World::new();
        // Never inserted → not changed
        assert!(!world.is_resource_changed::<Gravity>());
    }

    #[test]
    fn world_tick() {
        let mut world = World::new();
        assert_eq!(world.tick(), 0);
        world.increment_tick();
        assert_eq!(world.tick(), 1);
        world.increment_tick();
        assert_eq!(world.tick(), 2);
    }

    // -- Query tests --

    #[test]
    fn query_single_component() {
        let mut world = World::new();
        let e1 = world.spawn();
        let e2 = world.spawn();
        let _e3 = world.spawn();
        world.insert_component(e1, Health(100)).unwrap();
        world.insert_component(e2, Health(50)).unwrap();
        // e3 has no Health

        let results = world.query::<Health>();
        assert_eq!(results.len(), 2);
        assert_eq!(results[0].1.0, 100);
        assert_eq!(results[1].1.0, 50);
    }

    #[test]
    fn query_two_components() {
        let mut world = World::new();
        let e1 = world.spawn();
        let e2 = world.spawn();
        world.insert_component(e1, Health(100)).unwrap();
        world
            .insert_component(e1, Velocity { x: 1.0, y: 2.0 })
            .unwrap();
        world.insert_component(e2, Health(50)).unwrap();
        // e2 has no Velocity

        let results = world.query2::<Health, Velocity>();
        assert_eq!(results.len(), 1);
        assert_eq!(results[0].1.0, 100);
        assert_eq!(results[0].2.x, 1.0);
    }

    #[test]
    fn query_empty_world() {
        let world = World::new();
        let results = world.query::<Health>();
        assert!(results.is_empty());
    }

    #[test]
    fn query_no_matches() {
        let mut world = World::new();
        let e = world.spawn();
        world.insert_component(e, Health(100)).unwrap();

        let results = world.query::<Velocity>();
        assert!(results.is_empty());
    }

    #[test]
    fn query_excludes_despawned() {
        let mut world = World::new();
        let e1 = world.spawn();
        let e2 = world.spawn();
        world.insert_component(e1, Health(100)).unwrap();
        world.insert_component(e2, Health(50)).unwrap();
        world.despawn(e1).unwrap();

        let results = world.query::<Health>();
        assert_eq!(results.len(), 1);
        assert_eq!(results[0].1.0, 50);
    }

    #[test]
    fn query_1000_entities() {
        let mut world = World::new();
        for i in 0..1000 {
            let e = world.spawn();
            world.insert_component(e, Health(i)).unwrap();
        }
        let results = world.query::<Health>();
        assert_eq!(results.len(), 1000);
    }

    // -- Commands tests --

    #[test]
    fn commands_spawn() {
        let mut world = World::new();
        let mut cmds = Commands::new();
        cmds.spawn()
            .with(Health(100))
            .with(Velocity { x: 1.0, y: 2.0 });
        cmds.spawn().with(Health(50));

        assert_eq!(cmds.len(), 2);
        cmds.apply(&mut world);

        assert_eq!(world.entity_count(), 2);
        let results = world.query::<Health>();
        assert_eq!(results.len(), 2);
    }

    #[test]
    fn commands_despawn() {
        let mut world = World::new();
        let e = world.spawn();
        world.insert_component(e, Health(100)).unwrap();

        let mut cmds = Commands::new();
        cmds.despawn(e);
        cmds.apply(&mut world);

        assert_eq!(world.entity_count(), 0);
    }

    #[test]
    fn commands_insert_component() {
        let mut world = World::new();
        let e = world.spawn();

        let mut cmds = Commands::new();
        cmds.insert(e, Health(42));
        cmds.apply(&mut world);

        assert_eq!(world.get_component::<Health>(e).unwrap().0, 42);
    }

    #[test]
    fn commands_remove_component() {
        let mut world = World::new();
        let e = world.spawn();
        world.insert_component(e, Health(100)).unwrap();

        let mut cmds = Commands::new();
        cmds.remove::<Health>(e);
        cmds.apply(&mut world);

        assert!(!world.has_component::<Health>(e));
    }

    #[test]
    fn commands_empty() {
        let cmds = Commands::new();
        assert!(cmds.is_empty());
        assert_eq!(cmds.len(), 0);
    }

    #[test]
    fn commands_mixed() {
        let mut world = World::new();
        let e1 = world.spawn();
        world.insert_component(e1, Health(100)).unwrap();

        let mut cmds = Commands::new();
        cmds.spawn().with(Health(50));
        cmds.despawn(e1);
        cmds.apply(&mut world);

        assert_eq!(world.entity_count(), 1);
    }

    // -- ChangeTracker tests --

    #[test]
    fn change_tracker_basic() {
        let mut tracker = ChangeTracker::new();
        let e = Entity::new(0, 0);

        tracker.mark_changed::<Health>(e, 5);
        assert!(tracker.is_changed::<Health>(e, 4));
        assert!(!tracker.is_changed::<Health>(e, 5));
        assert!(!tracker.is_changed::<Health>(e, 6));
    }

    #[test]
    fn change_tracker_added() {
        let mut tracker = ChangeTracker::new();
        let e = Entity::new(0, 0);

        tracker.mark_added::<Health>(e, 3);
        assert!(tracker.is_added::<Health>(e, 2));
        assert!(!tracker.is_added::<Health>(e, 3));
    }

    #[test]
    fn change_tracker_clear_entity() {
        let mut tracker = ChangeTracker::new();
        let e = Entity::new(0, 0);

        tracker.mark_changed::<Health>(e, 5);
        tracker.mark_added::<Health>(e, 5);
        tracker.clear_entity(e);

        assert!(!tracker.is_changed::<Health>(e, 0));
        assert!(!tracker.is_added::<Health>(e, 0));
    }

    #[test]
    fn change_tracker_different_types() {
        let mut tracker = ChangeTracker::new();
        let e = Entity::new(0, 0);

        tracker.mark_changed::<Health>(e, 5);
        assert!(tracker.is_changed::<Health>(e, 4));
        assert!(!tracker.is_changed::<Velocity>(e, 4));
    }

    // -- Bundle tests --

    #[test]
    fn bundle_insert() {
        let mut world = World::new();
        let e = world.spawn();
        Bundle::new()
            .with(Health(100))
            .with(Velocity { x: 1.0, y: 2.0 })
            .apply(&mut world, e)
            .unwrap();

        assert_eq!(world.get_component::<Health>(e).unwrap().0, 100);
        assert_eq!(world.get_component::<Velocity>(e).unwrap().x, 1.0);
    }

    #[test]
    fn bundle_dead_entity() {
        let mut world = World::new();
        let e = world.spawn();
        world.despawn(e).unwrap();
        let result = Bundle::new().with(Health(1)).apply(&mut world, e);
        assert!(result.is_err());
    }

    #[test]
    fn bundle_empty() {
        let mut world = World::new();
        let e = world.spawn();
        Bundle::new().apply(&mut world, e).unwrap();
    }

    // -- Hardening tests --

    /// A handle whose entity is gone, and the entity that reuses its slot.
    fn stale_and_reused(world: &mut World) -> (Entity, Entity) {
        let stale = world.spawn();
        world.despawn(stale).unwrap();
        let reused = world.spawn();
        assert_eq!(stale.index(), reused.index());
        (stale, reused)
    }

    #[test]
    fn stale_handle_does_not_reach_new_entity() {
        let mut world = World::new();
        let (stale, reused) = stale_and_reused(&mut world);
        world.insert_component(reused, 7u32).unwrap();

        assert!(!world.has_component::<u32>(stale));
        assert_eq!(world.get_component::<u32>(stale), None);
        assert_eq!(world.get_component_mut::<u32>(stale), None);
        assert_eq!(world.remove_component::<u32>(stale), None);
        assert_eq!(world.get_component::<u32>(reused), Some(&7));
    }

    #[test]
    fn commands_skip_dead_entities() {
        let mut world = World::new();
        let (stale, reused) = stale_and_reused(&mut world);
        world.insert_component(reused, 7u32).unwrap();

        let mut commands = Commands::new();
        commands.insert(stale, 1u32);
        commands.remove::<u32>(stale);
        commands.despawn(stale);
        // An index far beyond the allocator must not grow the storage to match.
        commands.insert(Entity::new(u32::MAX, 0), 1u32);
        commands.apply(&mut world);

        assert_eq!(world.get_component::<u32>(reused), Some(&7));
        assert_eq!(world.entity_count(), 1);
    }

    #[test]
    fn exhausted_slot_is_retired() {
        let mut world = World::new();
        let first = world.spawn();
        world.allocator.generations[first.index() as usize] = u32::MAX;
        let last = Entity::new(first.index(), u32::MAX);
        world.despawn(last).unwrap();
        let next = world.spawn();
        assert_ne!(next.index(), first.index());
        assert!(!world.is_alive(first));
        assert!(!world.is_alive(last));
    }

    #[test]
    fn resource_change_after_clear_counts_in_same_tick() {
        let mut world = World::new();
        world.insert_resource(1u32);
        world.clear_resource_changed::<u32>();
        assert!(!world.is_resource_changed::<u32>());
        *world.get_resource_mut::<u32>().unwrap() = 2;
        assert!(world.is_resource_changed::<u32>());
    }

    #[test]
    fn change_tracker_tells_generations_apart() {
        let mut world = World::new();
        let (stale, reused) = stale_and_reused(&mut world);
        let mut tracker = ChangeTracker::default();
        tracker.mark_changed::<u32>(stale, 5);
        assert!(tracker.is_changed::<u32>(stale, 1));
        assert!(!tracker.is_changed::<u32>(reused, 1));
    }

    #[test]
    fn bundle_with_wrong_type_is_rejected_whole() {
        let mut world = World::new();
        let e = world.spawn();
        let components: Vec<(TypeId, Box<dyn Any + Send + Sync>)> = vec![
            (TypeId::of::<u32>(), Box::new(1u32)),
            (TypeId::of::<u64>(), Box::new("not a u64")),
        ];
        assert!(insert_bundle(&mut world, e, components).is_err());
        assert!(!world.has_component::<u32>(e));
    }

    #[test]
    fn ordering_applies_to_all_systems_of_a_name() {
        struct Step(&'static str, &'static [&'static str]);
        impl System for Step {
            fn name(&self) -> &'static str {
                self.0
            }
            fn stage(&self) -> SystemStage {
                SystemStage::GameLogic
            }
            fn after(&self) -> &[&'static str] {
                self.1
            }
            fn run(&mut self, world: &mut World) {
                world
                    .get_resource_mut::<Vec<&'static str>>()
                    .unwrap()
                    .push(self.0);
            }
        }

        let mut scheduler = Scheduler::new();
        scheduler.add_system(Box::new(Step("last", &["work"])));
        scheduler.add_system(Box::new(Step("work", &[])));
        scheduler.add_system(Box::new(Step("work", &[])));
        let mut world = World::new();
        world.insert_resource(Vec::<&'static str>::new());
        scheduler.run(&mut world);
        assert_eq!(
            *world.get_resource::<Vec<&'static str>>().unwrap(),
            ["work", "work", "last"]
        );
    }

    #[test]
    fn clock_ends_fixed_loop_for_bad_input() {
        for timestep in [0.0, -1.0, f64::NAN, f64::INFINITY] {
            let mut clock = GameClock::with_timestep(timestep);
            clock.tick(0.1);
            let mut steps = 0;
            while clock.consume_fixed() {
                steps += 1;
                assert!(steps < 100, "endless loop with timestep {timestep}");
            }
            assert!(steps > 0);
        }

        // The field is public, so it can also go wrong later.
        let mut clock = GameClock::default();
        clock.tick(0.1);
        clock.fixed_timestep = 0.0;
        assert!(!clock.consume_fixed());
        assert_eq!(clock.pending_fixed_steps(), 0);
    }

    #[test]
    fn clock_recovers_from_bad_frame_time() {
        let mut clock = GameClock::default();
        for dt in [f64::NAN, f64::INFINITY, -5.0] {
            clock.tick(dt);
        }
        assert_eq!(clock.pending_fixed_steps(), 0);
        clock.tick(0.1);
        assert!(clock.consume_fixed());
    }
}
