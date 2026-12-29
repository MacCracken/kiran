//! Scene hot reload
//!
//! Watches scene TOML files for changes and applies updates to the world
//! without restarting. Uses polling-based change detection.

use std::collections::HashMap;
use std::path::{Path, PathBuf};
use std::time::SystemTime;

use crate::asset::validate_asset_path;
use crate::scene::{SceneDefinition, despawn_defined, load_scene_file, spawn_scene, sync_scene};
use crate::world::{Entity, KiranError, World};

// ---------------------------------------------------------------------------
// File watcher
// ---------------------------------------------------------------------------

/// Tracks file modification times and sizes for change detection.
#[derive(Debug, Default)]
pub struct FileWatcher {
    /// Path → last known state.
    watched: HashMap<PathBuf, FileStamp>,
}

/// What identifies a version of a file, without reading it.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
struct FileStamp {
    modified: SystemTime,
    len: u64,
}

impl FileStamp {
    fn of(path: &Path) -> std::io::Result<Self> {
        let meta = std::fs::metadata(path)?;
        Ok(Self {
            modified: meta.modified()?,
            len: meta.len(),
        })
    }
}

impl FileWatcher {
    /// Create an empty file watcher.
    pub fn new() -> Self {
        Self::default()
    }

    /// Start watching a file. Returns Err if the file doesn't exist or fails path validation.
    pub fn watch(&mut self, path: impl AsRef<Path>) -> std::io::Result<()> {
        let path = validate_asset_path(path.as_ref()).ok_or_else(|| {
            std::io::Error::new(
                std::io::ErrorKind::InvalidInput,
                format!("rejected path: {}", path.as_ref().display()),
            )
        })?;
        let stamp = FileStamp::of(&path)?;
        self.watched.insert(path, stamp);
        Ok(())
    }

    /// Stop watching a file.
    pub fn unwatch(&mut self, path: impl AsRef<Path>) {
        self.watched.remove(path.as_ref());
    }

    /// Check all watched files for changes. Returns paths that were modified.
    ///
    /// Any other modification time or size counts, also an older time: that is what
    /// restoring a backup or checking out an earlier version leaves. A file that is
    /// missing is skipped until it is back.
    pub fn poll_changes(&mut self) -> Vec<PathBuf> {
        let mut changed = Vec::new();
        for (path, last) in &mut self.watched {
            if let Ok(stamp) = FileStamp::of(path)
                && stamp != *last
            {
                *last = stamp;
                changed.push(path.clone());
            }
        }
        changed
    }

    /// Number of watched files.
    #[must_use]
    pub fn watch_count(&self) -> usize {
        self.watched.len()
    }
}

// ---------------------------------------------------------------------------
// Scene reload
// ---------------------------------------------------------------------------

/// Hot reload resource — manages scene file watching and live updates.
pub struct SceneReloader {
    watcher: FileWatcher,
    /// Maps file path → the entities spawned from it (for despawn on reload).
    scene_entities: HashMap<PathBuf, Vec<Entity>>,
}

impl Default for SceneReloader {
    fn default() -> Self {
        Self::new()
    }
}

impl SceneReloader {
    /// Create a new scene reloader.
    pub fn new() -> Self {
        Self {
            watcher: FileWatcher::new(),
            scene_entities: HashMap::new(),
        }
    }

    /// Load a scene and start watching it for changes.
    ///
    /// Loading a path again replaces the entities that came from it. Entities the game
    /// attached to one of them stay, without a parent. Returns an error, and changes nothing, if the path is rejected (see
    /// [`validate_asset_path`]) or the scene cannot be loaded.
    pub fn load_and_watch(
        &mut self,
        path: impl AsRef<Path>,
        world: &mut World,
    ) -> Result<Vec<Entity>, KiranError> {
        let path = path.as_ref().to_path_buf();
        // Watch before reading: a change in between is then seen by the next poll.
        let watching = self.watcher.watch(&path);
        match self.replace_scene(&path, world) {
            Ok(entities) => {
                if let Err(e) = watching {
                    tracing::warn!(path = %path.display(), error = %e, "failed to watch scene file");
                }
                Ok(entities)
            }
            Err(e) => {
                if !self.scene_entities.contains_key(&path) {
                    self.watcher.unwatch(&path);
                }
                Err(e)
            }
        }
    }

    /// Spawn the scene in a file, then despawn what an earlier version of the file
    /// had spawned.
    fn replace_scene(&mut self, path: &Path, world: &mut World) -> Result<Vec<Entity>, KiranError> {
        // Checked on every reload: the file may be a link to somewhere else by now.
        let path = &validate_asset_path(path)
            .ok_or_else(|| KiranError::Scene(format!("rejected scene path: {}", path.display())))?;
        let scene = load_scene_file(path)?;
        let entities = spawn_scene(world, &scene)?;
        let old = self
            .scene_entities
            .insert(path.to_path_buf(), entities.clone());
        despawn_defined(world, &old.unwrap_or_default())?;
        Ok(entities)
    }

