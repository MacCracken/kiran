# Security Policy

## Reporting Vulnerabilities

If you discover a security vulnerability, please report it responsibly:

- Email: security@agnos.dev
- Do NOT open a public issue for security vulnerabilities

## Supported Versions

| Version | Supported |
|---------|-----------|
| 2.x     | Yes |
| 1.x     | No repairs: 1.1.0 is the last Rust release |
| < 1.0   | No |

## Security Practices

- 1.1.0 is the last Rust release. It gets no repairs; what is found in it is fixed in 2.0.0, the port to Cyrius
- Its known gaps are listed in [its own threat model](https://github.com/MacCracken/kiran/blob/1.1.0/docs/development/threat-model.md). The most important: do not run untrusted WASM scripts with it
- 2.0.0 runs scripts in kavach's sandbox outside of the process ([ADR 005](docs/adr/005-cyrius-port.md)), has every safety limit of 1.1.0 (plan §4.2), and fuzzes what comes from outside: scenes, models, films, scripts and network messages. Its [threat model](docs/development/threat-model.md) says what can happen all the same, and its [audit](docs/audit/2026-12-31-audit.md) says what was found before the release, and what is left
- Everything in `lib/` is locked by its hash (`cyrius.lock`)
