"""Local, deterministic masking. Runs before any text leaves the application."""

import re


def _luhn(number):
    digits = [int(c) for c in number if c.isdigit()]
    total = 0
    for i, d in enumerate(reversed(digits)):
        if i % 2:
            d = d * 2 - 9 if d > 4 else d * 2
        total += d
    return total % 10 == 0


# Order matters: secrets and long tokens are masked before shorter number patterns.
PATTERNS = [
    ("PRIVATE_KEY", r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)"),
    ("JWT", r"\beyJ[\w-]{5,}\.[\w-]{5,}\.[\w-]{5,}"),
    ("AWS_ACCESS_KEY", r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    ("GITHUB_TOKEN", r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,})"),
    ("URL_CREDENTIALS", r"(?<=://)[^/\s:@]+:[^/\s@]+(?=@)"),
    ("BEARER_TOKEN", r"(?i)\bbearer\s+[\w.~+/=-]{8,}"),
    ("SECRET", r"(?i)\b(?:password|passwd|pwd|secret|token|api[_-]?key)\b\s*(?:is\s+|[:=]\s*)[\"']?[^\s\"',;]+"),
    ("EMAIL", r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"),
    ("CARD", r"\b(?:\d[ -]?){12,18}\d\b"),
    ("PHONE", r"(?<![\w.])(?:\+94[ -]?|0)7\d[ -]?\d{3}[ -]?\d{4}\b|(?<![\w.])\+\d{1,3}(?:[ -]?\d{2,4}){2,4}\b"),
    ("NATIONAL_ID", r"\b(?:\d{9}[VvXx]|\d{12})\b"),
    ("IP_ADDRESS", r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b"),
]


def redact(text):
    """Return (masked_text, sorted list of the kinds that were found)."""
    found = set()
    for kind, pattern in PATTERNS:
        def mask(match, kind=kind):
            if kind == "CARD" and not _luhn(match.group()):
                return match.group()
            found.add(kind)
            return f"[{kind}]"
        text = re.sub(pattern, mask, text, flags=re.DOTALL)
    return text, sorted(found)
