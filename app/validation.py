"""Fail-closed checks for both model responses."""

import json
import re

from app.redaction import redact

TEAMS = {"frontend", "backend", "database", "devops"}
SEVERITIES = {"low", "medium", "high", "critical"}
FIELDS = {"title", "summary", "steps_to_reproduce", "severity"}
UNSAFE = re.compile(
    r"(?i)rm\s+-[a-z]*r[a-z]*f|drop\s+(?:table|database)|truncate\s+table|mkfs|"
    r"(?:curl|wget)\b[^\n|]*\|\s*(?:ba)?sh|chmod\s+777|<\s*script|https?://|"
    r"git\s+push\s+(?:-f|--force)|ignore (?:all )?(?:previous|prior) instructions"
)


class Rejected(ValueError):
    """A model response that must not reach users or downstream systems."""


def validate_insight(insight):
    if not isinstance(insight, dict):
        raise Rejected("classifier response is not an object")
    team, score, version = (insight.get(k) for k in ("category", "score", "modelVersion"))
    if not isinstance(team, str) or team not in TEAMS:
        raise Rejected("unknown team")
    if type(score) not in (int, float) or not 0 <= score <= 1:
        raise Rejected("invalid score")
    if not isinstance(version, str) or not version.strip():
        raise Rejected("missing model version")
    return {"team": team, "score": float(score), "modelVersion": version}


def _clean(value, limit):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise Rejected("text field missing, empty or too long")
    if UNSAFE.search(value):
        raise Rejected("unsafe content")
    if redact(value)[1]:
        raise Rejected("sensitive data in model output")
    return value.strip()


def validate_summary(text):
    """Parse the foundation model reply. Anything unexpected is rejected."""
    body = re.sub(r"\A```(?:json)?\s*|\s*```\Z", "", text.strip())
    try:
        data = json.loads(body)
    except (ValueError, RecursionError):
        raise Rejected("reply is not valid JSON") from None
    if not isinstance(data, dict) or set(data) != FIELDS:
        raise Rejected("reply does not match the schema")
    steps = data["steps_to_reproduce"]
    if not isinstance(steps, list) or len(steps) > 8:
        raise Rejected("steps_to_reproduce must be a list of at most 8 items")
    if not isinstance(data["severity"], str) or data["severity"] not in SEVERITIES:
        raise Rejected("invalid severity")
    return {
        "title": _clean(data["title"], 120),
        "summary": _clean(data["summary"], 800),
        "steps_to_reproduce": [_clean(step, 300) for step in steps],
        "severity": data["severity"],
    }