    /// Poll for changed scene files and reload them.
    /// Returns the number of scenes reloaded.
    ///
    /// A scene that cannot be loaded is logged and keeps its entities; it is tried
    /// again when the file changes again.
    pub fn poll_and_reload(&mut self, world: &mut World) -> usize {
        let mut reloaded = 0;
        for path in self.watcher.poll_changes() {
            match self.replace_scene(&path, world) {
                Ok(entities) => {
                    tracing::info!(path = %path.display(), roots = entities.len(), "scene reloaded");
                    reloaded += 1;
                }
                Err(e) => {
                    tracing::warn!(path = %path.display(), error = %e, "scene reload failed");
                }
            }
        }
        reloaded
    }

    /// Get the file watcher.
    pub fn watcher(&self) -> &FileWatcher {
        &self.watcher
    }

    /// Check if a scene file is being watched.
    pub fn is_watching(&self, path: impl AsRef<Path>) -> bool {
        self.scene_entities.contains_key(path.as_ref())
    }
}

// ---------------------------------------------------------------------------
// Shader hot reload
// ---------------------------------------------------------------------------

/// Event published when a shader file changes on disk.
#[derive(Debug, Clone)]
pub struct ShaderChanged {
    /// Path to the changed shader file.
    pub path: PathBuf,
}

/// Watches shader files (.wgsl) for changes and publishes [`ShaderChanged`] events.
pub struct ShaderReloader {
    watcher: FileWatcher,
}

impl Default for ShaderReloader {
    fn default() -> Self {
        Self::new()
    }
}

impl ShaderReloader {
    /// Create a new shader reloader.
    pub fn new() -> Self {
        Self {
            watcher: FileWatcher::new(),
        }
    }

    /// Start watching a shader file.
    pub fn watch(&mut self, path: impl AsRef<Path>) -> std::io::Result<()> {
        self.watcher.watch(path)
    }

    /// Watch all `.wgsl` files in a directory (non-recursive).
    /// Skips files that can't be accessed; returns count of successfully watched files.
    pub fn watch_directory(&mut self, dir: impl AsRef<Path>) -> std::io::Result<usize> {
        let mut count = 0;
        for entry in std::fs::read_dir(dir)? {
            let Ok(entry) = entry else { continue };
            let path = entry.path();
            if path.extension().is_some_and(|ext| ext == "wgsl")
                && self.watcher.watch(&path).is_ok()
            {
                count += 1;
            }
        }
        Ok(count)
    }

    /// Poll for changed shaders. Returns paths of modified shader files.
    pub fn poll_changes(&mut self) -> Vec<PathBuf> {
        self.watcher.poll_changes()
    }

    /// Poll and publish ShaderChanged events to the world's EventBus.
    ///
    /// Without an EventBus this does nothing; the changes are reported once there is
    /// one.
    pub fn poll_and_notify(&mut self, world: &mut World) -> usize {
        let Some(bus) = world.get_resource_mut::<crate::world::EventBus>() else {
            tracing::debug!("no EventBus resource to report shader changes to");
            return 0;
        };
        let changes = self.poll_changes();
        let count = changes.len();
        for path in changes {
            tracing::info!(path = %path.display(), "shader changed");
            bus.publish(ShaderChanged { path });
        }
        count
    }

    /// Number of watched shader files.
    pub fn watch_count(&self) -> usize {
        self.watcher.watch_count()
    }
}

// ---------------------------------------------------------------------------
// Scene diff
// ---------------------------------------------------------------------------

/// Apply a scene definition to the world, updating existing entities where possible.
///
/// Entities matched by name are updated in place; new entities are spawned; removed
/// entities are despawned. The same goes for the children the scene gave them, on
/// every level, also if the game gave them another parent since. Children, sounds
/// and physics bodies that the game added at runtime are left alone; a child of a
/// removed entity stays, without a parent.
///
/// The scene decides position, light, tags and material of an entity it knows. Its
/// sound and physics body are only touched if their definition changed. A body is
/// moved if just the position is another, and otherwise replaced.
pub fn apply_scene_diff(
    world: &mut World,
    existing: &[Entity],
    new_scene: &SceneDefinition,
) -> Result<Vec<Entity>, KiranError> {
    let result = sync_scene(world, existing, new_scene)?;
    tracing::debug!(scene = %new_scene.name, roots = result.len(), "applied scene diff");
    Ok(result)
}

// ---------------------------------------------------------------------------
// Tests
// ---------------------------------------------------------------------------

