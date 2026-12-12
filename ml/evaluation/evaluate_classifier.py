"""Classification evaluation (section 34): accuracy/precision/recall/F1/confusion matrix."""
import numpy as np
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix, classification_report


def evaluate(y_true, y_pred, class_names):
    accuracy = accuracy_score(y_true, y_pred)
    precision, recall, f1, _ = precision_recall_fscore_support(y_true, y_pred, average="macro", zero_division=0)
    cm = confusion_matrix(y_true, y_pred, labels=class_names)
    labels = list(class_names)
    report = classification_report(y_true, y_pred, labels=labels, output_dict=True, zero_division=0)
    wanted = {str(l) for l in labels}

    return {
        "accuracy": float(accuracy),
        "precision_macro": float(precision),
        "recall_macro": float(recall),
        "f1_macro": float(f1),
        "confusion_matrix": cm.tolist(),
        "per_class": {k: v for k, v in report.items() if k in wanted},
        "n_test_samples": int(len(y_true)),
    }
