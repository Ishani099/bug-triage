"""Apply the release gate inside the pipeline and register only a passing model."""

import argparse
import json
from pathlib import Path
import sys

from gate import check

MODEL_NAME = "bug-triage"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--min-macro-f1", type=float, required=True)
    parser.add_argument("--min-class-recall", type=float, required=True)
    args = parser.parse_args()

    report = json.loads(args.report.read_text())
    thresholds = {"macro_f1": args.min_macro_f1, "min_class_recall": args.min_class_recall}
    failures = check(report, thresholds)
    if failures:
        sys.exit("GATE FAILED, model not registered: " + "; ".join(failures))

    import mlflow  # only available inside the Azure ML environment

    metrics = report["multiclass_classification_metrics"]
    with mlflow.start_run() as run:
        mlflow.log_metrics({name: value["value"] for name, value in metrics.items()})
        mlflow.log_artifacts(str(args.model), artifact_path="triage_model")
        mlflow.log_artifact(str(args.report), artifact_path="evaluation")
        registered = mlflow.register_model(
            f"runs:/{run.info.run_id}/triage_model", MODEL_NAME,
            tags={"approval": "Pending",
                  "macro_f1": f"{metrics['macro_f1']['value']:.3f}",
                  "min_class_recall": f"{metrics['min_class_recall']['value']:.3f}"},
        )
    print(f"GATE PASSED. Registered {MODEL_NAME} version {registered.version}")


if __name__ == "__main__":
    main()