#[cfg(test)]
mod tests {
    use super::*;
    use crate::scene::{LightComponent, Name, Position, Tags, load_scene};
    use hisab::Vec3;

    #[test]
    fn file_watcher_basics() {
        let mut watcher = FileWatcher::new();
        assert_eq!(watcher.watch_count(), 0);

        // Can't watch nonexistent file
        assert!(watcher.watch("/nonexistent/file.toml").is_err());
        assert_eq!(watcher.watch_count(), 0);
    }

    #[test]
    fn file_watcher_poll_no_changes() {
        let mut watcher = FileWatcher::new();
        // No files watched, no changes
        let changes = watcher.poll_changes();
        assert!(changes.is_empty());
    }

    #[test]
    fn scene_reloader_new() {
        let reloader = SceneReloader::new();
        assert_eq!(reloader.watcher().watch_count(), 0);
    }

    #[test]
    fn apply_scene_diff_updates_position() {
        let mut world = World::new();

        // Create initial scene
        let initial = load_scene(
            r#"
name = "Diff Test"
[[entities]]
name = "Player"
position = [0.0, 0.0, 0.0]
"#,
        )
        .unwrap();
        let entities = spawn_scene(&mut world, &initial).unwrap();

        // Apply diff with updated position
        let updated = load_scene(
            r#"
name = "Diff Test"
[[entities]]
name = "Player"
position = [10.0, 5.0, 3.0]
"#,
        )
        .unwrap();
        let result = apply_scene_diff(&mut world, &entities, &updated).unwrap();

        assert_eq!(result.len(), 1);
        let pos = world.get_component::<Position>(result[0]).unwrap();
        assert_eq!(pos.0, Vec3::new(10.0, 5.0, 3.0));
    }

    #[test]
    fn apply_scene_diff_adds_entity() {
        let mut world = World::new();

        let initial = load_scene(
            r#"
name = "Add Test"
[[entities]]
name = "A"
position = [0.0, 0.0, 0.0]
"#,
        )
        .unwrap();
        let entities = spawn_scene(&mut world, &initial).unwrap();

        let updated = load_scene(
            r#"
name = "Add Test"
[[entities]]
name = "A"
position = [0.0, 0.0, 0.0]
[[entities]]
name = "B"
position = [5.0, 0.0, 0.0]
"#,
        )
        .unwrap();
        let result = apply_scene_diff(&mut world, &entities, &updated).unwrap();

        assert_eq!(result.len(), 2);
        assert_eq!(world.entity_count(), 2);
    }

    #[test]
    fn apply_scene_diff_removes_entity() {
        let mut world = World::new();

        let initial = load_scene(
            r#"
name = "Remove Test"
[[entities]]
name = "Keep"
[[entities]]
name = "Remove"
"#,
        )
        .unwrap();
        let entities = spawn_scene(&mut world, &initial).unwrap();
        assert_eq!(world.entity_count(), 2);

        let updated = load_scene(
            r#"
name = "Remove Test"
[[entities]]
name = "Keep"
"#,
        )
        .unwrap();
        let result = apply_scene_diff(&mut world, &entities, &updated).unwrap();

        assert_eq!(result.len(), 1);
        assert_eq!(world.entity_count(), 1);
        let name = world.get_component::<Name>(result[0]).unwrap();
        assert_eq!(name.0, "Keep");
    }

    #[test]
    fn apply_scene_diff_updates_components() {
        let mut world = World::new();

        let initial = load_scene(
            r#"
name = "Component Update"
[[entities]]
name = "Light"
light_intensity = 1.0
tags = ["bright"]
"#,
        )
        .unwrap();
        let entities = spawn_scene(&mut world, &initial).unwrap();

        // Update: change light, remove tags
        let updated = load_scene(
            r#"
name = "Component Update"
[[entities]]
name = "Light"
light_intensity = 0.5
"#,
        )
        .unwrap();
        let result = apply_scene_diff(&mut world, &entities, &updated).unwrap();

        let light = world.get_component::<LightComponent>(result[0]).unwrap();
        assert_eq!(light.intensity, 0.5);
        assert!(world.get_component::<Tags>(result[0]).is_none());
    }

    #[test]
    fn apply_scene_diff_preserves_entity_identity() {
        let mut world = World::new();

        let initial = load_scene(
            r#"
name = "Identity"
[[entities]]
name = "Stable"
position = [1.0, 0.0, 0.0]
"#,
        )
        .unwrap();
        let entities = spawn_scene(&mut world, &initial).unwrap();
        let original_entity = entities[0];

        let updated = load_scene(
            r#"
name = "Identity"
[[entities]]
name = "Stable"
position = [99.0, 0.0, 0.0]
"#,
        )
        .unwrap();
        let result = apply_scene_diff(&mut world, &entities, &updated).unwrap();

        // Same entity handle — updated in place, not respawned
        assert_eq!(result[0], original_entity);
        assert_eq!(world.entity_count(), 1);
    }

