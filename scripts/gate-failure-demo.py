"""Local demonstration: a deliberately bad model is refused by the release gate."""

from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sklearn.feature_extraction.text import TfidfVectorizer  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import classification_report  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402

from dataset import split_reports  # noqa: E402
from gate import check  # noqa: E402

x_train, x_test, y_train, y_test = split_reports(
    Path(__file__).resolve().parents[1] / "data/bug_reports.csv")
random.Random(7).shuffle(y_train)  # destroy the link between text and label
model = make_pipeline(TfidfVectorizer(), LogisticRegression(max_iter=1000)).fit(x_train, y_train)
r = classification_report(y_test, model.predict(x_test), output_dict=True, zero_division=0)
failures = check({"multiclass_classification_metrics": {
    "macro_f1": {"value": r["macro avg"]["f1-score"]},
    "min_class_recall": {"value": min(r[t]["recall"] for t in set(y_test))},
}})
for failure in failures:
    print("FAIL:", failure)
print("Gate result:", "REJECTED, not registered" if failures else "PASSED")
sys.exit(1 if failures else 0)
