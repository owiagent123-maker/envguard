"""Secret detection patterns."""
import re

PATTERNS = {
    'openai_key': r'sk-[a-zA-Z0-9]{20,}',
    'github_pat': r'ghp_[a-zA-Z0-9]{36}',
    'aws_key': r'AKIA[0-9A-Z]{16}',
    'slack_token': r'xox[bpas]-[a-zA-Z0-9-]+',
    'private_key': r'-----BEGIN (?:RSA|EC|DSA|OPENSSH) PRIVATE KEY-----',
    'generic_secret': r'(?:password|secret|token)\s*[=:]\s*[^\s]{8,}',
}

def scan_value(name: str, value: str) -> list[dict]:
    """Scan a value for potential secret patterns."""
    findings = []
    combined = f"{name}={value}"
    for pattern_name, pattern in PATTERNS.items():
        if re.search(pattern, combined, re.IGNORECASE):
            findings.append({'type': pattern_name, 'var': name, 'severity': 'high'})
    return findings
