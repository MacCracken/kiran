//! Tests of the `kiran` command.

use std::path::PathBuf;
use std::process::{Command, Output};

/// Write a scene file to the directory Cargo provides for tests.
fn scene_file(name: &str, content: &str) -> PathBuf {
    let path = PathBuf::from(env!("CARGO_TARGET_TMPDIR")).join(name);
    std::fs::write(&path, content).unwrap();
    path
}

fn kiran(command: &str, scene: &std::path::Path) -> Output {
    Command::new(env!("CARGO_BIN_EXE_kiran"))
        .arg(command)
        .arg(scene)
        .output()
        .unwrap()
}

const NESTED: &str = r#"
name = "Nested"
[[entities]]
name = "Root"
tags = ["a"]
[[entities.children]]
name = "Lamp"
light_intensity = 2.0
tags = ["b"]
"#;

#[test]
fn check_counts_children() {
    let output = kiran("check", &scene_file("nested-check.toml", NESTED));
    assert!(output.status.success());
    let stdout = String::from_utf8(output.stdout).unwrap();
    for line in ["Entities: 2", "Lights:   1", "Tagged:   2"] {
        assert!(stdout.contains(line), "missing {line:?} in {stdout}");
    }
}

#[test]
fn check_fails_on_mistakes() {
    let scene = "name = \"S\"\n[[entities]]\nname = \"Lamp\"\nprefab = \"lmap\"\n";
    let output = kiran("check", &scene_file("mistake.toml", scene));
    assert_eq!(output.status.code(), Some(1));
    let stderr = String::from_utf8(output.stderr).unwrap();
    assert!(
        stderr.contains("entity 'Lamp': unknown prefab 'lmap'"),
        "{stderr}"
    );
}

#[test]
fn run_reports_live_entities() {
    let output = kiran("run", &scene_file("nested-run.toml", NESTED));
    assert!(output.status.success());
    let stdout = String::from_utf8(output.stdout).unwrap();
    assert!(stdout.contains("Spawned 1 top-level"), "{stdout}");
    assert!(stdout.contains("World: 2 live entities"), "{stdout}");
}

#[test]
fn missing_file_is_an_error() {
    let output = kiran("check", "no/such/scene.toml".as_ref());
    assert_eq!(output.status.code(), Some(1));
}

/// Nesting must end in an error message or a scene, never in a stack overflow,
/// which would end the process with a signal instead of an exit code.
#[test]
fn deep_nesting_does_not_crash() {
    let headers: String = (0..600)
        .map(|depth| {
            let path = ".children".repeat(depth);
            format!("[[entities{path}]]\nname = \"E\"\n")
        })
        .collect();
    let inline = format!(
        "entities = {}{}",
        "[{name = \"E\", children = ".repeat(20_000),
        "}]".repeat(20_000)
    );
    let dotted = format!(
        "[[entities{}]]\nname = \"E\"\n",
        ".children".repeat(500_000)
    );
    for (name, body) in [("headers", headers), ("inline", inline), ("dotted", dotted)] {
        let path = scene_file(
            &format!("deep-{name}.toml"),
            &format!("name = \"Deep\"\n{body}"),
        );
        for command in ["check", "run"] {
            let output = kiran(command, &path);
            assert!(
                output.status.code().is_some(),
                "{command} of {name} nesting crashed: {}",
                output.status
            );
        }
    }
}
