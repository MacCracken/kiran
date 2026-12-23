# Kiran Dependencies

> **Kiran** (Sanskrit: किरण — ray of light) — AI-native game engine for AGNOS

The crates behind each feature are listed in the [README](../../README.md#feature-flags)
and in the [architecture overview](../architecture/overview.md#feature-gates-16-gates-46-optional-deps).
`Cargo.toml` has the versions.

## Rust version

The minimum supported Rust version is **1.100** (`rust-version` in `Cargo.toml`),
because several AGNOS crates need it. `rust-toolchain.toml` follows `stable`. CI
builds with both.

## Updating

```sh
cargo update                          # newest compatible versions
cargo audit && cargo deny check       # advisories, licenses, sources
cargo vet                             # supply chain
./scripts/bench-history.sh            # compare with the previous run
```

## Known problems

These are ignored by ID in `deny.toml`, and the wasmtime advisories in
`.cargo/audit.toml` too. Any other advisory fails CI.

| Crate | Pulled in by | Problem |
|-------|--------------|---------|
| wasmtime, wasmtime-wasi 42 | kavach (`scripting`) | Open security advisories, no more fixes. kavach 1.0.1 is its last Rust release and requires this version. See the [threat model](threat-model.md) |
| bitmaps, im-rc, sized-chunks, unsafe-libyaml | wasmtime 42 (`scripting`) | Unmaintained; sized-chunks also unsound |
| chrono | bhava, hoosh, kavach, majra | Reported as unmaintained; no known vulnerability |
| ttf-parser | soorat, through winit (`rendering`) | Unmaintained; no known vulnerability |
