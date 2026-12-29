"""Release criteria: the single source of truth for the registration gate."""

# macro-F1 weighs all four teams equally. The per-class floor stops one weak
# team from hiding behind a good average.
THRESHOLDS = {"macro_f1": 0.75, "min_class_recall": 0.65}


def check(report, thresholds=THRESHOLDS):
    """Return a list of failures. An empty list means the model may be registered."""
    metrics = report["multiclass_classification_metrics"]
    return [
        f"{name} {metrics[name]['value']:.3f} is below {minimum:.2f}"
        for name, minimum in thresholds.items()
        if not metrics[name]["value"] >= minimum
    ]
