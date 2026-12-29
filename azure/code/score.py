"""Azure ML scoring entry point. Reuses the classifier contract in serve.py."""

import json
import os
from pathlib import Path

from azureml_inference_server_http.api.aml_response import AMLResponse
import joblib

from serve import classify

model = None


def init():
    global model
    path = next(Path(os.environ["AZUREML_MODEL_DIR"]).rglob("triage_classifier.joblib"))
    model = joblib.load(path)


def run(raw_data):
    try:
        return classify(model, os.environ["MODEL_VERSION"], json.loads(raw_data))
    except ValueError as error:
        return AMLResponse({"error": str(error)}, 400)
