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
    subprocess.run([sys.executable, ROOT / "src/evaluate.py", "--model", tmp_path,
                    "--data", DATA, "--report", tmp_path / "evaluation.json"], check=True)
    assert check(json.loads((tmp_path / "evaluation.json").read_text())) == []


def test_register_step_refuses_a_failing_model(tmp_path):
    report = {"multiclass_classification_metrics": {
        "macro_f1": {"value": 0.50}, "min_class_recall": {"value": 0.30}}}
    (tmp_path / "r.json").write_text(json.dumps(report))
    result = subprocess.run(
        [sys.executable, ROOT / "src/register.py", "--model", tmp_path, "--report",
         tmp_path / "r.json", "--min-macro-f1", "0.75", "--min-class-recall", "0.65"],
        capture_output=True, text=True)
    assert result.returncode != 0 and "not registered" in result.stderr


def test_pipeline_uses_the_same_thresholds():
    pipeline = (ROOT / "azure/pipeline.yml").read_text()
    for name, value in THRESHOLDS.items():
        assert f"  min_{name.removeprefix('min_')}: {value}\n" in pipeline
