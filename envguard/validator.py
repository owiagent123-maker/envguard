"""Core validation logic for .env files."""
import re
from pathlib import Path
from dataclasses import dataclass, field

SECRET_PATTERNS = [
    (r'(?:api[_-]?key|secret|token|password|passwd|auth)[\s]*[=:]\s*\S+', 'Possible secret value'),
    (r'sk-[a-zA-Z0-9]{20,}', 'OpenAI-style API key'),
    (r'ghp_[a-zA-Z0-9]{36}', 'GitHub PAT'),
    (r'AKIA[0-9A-Z]{16}', 'AWS Access Key'),
    (r'(?:xox[bpas]-[a-zA-Z0-9-]+)', 'Slack token'),
]

TYPE_PATTERNS = {
    'number': r'^-?\d+(\.\d+)?$',
    'boolean': r'^(true|false|yes|no|0|1)$',
    'url': r'^https?://\S+$',
    'email': r'^[^@\s]+@[^@\s]+\.[^@\s]+$',
    'quoted': r'^["\'].*["\']$',
}

@dataclass
class EnvVar:
    name: str
    value: str
    line: int
    required: bool = True
    expected_type: str = 'string'
    default: str = ''

@dataclass
class ValidationResult:
    missing: list = field(default_factory=list)
    extra: list = field(default_factory=list)
    secrets: list = field(default_factory=list)
    type_mismatches: list = field(default_factory=list)
    empty: list = field(default_factory=list)

def parse_env(path: Path) -> dict[str, EnvVar]:
    """Parse a .env file into a dict of EnvVar."""
    result = {}
    if not path.exists():
        return result
    for i, line in enumerate(path.read_text().splitlines(), 1):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        match = re.match(r'^export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*[=:]\s*(.*)', line)
        if match:
            name = match.group(1)
            value = match.group(2).strip().strip('"').strip("'")
            result[name] = EnvVar(name=name, value=value, line=i)
    return result

def parse_env_example(path: Path) -> dict[str, EnvVar]:
    """Parse .env.example with optional type annotations (# type: number)."""
    result = {}
    if not path.exists():
        return result
    lines = path.read_text().splitlines()
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith('#'):
            # Check for type annotation in comments
            type_match = re.search(r'#\s*type:\s*(\w+)', stripped)
            if type_match and i > 0:
                for var in reversed(list(result.values())):
                    if var.expected_type == 'string':
                        var.expected_type = type_match.group(1)
                        break
            continue
        match = re.match(r'^export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*[=:]\s*(.*)', stripped)
        if match:
            name = match.group(1)
            value = match.group(2).strip().strip('"').strip("'")
            required = not (value.startswith('[') and value.endswith(']'))
            default = value.strip('[]') if not required else ''
            result[name] = EnvVar(name=name, value=value, line=i, required=required, default=default)
    return result

def validate(example_path: Path, env_path: Path) -> ValidationResult:
    """Compare .env against .env.example."""
    example = parse_env_example(example_path)
    env = parse_env(env_path)
    result = ValidationResult()

    for name, var in example.items():
        if name not in env:
            if var.required:
                result.missing.append(name)
        elif not env[name].value:
            result.empty.append(name)

    for name, var in env.items():
        if name not in example:
            result.extra.append(name)
        # Check for secrets
        for pattern, desc in SECRET_PATTERNS:
            if re.search(pattern, f"{name}={var.value}", re.IGNORECASE):
                result.secrets.append((name, desc))
                break

    return result
