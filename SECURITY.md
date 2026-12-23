# Security Policy

## Reporting Vulnerabilities

If you discover a security vulnerability, please report it responsibly:

- Email: security@agnos.dev
- Do NOT open a public issue for security vulnerabilities

## Supported Versions

| Version | Supported |
|---------|-----------|
| 1.x     | Yes       |
| < 1.0   | No        |

## Security Practices

- All dependencies audited via `cargo audit`
- Supply chain verified via `cargo deny`
- Open advisories that cannot be fixed are ignored by ID, with the reason, in `.cargo/audit.toml` and `deny.toml`
- Sandboxed script execution via kavach (WASM with fuel metering)
- `unsafe` code only in `FrameArena` (`src/pool.rs`)
- Known gaps are listed in the [threat model](docs/development/threat-model.md); most important: do not run untrusted WASM scripts
