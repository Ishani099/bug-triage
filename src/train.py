from pathlib import Path
import os
import sys
import joblib
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix

from dataset import split_reports

ROOT = Path(__file__).resolve().parents[1]
data_path = Path(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("WORKSHOP_DATA_PATH", ROOT / "data/bug_reports.csv"))
X_train, X_test, y_train, y_test = split_reports(data_path)

model = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1, 2), stop_words="english", sublinear_tf=True)),
    ("classifier", LogisticRegression(max_iter=1000, random_state=42)),
])
model.fit(X_train, y_train)
if os.environ.get("WORKSHOP_EVALUATE_SEPARATELY") != "true":
    predictions = model.predict(X_test)
    print(f"Train: {len(X_train)} | Test: {len(X_test)}")
    print(classification_report(y_test, predictions, zero_division=0))
    print("Confusion matrix (labels sorted alphabetically):")
    print(model.classes_)
    print(confusion_matrix(y_test, predictions, labels=model.classes_))

model_dir = Path(sys.argv[2] if len(sys.argv) > 2 else os.environ.get("WORKSHOP_MODEL_DIR", ROOT / "artifacts"))
artifact = model_dir / "triage_classifier.joblib"
artifact.parent.mkdir(parents=True, exist_ok=True)
joblib.dump(model, artifact)
if version := os.environ.get("WORKSHOP_MODEL_VERSION"):
    (model_dir / "model-version.txt").write_text(f"{version}\n", encoding="utf-8")
print(f"Saved model to: {artifact}")