    #[test]
    fn file_watcher_unwatch() {
        let mut watcher = FileWatcher::new();
        // Watch a real file
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("Cargo.toml");
        watcher.watch(&path).unwrap();
        assert_eq!(watcher.watch_count(), 1);

        watcher.unwatch(&path);
        assert_eq!(watcher.watch_count(), 0);
    }

    #[test]
    fn file_watcher_watch_real_file() {
        let mut watcher = FileWatcher::new();
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("Cargo.toml");
        watcher.watch(&path).unwrap();
        assert_eq!(watcher.watch_count(), 1);

        // No changes since we just started watching
        let changes = watcher.poll_changes();
        assert!(changes.is_empty());
    }

    #[test]
    fn scene_reloader_load_nonexistent() {
        let mut reloader = SceneReloader::new();
        let mut world = World::new();
        let result = reloader.load_and_watch("/nonexistent/scene.toml", &mut world);
        assert!(result.is_err());
    }

    #[test]
    fn apply_scene_diff_no_op() {
        let mut world = World::new();
        let scene = load_scene(
            r#"
name = "NoOp"
[[entities]]
name = "Stable"
position = [1.0, 2.0, 3.0]
"#,
        )
        .unwrap();
        let entities = spawn_scene(&mut world, &scene).unwrap();

        // Apply same scene — no changes
        let result = apply_scene_diff(&mut world, &entities, &scene).unwrap();
        assert_eq!(result.len(), 1);
        assert_eq!(result[0], entities[0]);
        assert_eq!(world.entity_count(), 1);

        let pos = world.get_component::<Position>(result[0]).unwrap();
        assert_eq!(pos.0, Vec3::new(1.0, 2.0, 3.0));
    }

    #[test]
    fn apply_scene_diff_empty_to_populated() {
        let mut world = World::new();
        let existing: Vec<crate::world::Entity> = vec![];

        let new_scene = load_scene(
            r#"
name = "Populated"
[[entities]]
name = "New1"
[[entities]]
name = "New2"
"#,
        )
        .unwrap();
        let result = apply_scene_diff(&mut world, &existing, &new_scene).unwrap();

        assert_eq!(result.len(), 2);
        assert_eq!(world.entity_count(), 2);
    }

