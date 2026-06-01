"""Validate .env files against .env.example."""
import os, re
from pathlib import Path
from typing import Optional

SECRET_PATTERNS = [
    (r'(?:api[_-]?key|secret|token|password|passwd|pwd)\s*=', 'Potential secret value'),
    (r'sk-[a-zA-Z0-9]{20,}', 'OpenAI-style API key'),
    (r'ghp_[a-zA-Z0-9]{36}', 'GitHub PAT'),
    (r'xoxb-[0-9]{10,}', 'Slack bot token'),
    (r'AKIA[0-9A-Z]{16}', 'AWS access key'),
    (r'(?:eyJ[a-zA-Z0-9_-]+\.){2}', 'JWT token'),
]

TYPE_PATTERNS = {
    'number': r'^\d+(\.\d+)?$',
    'boolean': r'^(true|false|yes|no|0|1)$',
    'url': r'^https?://',
    'email': r'^[^@]+@[^@]+\.[^@]+$',
}

def parse_env(content: str) -> dict[str, dict]:
    result = {}
    for line in content.splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        if '=' not in line:
            continue
        key, _, value = line.partition('=')
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        result[key] = {'value': value, 'empty': len(value) == 0}
    return result

def load_env_file(path: str) -> Optional[dict]:
    p = Path(path)
    if not p.exists():
        return None
    return parse_env(p.read_text())

class ValidationResult:
    def __init__(self):
        self.missing: list[str] = []
        self.extra: list[str] = []
        self.empty: list[str] = []
        self.secrets: list[tuple[str, str]] = []
        self.warnings: list[str] = []

    @property
    def ok(self) -> bool:
        return len(self.missing) == 0 and len(self.secrets) == 0

    @property
    def score(self) -> int:
        total = len(self.missing) + len(self.extra) + len(self.empty) + len(self.secrets) + len(self.warnings)
        return max(0, 100 - total * 5)

def validate(env_path: str = '.env', example_path: str = '.env.example') -> ValidationResult:
    result = ValidationResult()
    example = load_env_file(example_path)
    env = load_env_file(env_path)

    if example is None:
        result.warnings.append(f'No {example_path} found')
        return result
    if env is None:
        result.missing = list(example.keys())
        return result

    # Missing keys
    for key in example:
        if key not in env:
            result.missing.append(key)

    # Extra keys
    for key in env:
        if key not in example:
            result.extra.append(key)

    # Empty values
    for key, info in env.items():
        if info['empty']:
            result.empty.append(key)

    # Secret detection
    for key, info in env.items():
        val = info['value']
        for pattern, desc in SECRET_PATTERNS:
            if re.search(pattern, f'{key}={val}', re.IGNORECASE):
                result.secrets.append((key, desc))
                break

    return result
