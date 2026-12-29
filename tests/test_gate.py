"""The registration gate, including a model that must be rejected."""

import json
import os
import random
import subprocess
import sys

from sklearn.metrics import classification_report

from conftest import ROOT
from dataset import split_reports
from gate import THRESHOLDS, check

DATA = ROOT / "data/bug_reports.csv"


def report_for(predictions, labels):
    r = classification_report(labels, predictions, output_dict=True, zero_division=0)
    return {"multiclass_classification_metrics": {
        "macro_f1": {"value": r["macro avg"]["f1-score"]},
        "min_class_recall": {"value": min(r[t]["recall"] for t in set(labels))},
    }}


def test_model_trained_on_shuffled_labels_is_rejected():
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline

    x_train, x_test, y_train, y_test = split_reports(DATA)
    random.Random(7).shuffle(y_train)
    bad = make_pipeline(TfidfVectorizer(), LogisticRegression(max_iter=1000)).fit(x_train, y_train)
    failures = check(report_for(bad.predict(x_test), y_test))
    print("REJECTED:", failures)
    assert failures


def test_one_weak_class_is_rejected_despite_a_good_average():
    report = {"multiclass_classification_metrics": {
        "macro_f1": {"value": 0.90}, "min_class_recall": {"value": 0.40}}}
    assert check(report) == ["min_class_recall 0.400 is below 0.65"]


def test_current_model_passes(tmp_path):
    env = {**os.environ, "WORKSHOP_MODEL_DIR": str(tmp_path), "WORKSHOP_MODEL_VERSION": "test",
           "WORKSHOP_DATA_PATH": str(DATA)}
    subprocess.run([sys.executable, ROOT / "src/train.py"], env=env, check=True)
    subprocess.run(["tar", "-czf", tmp_path / "model.tar.gz", "-C", tmp_path,
                    "triage_classifier.joblib", "model-version.txt"], check=True)
    subprocess.run([sys.executable, ROOT / "src/evaluate.py", "--model", tmp_path / "model.tar.gz",
                    "--data", DATA, "--report", tmp_path / "evaluation.json"], check=True)
    assert check(json.loads((tmp_path / "evaluation.json").read_text())) == []


def test_pipeline_definition_uses_the_same_thresholds():
    out = subprocess.run(
        [sys.executable, ROOT / "scripts/pipeline-definition.py", *"abcdefghij"],
        check=True, capture_output=True, text=True).stdout
    definition = json.loads(out)
    assert {p["Name"]: p["DefaultValue"] for p in definition["Parameters"]} == {
        f"Minimum_{k}": v for k, v in THRESHOLDS.items()}
    assert len(definition["Steps"][2]["Arguments"]["Conditions"]) == len(THRESHOLDS)