    #[test]
    fn apply_scene_diff_populated_to_empty() {
        let mut world = World::new();
        let scene = load_scene(
            r#"
name = "Clear"
[[entities]]
name = "Gone1"
[[entities]]
name = "Gone2"
"#,
        )
        .unwrap();
        let entities = spawn_scene(&mut world, &scene).unwrap();
        assert_eq!(world.entity_count(), 2);

        let empty_scene = load_scene(r#"name = "Clear""#).unwrap();
        let result = apply_scene_diff(&mut world, &entities, &empty_scene).unwrap();

        assert!(result.is_empty());
        assert_eq!(world.entity_count(), 0);
    }

    // -- Shader reload tests --

    #[test]
    fn shader_reloader_new() {
        let reloader = ShaderReloader::new();
        assert_eq!(reloader.watch_count(), 0);
    }

    #[test]
    fn shader_reloader_watch_file() {
        let mut reloader = ShaderReloader::new();
        // Watch a real file (use Cargo.toml as stand-in)
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("Cargo.toml");
        reloader.watch(&path).unwrap();
        assert_eq!(reloader.watch_count(), 1);

        // No changes on first poll
        let changes = reloader.poll_changes();
        assert!(changes.is_empty());
    }

    #[test]
    fn shader_reloader_watch_nonexistent() {
        let mut reloader = ShaderReloader::new();
        let result = reloader.watch("/nonexistent/shader.wgsl");
        assert!(result.is_err());
    }

    #[test]
    fn shader_reloader_poll_and_notify() {
        let mut reloader = ShaderReloader::new();
        let mut world = World::new();
        world.insert_resource(crate::world::EventBus::new());

        // No files watched → no notifications
        let count = reloader.poll_and_notify(&mut world);
        assert_eq!(count, 0);
    }

    #[test]
    fn shader_changed_event() {
        let event = ShaderChanged {
            path: PathBuf::from("shaders/sprite.wgsl"),
        };
        assert!(event.path.to_str().unwrap().contains("sprite.wgsl"));
    }

    #[test]
    fn shader_reloader_as_world_resource() {
        let mut world = World::new();
        world.insert_resource(ShaderReloader::new());

        let reloader = world.get_resource::<ShaderReloader>().unwrap();
        assert_eq!(reloader.watch_count(), 0);
    }

    #[test]
    fn shader_reloader_watch_directory_empty() {
        let mut reloader = ShaderReloader::new();
        // src/ has no .wgsl files
        let count = reloader
            .watch_directory(std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("src"))
            .unwrap();
        assert_eq!(count, 0);
    }

    #[test]
    fn shader_reloader_default() {
        let reloader = ShaderReloader::default();
        assert_eq!(reloader.watch_count(), 0);
    }

    // -- Hardening tests --

    use crate::asset::tests::TestDir;
    use crate::scene::{Children, set_parent};

    fn scene(toml: &str) -> SceneDefinition {
        load_scene(&format!("name = \"S\"\n{toml}")).unwrap()
    }

    fn child_names(world: &World, entity: Entity) -> Vec<String> {
        let Some(children) = world.get_component::<Children>(entity) else {
            return Vec::new();
        };
        let name = |e: &Entity| world.get_component::<Name>(*e).unwrap().0.clone();
        children.0.iter().map(name).collect()
    }

    /// Set the modification time of a file to an hour ago.
    fn backdate(path: &Path) {
        let file = std::fs::File::options().write(true).open(path).unwrap();
        file.set_modified(SystemTime::now() - std::time::Duration::from_secs(3600))
            .unwrap();
    }

    #[test]
    fn diff_resolves_prefabs() {
        let mut world = World::new();
        let toml = r#"
[[prefabs]]
name = "Lamp"
position = [1.0, 2.0, 3.0]
light_intensity = 4.0
tags = ["lamp"]
[[entities]]
name = "A"
prefab = "Lamp"
"#;
        let entities = spawn_scene(&mut world, &scene(toml)).unwrap();
        apply_scene_diff(&mut world, &entities, &scene(toml)).unwrap();
        let a = entities[0];
        assert_eq!(world.get_component::<Position>(a).unwrap().0.y, 2.0);
        assert_eq!(
            world.get_component::<LightComponent>(a).unwrap().intensity,
            4.0
        );
        assert_eq!(world.get_component::<Tags>(a).unwrap().0, ["lamp"]);
    }

    #[test]
    fn diff_covers_children_and_keeps_runtime_ones() {
        let mut world = World::new();
        let before = scene(
            r#"
[[entities]]
name = "Root"
[[entities.children]]
name = "Stays"
[[entities.children]]
name = "Goes"
[[entities.children.children]]
name = "GoesToo"
"#,
        );
        let after = scene(
            r#"
[[entities]]
name = "Root"
[[entities.children]]
name = "Stays"
light_intensity = 1.0
[[entities.children]]
name = "New"
"#,
        );
        let entities = spawn_scene(&mut world, &before).unwrap();
        let root = entities[0];
        let stays = world.get_component::<Children>(root).unwrap().0[0];
        let weapon = world.spawn();
        world
            .insert_component(weapon, Name("Weapon".into()))
            .unwrap();
        set_parent(&mut world, weapon, root).unwrap();

        let result = apply_scene_diff(&mut world, &entities, &after).unwrap();
        assert_eq!(result, [root]);
        assert_eq!(child_names(&world, root), ["Stays", "Weapon", "New"]);
        assert!(world.has_component::<LightComponent>(stays));
        assert_eq!(world.entity_count(), 4);
    }

    #[test]
    fn diff_matches_repeated_names_in_order() {
        let mut world = World::new();
        let crates = |n: usize| scene(&"[[entities]]\nname = \"Crate\"\n".repeat(n));
        let entities = spawn_scene(&mut world, &crates(3)).unwrap();
        let result = apply_scene_diff(&mut world, &entities, &crates(2)).unwrap();
        assert_eq!(result, entities[..2]);
        assert_eq!(world.entity_count(), 2);
        let result = apply_scene_diff(&mut world, &result, &crates(4)).unwrap();
        assert_eq!(result.len(), 4);
        assert_eq!(world.entity_count(), 4);
    }

    #[cfg(all(feature = "physics", feature = "audio"))]
    #[test]
    fn diff_covers_physics_and_sound() {
        use crate::audio::SoundSource;
        use crate::physics::{PhysicsEngine, PhysicsPosition, RigidBody};

        let mut world = World::new();
        world.insert_resource(PhysicsEngine::new());
        let plain = scene("[[entities]]\nname = \"A\"");
        let full = scene(
            r#"
[[entities]]
name = "A"
position = [0.0, 9.0, 0.0]
sound = { source = "a.wav", volume = 0.5 }
physics = { body_type = "dynamic", collider = { shape = "ball" } }
"#,
        );
        let bodies = |world: &World| {
            let engine = world.get_resource::<PhysicsEngine>().unwrap();
            engine.physics.body_count()
        };

        let entities = spawn_scene(&mut world, &plain).unwrap();
        let a = entities[0];
        apply_scene_diff(&mut world, &entities, &full).unwrap();
        world.get_component_mut::<SoundSource>(a).unwrap().playing = true;
        apply_scene_diff(&mut world, &entities, &full).unwrap();
        assert_eq!(bodies(&world), 1);
        assert_eq!(
            world.get_component::<PhysicsPosition>(a).unwrap().position,
            [0.0, 9.0, 0.0]
        );
        let sound = world.get_component::<SoundSource>(a).unwrap();
        assert!(sound.playing, "playback state was lost");
        assert_eq!(sound.volume, 0.5);

        apply_scene_diff(&mut world, &entities, &plain).unwrap();
        assert_eq!(bodies(&world), 0);
        assert!(!world.has_component::<RigidBody>(a));
        assert!(!world.has_component::<SoundSource>(a));

        // What the game added itself stays.
        world
            .insert_component(a, SoundSource::new("mine.wav"))
            .unwrap();
        apply_scene_diff(&mut world, &entities, &plain).unwrap();
        assert!(world.has_component::<SoundSource>(a));
    }

    #[test]
    fn watcher_sees_older_replacement() {
        let dir = TestDir::new("older");
        let file = dir.0.join("a.wgsl");
        std::fs::write(&file, "one").unwrap();
        let mut watcher = FileWatcher::new();
        watcher.watch(&file).unwrap();
        assert!(watcher.poll_changes().is_empty());
        std::fs::write(&file, "two").unwrap();
        backdate(&file);
        assert_eq!(watcher.poll_changes(), std::slice::from_ref(&file));
        assert!(watcher.poll_changes().is_empty());

        // Gone for a moment, as when an editor replaces it.
        std::fs::remove_file(&file).unwrap();
        assert!(watcher.poll_changes().is_empty());
        std::fs::write(&file, "three").unwrap();
        assert_eq!(watcher.poll_changes(), std::slice::from_ref(&file));
    }

    #[test]
    fn reload_replaces_whole_scene() {
        let dir = TestDir::new("reload");
        let file = dir.0.join("level.toml");
        let write = |toml: &str| {
            std::fs::write(&file, toml).unwrap();
        };
        write("name = \"L\"\n[[entities]]\nname = \"A\"\n[[entities.children]]\nname = \"B\"\n");
        let mut world = World::new();
        let mut reloader = SceneReloader::new();
        reloader.load_and_watch(&file, &mut world).unwrap();
        assert_eq!(world.entity_count(), 2);

        // Loading again does not duplicate anything.
        reloader.load_and_watch(&file, &mut world).unwrap();
        assert_eq!(world.entity_count(), 2);
        assert_eq!(reloader.poll_and_reload(&mut world), 0);

        // A broken file changes nothing.
        write("name = ");
        assert_eq!(reloader.poll_and_reload(&mut world), 0);
        assert!(reloader.load_and_watch(&file, &mut world).is_err());
        assert_eq!(world.entity_count(), 2);
        assert!(reloader.is_watching(&file));

        write("name = \"L\"\n[[entities]]\nname = \"C\"\n");
        assert_eq!(reloader.poll_and_reload(&mut world), 1);
        assert_eq!(world.entity_count(), 1);
    }

    #[test]
    fn failed_first_load_is_not_watched() {
        let dir = TestDir::new("unwatched");
        let file = dir.0.join("level.toml");
        std::fs::write(&file, "name = ").unwrap();
        let mut reloader = SceneReloader::new();
        assert!(reloader.load_and_watch(&file, &mut World::new()).is_err());
        assert_eq!(reloader.watcher().watch_count(), 0);
    }

    #[test]
    fn shader_changes_wait_for_event_bus() {
        let dir = TestDir::new("shader");
        let file = dir.0.join("a.wgsl");
        std::fs::write(&file, "one").unwrap();
        let mut reloader = ShaderReloader::new();
        reloader.watch(&file).unwrap();
        std::fs::write(&file, "longer").unwrap();

        let mut world = World::new();
        assert_eq!(reloader.poll_and_notify(&mut world), 0);
        world.insert_resource(crate::world::EventBus::new());
        assert_eq!(reloader.poll_and_notify(&mut world), 1);
    }

    const TWO: &str = r#"
[[entities]]
name = "Player"
[[entities.children]]
name = "Sword"
[[entities]]
name = "Shield"
"#;

    #[test]
    fn diff_follows_entities_the_game_reparented() {
        let mut world = World::new();
        let entities = spawn_scene(&mut world, &scene(TWO)).unwrap();
        let [player, shield] = entities[..] else {
            panic!("two roots")
        };
        let sword = world.get_component::<Children>(player).unwrap().0[0];
        let ground = world.spawn();
        // The player picks the shield up and drops the sword.
        set_parent(&mut world, shield, player).unwrap();
        set_parent(&mut world, sword, ground).unwrap();

        let result = apply_scene_diff(&mut world, &entities, &scene(TWO)).unwrap();
        assert_eq!(result, [player, shield]);
        assert_eq!(world.entity_count(), 4);
        assert_eq!(world.get_component::<Children>(player).unwrap().0, [shield]);
        assert_eq!(world.get_component::<Children>(ground).unwrap().0, [sword]);

        // Listing a child next to its parent changes nothing.
        let all = [player, sword, shield];
        apply_scene_diff(&mut world, &all, &scene(TWO)).unwrap();
        assert_eq!(world.entity_count(), 4);

        // Without its definition the sword goes, wherever it is.
        let without = scene("[[entities]]\nname = \"Player\"\n[[entities]]\nname = \"Shield\"");
        apply_scene_diff(&mut world, &entities, &without).unwrap();
        assert!(!world.is_alive(sword) && world.is_alive(shield));
    }

    #[test]
    fn diff_leaves_instanced_scenes_alone() {
        let mut world = World::new();
        let entities = spawn_scene(&mut world, &scene(TWO)).unwrap();
        // The same name as a child in the scene.
        let weapon = scene("[[entities]]\nname = \"Sword\"\nlight_intensity = 1.0");
        let weapon =
            crate::scene::instance_scene(&mut world, &weapon, Some(entities[0])).unwrap()[0];

        apply_scene_diff(&mut world, &entities, &scene(TWO)).unwrap();
        assert_eq!(world.entity_count(), 4);
        assert!(world.has_component::<LightComponent>(weapon));

        // Its owner is removed from the scene.
        let without = scene("[[entities]]\nname = \"Shield\"");
        apply_scene_diff(&mut world, &entities, &without).unwrap();
        assert_eq!(world.entity_count(), 2);
        assert!(world.is_alive(weapon));
        assert!(!world.has_component::<crate::scene::Parent>(weapon));
    }

    #[test]
    fn reload_keeps_what_the_game_attached() {
        let dir = TestDir::new("attached");
        let file = dir.0.join("level.toml");
        std::fs::write(&file, format!("name = \"L\"{TWO}")).unwrap();
        let mut world = World::new();
        let mut reloader = SceneReloader::new();
        let old = reloader.load_and_watch(&file, &mut world).unwrap();
        let sword = world.get_component::<Children>(old[0]).unwrap().0[0];
        let visitor = world.spawn();
        set_parent(&mut world, visitor, sword).unwrap();
        // One root is gone already.
        world.despawn(old[1]).unwrap();

        reloader.load_and_watch(&file, &mut world).unwrap();
        assert!(world.is_alive(visitor));
        assert!(!world.has_component::<crate::scene::Parent>(visitor));
        assert_eq!(world.entity_count(), 4);
    }

    #[cfg(unix)]
    #[test]
    fn reload_rejects_link_out_of_cwd() {
        let dir = TestDir::new("reload-link");
        let file = dir.0.join("level.toml");
        std::fs::write(&file, "name = \"L\"\n[[entities]]\nname = \"A\"").unwrap();
        let mut world = World::new();
        let mut reloader = SceneReloader::new();
        reloader.load_and_watch(&file, &mut world).unwrap();

        let outside = std::env::temp_dir().join(format!("kiran-{}.toml", std::process::id()));
        std::fs::write(&outside, "name = \"X\"").unwrap();
        std::fs::remove_file(&file).unwrap();
        std::os::unix::fs::symlink(&outside, &file).unwrap();
        let reloaded = reloader.poll_and_reload(&mut world);
        std::fs::remove_file(&outside).unwrap();
        assert_eq!(reloaded, 0);
        assert_eq!(world.entity_count(), 1);
    }

    #[cfg(feature = "physics")]
    #[test]
    fn diff_keeps_unchanged_bodies() {
        use crate::physics::{Collider, PhysicsEngine, PhysicsPosition, Velocity};

        let mut world = World::new();
        world.insert_resource(PhysicsEngine::new());
        let ball = |y: f32, radius: f32, light: f32| {
            scene(&format!(
                r#"
[[entities]]
name = "Ball"
position = [0.0, {y:?}, 0.0]
light_intensity = {light:?}
physics = {{ body_type = "dynamic", collider = {{ shape = "ball", radius = {radius:?} }} }}
"#
            ))
        };
        let entities = spawn_scene(&mut world, &ball(5.0, 1.0, 1.0)).unwrap();
        let e = entities[0];
        let handle = |world: &World| {
            let engine = world.get_resource::<PhysicsEngine>().unwrap();
            engine.body_handle(e).unwrap()
        };
        let body = handle(&world);
        world
            .get_component_mut::<Collider>(e)
            .unwrap()
            .collision_mask = 7;
        world.get_component_mut::<Velocity>(e).unwrap().linear[0] = 3.0;
        world
            .get_component_mut::<PhysicsPosition>(e)
            .unwrap()
            .position[1] = 1.0;

        // Another light: the body is not touched.
        apply_scene_diff(&mut world, &entities, &ball(5.0, 1.0, 2.0)).unwrap();
        let height = |world: &World| {
            let position = world.get_component::<PhysicsPosition>(e).unwrap();
            position.position[1]
        };
        assert_eq!(height(&world), 1.0);
        assert_eq!(handle(&world), body);

        // Another position: moved, with everything else as it was.
        apply_scene_diff(&mut world, &entities, &ball(8.0, 1.0, 2.0)).unwrap();
        assert_eq!(height(&world), 8.0);
        assert_eq!(handle(&world), body);
        assert_eq!(world.get_component::<Velocity>(e).unwrap().linear[0], 3.0);
        assert_eq!(
            world.get_component::<Collider>(e).unwrap().collision_mask,
            7
        );

        // Another shape: replaced.
        apply_scene_diff(&mut world, &entities, &ball(8.0, 2.0, 2.0)).unwrap();
        assert_ne!(handle(&world), body);

        // Bodies go at once, not with the next step.
        apply_scene_diff(&mut world, &entities, &scene("")).unwrap();
        let engine = world.get_resource::<PhysicsEngine>().unwrap();
        assert_eq!(engine.physics.body_count(), 0);
    }

    const CHAIN: &str = r#"
[[entities]]
name = "Root"
[[entities.children]]
name = "Middle"
[[entities.children.children]]
name = "Leaf"
"#;

    /// Spawn [`CHAIN`] and return its entities from the root down.
    fn spawn_chain(world: &mut World) -> [Entity; 3] {
        let root = spawn_scene(world, &scene(CHAIN)).unwrap()[0];
        let child = |world: &World, e| world.get_component::<Children>(e).unwrap().0[0];
        let middle = child(world, root);
        [root, middle, child(world, middle)]
    }

    #[test]
    fn entities_below_a_despawned_one_are_replaced() {
        // Neither the root nor an entity in between hides what is left below it.
        for victim in 0..2 {
            let mut world = World::new();
            let chain = spawn_chain(&mut world);
            world.despawn(chain[victim]).unwrap();
            apply_scene_diff(&mut world, &chain[..1], &scene(CHAIN)).unwrap();
            assert_eq!(world.entity_count(), 3, "diff, victim {victim}");
            assert!(!world.is_alive(chain[2]));

            let mut world = World::new();
            let chain = spawn_chain(&mut world);
            world.despawn(chain[victim]).unwrap();
            despawn_defined(&mut world, &chain[..1]).unwrap();
            assert_eq!(world.entity_count(), 0, "despawn, victim {victim}");
        }
    }

    #[test]
    fn diff_accepts_repeated_and_nested_entries() {
        let mut world = World::new();
        let [root, middle, leaf] = spawn_chain(&mut world);
        for existing in [&[root, root][..], &[root, leaf], &[leaf, middle, root]] {
            let result = apply_scene_diff(&mut world, existing, &scene(CHAIN)).unwrap();
            assert_eq!(result, [root]);
            assert_eq!(world.entity_count(), 3);
            assert!([root, middle, leaf].iter().all(|&e| world.is_alive(e)));
        }
    }

    #[cfg(feature = "audio")]
    #[test]
    fn diff_keeps_unchanged_sounds() {
        use crate::audio::SoundSource;

        let mut world = World::new();
        let hum = |volume: f32, light: f32| {
            scene(&format!(
                r#"
[[entities]]
name = "Hum"
light_intensity = {light:?}
sound = {{ source = "hum.ogg", volume = {volume:?} }}
"#
            ))
        };
        let entities = spawn_scene(&mut world, &hum(0.5, 1.0)).unwrap();
        let volume = |world: &World| {
            let source = world.get_component::<SoundSource>(entities[0]);
            source.map(|s| s.volume)
        };
        world
            .get_component_mut::<SoundSource>(entities[0])
            .unwrap()
            .volume = 0.0;
        apply_scene_diff(&mut world, &entities, &hum(0.5, 2.0)).unwrap();
        assert_eq!(volume(&world), Some(0.0));
        apply_scene_diff(&mut world, &entities, &hum(0.7, 2.0)).unwrap();
        assert_eq!(volume(&world), Some(0.7));
        let silent = scene("[[entities]]\nname = \"Hum\"");
        apply_scene_diff(&mut world, &entities, &silent).unwrap();
        assert_eq!(volume(&world), None);
    }
}
