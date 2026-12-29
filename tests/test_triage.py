"""PII masking, output validation, guardrails and dependency failures (no AWS needed)."""

import json

import pytest

from app.azure_ai import HttpError
from app.redaction import redact
from app.triage import triage
from app.validation import Rejected, validate_summary

CONFIG = {"ml_url": "https://ml/score", "ml_key": "k", "ai_endpoint": "https://ai",
          "ai_key": "k", "model": "m", "minimum_score": 0.30, "prompt_shield": True}
GOOD = {"title": "Login returns 500", "summary": "The login API fails.",
        "steps_to_reproduce": [], "severity": "high"}
SECRETS = ["Nimal Perera", "nimal.perera@example.com", "+94 71 234 5678", "10.0.12.7",
           "Sup3rSecret!", "AKIAIOSFODNN7EXAMPLE"]
MESSAGE = ("I am {}. Login fails. Mail {}, call {}, server {}, password={} key {}").format(*SECRETS)


class Azure:
    """Fake of all four HTTP calls."""

    def __init__(self, score=0.9, reply=GOOD, finish="stop", attack=False, fail=None, error=None):
        self.score, self.reply, self.finish, self.attack = score, reply, finish, attack
        self.fail, self.error, self.sent = fail, error or TimeoutError(), {}

    def __call__(self, url, headers, body):
        step = next(s for s in ("language", "score", "shieldPrompt", "chat") if s in url)
        self.sent[step] = json.dumps(body)
        if step == self.fail:
            raise self.error
        if step == "language":
            text = body["analysisInput"]["documents"][0]["text"]
            start = text.find("Nimal Perera")
            names = [] if start < 0 else [{"text": "Nimal Perera", "offset": start, "length": 12}]
            return {"results": {"documents": [{"entities": names}]}}
        if step == "score":
            return {"category": "backend", "score": self.score, "modelVersion": "bug-triage:1"}
        if step == "shieldPrompt":
            return {"userPromptAnalysis": {"attackDetected": self.attack}}
        text = self.reply if isinstance(self.reply, str) else json.dumps(self.reply)
        return {"choices": [{"finish_reason": self.finish, "message": {"content": text}}]}


def run(azure=None, message=MESSAGE):
    return triage(message, config=CONFIG, send=azure or Azure())


def test_secrets_and_names_never_reach_the_models_or_the_ticket():
    azure = Azure()
    ticket = run(azure)
    seen = azure.sent["score"] + azure.sent["shieldPrompt"] + azure.sent["chat"]
    for secret in SECRETS:
        assert secret not in seen + json.dumps(ticket)
    for secret in SECRETS[1:]:  # secrets are masked locally, before the first call
        assert secret not in azure.sent["language"]
    assert ticket["summaryStatus"] == "ok" and ticket["team"] == "backend"


def test_ordinary_text_is_not_masked():
    text = "Error 500 after upgrading to version 3.2.1 on 2026-12-29, the token expires early"
    assert redact(text) == (text, [])


@pytest.mark.parametrize("reply", [
    "Sure! Here is your ticket.",
    {**GOOD, "extra": 1},
    {**GOOD, "severity": "urgent"},
    {**GOOD, "summary": "Run rm -rf / on the server"},
    {**GOOD, "summary": "See https://evil.example/fix"},
    {**GOOD, "summary": "Contact a@b.com"},
    {**GOOD, "steps_to_reproduce": "open the page"},
])
def test_bad_model_output_is_withheld(reply):
    ticket = run(Azure(reply=reply))
    assert ticket["summary"] is None and ticket["summaryStatus"] == "withheld"
    assert ticket["needsHumanReview"]


def test_prompt_attack_is_withheld_before_the_model_is_called():
    azure = Azure(attack=True)
    assert run(azure)["summaryStatus"] == "withheld"
    assert "chat" not in azure.sent


def test_content_filter_block_on_input_is_withheld():
    azure = Azure(fail="chat", error=HttpError(400, "content_filter"))
    assert run(azure)["summaryStatus"] == "withheld"


@pytest.mark.parametrize("finish", ["content_filter", "length"])
def test_filtered_or_truncated_reply_is_withheld(finish):
    assert run(Azure(finish=finish))["summaryStatus"] == "withheld"


def test_foundation_model_outage_keeps_the_routing():
    ticket = run(Azure(fail="chat"))
    assert ticket["team"] == "backend" and ticket["summaryStatus"] == "unavailable"
    assert ticket["needsHumanReview"]


def test_classifier_outage_goes_to_manual_triage():
    ticket = run(Azure(fail="score"))
    assert ticket["team"] == "manual_triage" and ticket["needsHumanReview"]


def test_name_masking_outage_fails_closed():
    azure = Azure(fail="language")
    ticket = run(azure)
    assert ticket["summaryStatus"] == "withheld" and ticket["redactedReport"] is None
    assert "chat" not in azure.sent


def test_low_confidence_goes_to_manual_triage():
    assert run(Azure(score=0.2))["team"] == "manual_triage"


@pytest.mark.parametrize("message", ["", "   ", 42, "x" * 4001])
def test_invalid_input_is_refused(message):
    with pytest.raises(ValueError):
        run(message=message)


def test_fenced_json_is_accepted():
    assert validate_summary(f"```json\n{json.dumps(GOOD)}\n```") == GOOD
    with pytest.raises(Rejected):
        validate_summary("[]")
