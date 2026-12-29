"""PII masking, output validation, guardrails and dependency failures (no AWS needed)."""

import io
import json

import pytest

from app.redaction import redact
from app.triage import triage
from app.validation import Rejected, validate_summary

CONFIG = {"endpoint": "e", "model_id": "m", "guardrail_id": "g",
          "guardrail_version": "1", "minimum_score": 0.30}
GOOD = {"title": "Login returns 500", "summary": "The login API fails.",
        "steps_to_reproduce": [], "severity": "high"}
SECRETS = ["nimal.perera@example.com", "+94 71 234 5678", "10.0.12.7",
           "Sup3rSecret!", "AKIAIOSFODNN7EXAMPLE"]
MESSAGE = ("Login fails. Mail {}, call {}, server {}, password={} key {}").format(*SECRETS)


class SageMaker:
    def __init__(self, score=0.9, error=None):
        self.score, self.error, self.sent = score, error, ""

    def invoke_endpoint(self, **kwargs):
        if self.error:
            raise self.error
        self.sent = kwargs["Body"].decode()
        body = {"category": "backend", "score": self.score, "modelVersion": "v1"}
        return {"Body": io.BytesIO(json.dumps(body).encode())}


class Bedrock:
    def __init__(self, reply=GOOD, stop="end_turn", error=None, trace=None):
        self.reply, self.stop, self.error, self.trace = reply, stop, error, trace
        self.sent = ""

    def converse(self, **kwargs):
        if self.error:
            raise self.error
        self.sent = json.dumps(kwargs)
        text = self.reply if isinstance(self.reply, str) else json.dumps(self.reply)
        return {"stopReason": self.stop, "trace": self.trace or {},
                "output": {"message": {"content": [{"text": text}]}}}


def run(sagemaker=None, bedrock=None, message=MESSAGE):
    return triage(message, runtime=sagemaker or SageMaker(),
                  bedrock=bedrock or Bedrock(), config=CONFIG)


def test_secrets_never_reach_either_model_or_the_ticket():
    sagemaker, bedrock = SageMaker(), Bedrock()
    ticket = run(sagemaker, bedrock)
    for secret in SECRETS:
        assert secret not in sagemaker.sent + bedrock.sent + json.dumps(ticket)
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
    ticket = run(bedrock=Bedrock(reply))
    assert ticket["summary"] is None and ticket["summaryStatus"] == "withheld"
    assert ticket["needsHumanReview"]


def test_guardrail_block_is_withheld():
    trace = {"guardrail": {"inputAssessment": {"g": {"contentPolicy": {
        "filters": [{"type": "PROMPT_ATTACK", "action": "BLOCKED"}]}}}}}
    ticket = run(bedrock=Bedrock("Blocked.", "guardrail_intervened", trace=trace))
    assert ticket["summaryStatus"] == "withheld"


def test_guardrail_masking_alone_is_accepted():
    trace = {"guardrail": {"inputAssessment": {"g": {"sensitiveInformationPolicy": {
        "piiEntities": [{"type": "NAME", "action": "ANONYMIZED"}]}}}}}
    assert run(bedrock=Bedrock(GOOD, "guardrail_intervened", trace=trace))["summaryStatus"] == "ok"


def test_truncated_reply_is_withheld():
    assert run(bedrock=Bedrock(stop="max_tokens"))["summaryStatus"] == "withheld"


def test_foundation_model_outage_keeps_the_routing():
    ticket = run(bedrock=Bedrock(error=TimeoutError()))
    assert ticket["team"] == "backend" and ticket["summaryStatus"] == "unavailable"
    assert ticket["needsHumanReview"]


def test_classifier_outage_goes_to_manual_triage():
    ticket = run(SageMaker(error=ConnectionError()))
    assert ticket["team"] == "manual_triage" and ticket["needsHumanReview"]


def test_low_confidence_goes_to_manual_triage():
    assert run(SageMaker(score=0.2))["team"] == "manual_triage"


@pytest.mark.parametrize("message", ["", "   ", 42, "x" * 4001])
def test_invalid_input_is_refused(message):
    with pytest.raises(ValueError):
        run(message=message)


def test_fenced_json_is_accepted():
    assert validate_summary(f"```json\n{json.dumps(GOOD)}\n```") == GOOD
    with pytest.raises(Rejected):
        validate_summary("[]")
