# Security Policy

## Reporting Vulnerabilities

If you discover a security vulnerability, please report it responsibly:

- Email: security@agnos.dev
- Do NOT open a public issue for security vulnerabilities

## Supported Versions

| Version | Supported |
|---------|-----------|
| 2.0.0   | Yes, once it is released |
| 1.x     | No repairs: 1.1.0 is the last Rust release |
| < 1.0   | No |

## Security Practices

- 1.1.0 is the last Rust release. It gets no repairs; what is found in it is fixed in 2.0.0, which is being ported to Cyrius ([port plan](docs/development/kiran-port-plan.md))
- Its known gaps are listed in the [threat model](docs/development/threat-model.md). The most important: do not run untrusted WASM scripts with it
- 2.0.0 runs scripts in kavach's sandbox outside of the process ([ADR 005](docs/adr/005-cyrius-port.md)), has every safety limit of 1.1.0 (plan §4.2), and fuzzes what comes from outside: scenes, scripts and network messages
- Everything in `lib/` is locked by its hash (`cyrius.lock`)
