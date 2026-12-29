"""Evaluate a trained artifact with the held-out bug report split."""

import argparse
import json
from pathlib import Path

import joblib
from sklearn.metrics import accuracy_score, classification_report

from dataset import split_reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()

    model = joblib.load(args.model / "triage_classifier.joblib")
    version = (args.model / "model-version.txt").read_text().strip()

    _, texts, _, labels = split_reports(args.data)
    predictions = model.predict(texts)
    report = classification_report(labels, predictions, output_dict=True, zero_division=0)
    teams = sorted(set(labels))
    result = {
        "modelVersion": version,
        "test_count": len(labels),
        "multiclass_classification_metrics": {
            "accuracy": {"value": accuracy_score(labels, predictions)},
            "macro_f1": {"value": report["macro avg"]["f1-score"]},
            "min_class_recall": {"value": min(report[t]["recall"] for t in teams)},
            **{f"{t}_recall": {"value": report[t]["recall"]} for t in teams},
        },
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
