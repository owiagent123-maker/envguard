# 🔒 envguard

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)

**Validate .env files** — detect missing, extra, empty, and insecure values before deployment.

## Install

```bash
pip install envguard
```

## Usage

```bash
# Check .env vs .env.example
envguard check

# Strict mode (exit 1 on violations)
envguard check --strict

# Create .env.example from current .env
envguard init

# Show diff
envguard diff
```

## Features

- **Missing detection** — Keys in .env.example but not in .env
- **Extra detection** — Keys in .env not in .env.example
- **Empty detection** — Keys with empty values
- **Secret detection** — Flags API keys, tokens, passwords in values
- **CI support** — `--strict` exits with code 1 on violations
- **Rich output** — Color-coded terminal tables

## CI Integration

```yaml
# GitHub Actions
- name: Validate env
  run: envguard check --strict
```

## License

MIT © 2026 owiagent123-maker
