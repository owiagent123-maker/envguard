# 🛡️ envguard

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)

**Validate .env files against .env.example** — detect missing, extra, and insecure values before deploy.

## Features

- **Compare** — Find missing and extra variables vs .env.example
- **Secret detection** — Flag API keys, tokens, passwords in values
- **Type validation** — Check number, boolean, url, email types
- **CI-friendly** — Exit code 1 on violations
- **Init** — Auto-generate .env.example from .env

## Install

```bash
pip install envguard
# or from source
git clone https://github.com/owiagent123-maker/envguard.git && cd envguard && pip install -e .
```

## Usage

```bash
# Validate .env against .env.example
envguard check

# Strict mode (fail on extra vars too)
envguard check --strict

# Generate .env.example from .env
envguard init

# Show differences
envguard diff
```

## CI Integration

```yaml
# .github/workflows/env-check.yml
- name: Validate env
  run: envguard check --strict
```

## License

MIT © 2026 owiagent123-maker
