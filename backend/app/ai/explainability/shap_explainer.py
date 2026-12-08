"""
SHAP explanations (sections 37-39). Uses TreeExplainer against the exact
booster + exact feature vector that produced the prediction — never fabricated.
Sign/impact language follows section 39: "contributed positively/negatively
to this prediction", never a causal claim.
"""
import numpy as np
import shap
import xgboost as xgb

from app.ai.models.manager import LoadedModel


def explain_prediction(model: LoadedModel, features: dict, top_k: int = 5) -> dict:
    vector = np.array([[features[f] for f in model.feature_list]], dtype=float)

    explainer = shap.TreeExplainer(model.booster)
    shap_values = explainer.shap_values(xgb.DMatrix(vector, feature_names=model.feature_list))

    # For multiclass models shap_values is a list per class; explain the predicted class only.
    if isinstance(shap_values, list):
        # Caller is expected to pass the row for the already-chosen predicted class index
        # via features['__predicted_class_index__'] when using a classifier.
        class_idx = int(features.get("__predicted_class_index__", 0))
        row = shap_values[class_idx][0]
    else:
        row = shap_values[0]

    contributions = []
    for name, value, shap_val in zip(model.feature_list, vector[0], row):
        contributions.append({
            "feature": name,
            "value": float(value),
            "shap_value": float(shap_val),
            "impact": "positive" if shap_val >= 0 else "negative",
        })

    contributions.sort(key=lambda c: abs(c["shap_value"]), reverse=True)
    positive = [c for c in contributions if c["impact"] == "positive"][:top_k]
    negative = [c for c in contributions if c["impact"] == "negative"][:top_k]

    return {"positive": positive, "negative": negative, "all_ranked": contributions}
