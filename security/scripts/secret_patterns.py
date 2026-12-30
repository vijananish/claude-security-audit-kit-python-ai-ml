"""Shared secret detection + masking. Standard library only.

Used by:
  - security/scripts/redact.py         (pipe filter for scanner / git output)
  - .claude/hooks/scan_written_file.py (PostToolUse check on reports & edits)
  - .claude/hooks/guard_secrets.py     (secret-file path rules)
"""
from __future__ import annotations

import re
from dataclasses import dataclass

# --------------------------------------------------------------------------- #
# Secret FILE rules (paths Claude must never read)
# --------------------------------------------------------------------------- #
ALLOWED_TEMPLATE_SUFFIXES = (".example", ".sample", ".template", ".dist", ".tmpl")

SECRET_FILE_REGEX = re.compile(
    r"""(?ix)
    (^|[/\\\s'"=])(
        \.env(\.[\w.-]+)?            |   # .env, .env.prod, .env.local
        [\w.-]*\.(pem|key|p12|pfx|jks|keystore|kdbx|ppk|asc|gpg) |
        id_(rsa|dsa|ecdsa|ed25519)(\.pub)? |
        credentials(\.json)?         |
        service[-_]?account[\w.-]*\.json |
        [\w.-]*secrets?\.(ya?ml|json|toml|ini|env) |
        \.envrc | \.netrc | \.pgpass | \.pypirc | \.npmrc | \.git-credentials |
        terraform\.tfstate(\.backup)? | [\w.-]*\.tfvars |
        \.kube/config | \.docker/config\.json | \.git/config |
        \.bash_history | \.zsh_history | \.python_history
    )($|[\s'";|&)])                     # must END the path segment (a file, not a directory)
    |
    (^|[/\\\s'"=~])(\.aws|\.ssh|\.gnupg)(/|$|[\s'";|&)])   # whole secret directories
    """
)


def _token(m: re.Match) -> str:
    return m.group(2) or m.group(5) or ""


def is_secret_path(path: str) -> bool:
    """True if *path* points at a file Claude must not read."""
    if not path:
        return False
    p = path.strip()
    low = p.lower()
    if low.endswith(ALLOWED_TEMPLATE_SUFFIXES):
        return False
    # match against the basename and the full path
    candidate = " " + p + " "
    return bool(SECRET_FILE_REGEX.search(candidate))


def command_mentions_secret_path(cmd: str) -> bool:
    """True if a shell command references a secret file (ignores template files)."""
    for m in SECRET_FILE_REGEX.finditer(" " + cmd + " "):
        token = _token(m)
        tail = ""
        if any(token.lower().endswith(s) for s in ALLOWED_TEMPLATE_SUFFIXES):
            continue
        if any(tail.startswith(s[1:]) for s in ALLOWED_TEMPLATE_SUFFIXES):
            continue
        return True
    return False


# --------------------------------------------------------------------------- #
# Secret VALUE patterns
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Rule:
    name: str
    regex: re.Pattern
    group: int = 0  # which group holds the secret value


RULES: list[Rule] = [
    Rule("private_key_block", re.compile(
        r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z0-9 ]*PRIVATE KEY-----")),
    Rule("anthropic_key", re.compile(r"\bsk-ant-[A-Za-z0-9_\-]{20,}")),
    Rule("openai_key", re.compile(r"\bsk-(?:proj-|svcacct-)?[A-Za-z0-9_\-]{20,}")),
    Rule("aws_access_key_id", re.compile(r"\b(?:AKIA|ASIA|AGPA|AIDA|AROA)[0-9A-Z]{16}\b")),
    Rule("aws_secret_key", re.compile(
        r"(?i)aws.{0,25}(?:secret|sk).{0,25}?['\"]([A-Za-z0-9/+=]{40})['\"]"), 1),
    Rule("github_token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})")),
    Rule("gitlab_token", re.compile(r"\bglpat-[A-Za-z0-9_\-]{20,}")),
    Rule("slack_token", re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{10,}")),
    Rule("slack_webhook", re.compile(r"https://hooks\.slack\.com/services/[A-Za-z0-9/]{20,}")),
    Rule("google_api_key", re.compile(r"\bAIza[0-9A-Za-z\-_]{35}\b")),
    Rule("stripe_key", re.compile(r"\b(?:sk|rk|pk)_(?:live|test)_[0-9A-Za-z]{16,}")),
    Rule("huggingface_token", re.compile(r"\bhf_[A-Za-z0-9]{30,}")),
    Rule("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")),
    Rule("url_credentials", re.compile(
        r"\b[a-z][a-z0-9+.\-]*://[^:/\s'\"@]+:([^@/\s'\"]{3,})@"), 1),
    Rule("bearer_token", re.compile(
        r"(?i)bearer\s+([A-Za-z0-9._\-~+/]{16,}=*)"), 1),
    Rule("generic_assignment", re.compile(
        r"""(?ix)
        \b[\w-]*(?:password|passwd|pwd|secret|token|api[_-]?key|apikey|access[_-]?key|
                  private[_-]?key|client[_-]?secret|auth[_-]?key|signing[_-]?key)[\w-]*
        ['"]?\s*(?:=|:|=>)\s*
        (['"])([^'"\s]{8,})\1
        """), 2),
]

PLACEHOLDER_HINTS = (
    "****", "redacted", "changeme", "change_me", "your_", "your-", "<", "${", "{{",
    "xxx", "example", "dummy", "placeholder", "sample", "test", "fake", "todo",
    "environ", "getenv", "settings.", "config.", "none", "null",
)


def _looks_placeholder(value: str) -> bool:
    low = value.lower()
    return any(h in low for h in PLACEHOLDER_HINTS)


# Only well-known key formats keep a 4-char prefix (it identifies the provider,
# e.g. "sk-a", "AKIA", "ghp_"). Passwords and generic values show nothing.
PREFIX_SAFE = {
    "anthropic_key", "openai_key", "aws_access_key_id", "github_token", "gitlab_token",
    "slack_token", "google_api_key", "stripe_key", "huggingface_token",
}


def mask(value: str, kind: str = "secret") -> str:
    n = len(value)
    prefix = value[:4] if (kind in PREFIX_SAFE and n >= 12) else ""
    return f"{prefix}****[REDACTED:{kind} len={n}]"


@dataclass
class Hit:
    rule: str
    line: int
    masked: str


def find_secrets(text: str) -> list[Hit]:
    hits: list[Hit] = []
    for rule in RULES:
        for m in rule.regex.finditer(text):
            value = m.group(rule.group)
            if not value or _looks_placeholder(value):
                continue
            line = text.count("\n", 0, m.start()) + 1
            hits.append(Hit(rule.name, line, mask(value, rule.name)))
    return hits


def redact(text: str) -> str:
    for rule in RULES:
        def _sub(m: re.Match, rule: Rule = rule) -> str:
            value = m.group(rule.group)
            if not value or _looks_placeholder(value):
                return m.group(0)
            if rule.group == 0:
                return mask(value, rule.name)
            start, end = m.span(rule.group)
            s0 = m.start()
            whole = m.group(0)
            return whole[: start - s0] + mask(value, rule.name) + whole[end - s0 :]
        text = rule.regex.sub(_sub, text)
    return text
