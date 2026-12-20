import os
import joblib
import pandas as pd

from src.detector import scan
from src.features import extract_features, FEATURE_NAMES

MODEL_PATH = "output/model.pkl"
_model = None


def get_model():
    """Modeli ilk kullanimda bir kez yukler. Model yoksa None doner."""
    global _model
    if _model is None and os.path.exists(MODEL_PATH):
        _model = joblib.load(MODEL_PATH)
    return _model


def ml_predict(req):
    """Istek icin ML tahmini yapar. Model yoksa NORMAL kabul eder."""
    model = get_model()
    if model is None:
        return "NORMAL"
    X = pd.DataFrame([extract_features(req)], columns=FEATURE_NAMES)
    return model.predict(X)[0]


def decide(req, ml_prediction=None):
    """Imza sonuclari ve ML tahmininden nihai karari uretir."""
    matches = scan(req)
    if ml_prediction is None:
        ml_prediction = ml_predict(req)

    if matches:
        ids = ", ".join(m["signature_id"] for m in matches)
        decision = "BLOCK"
        reason = f"Saldiri imzasi eslesti: {ids}"
    elif ml_prediction == "ATTACK":
        decision = "REVIEW"
        reason = "Imza eslesmedi ama ML modeli ATTACK tahmin etti"
    else:
        decision = "ALLOW"
        reason = "Imza eslesmedi ve ML modeli NORMAL tahmin etti"

    return {
        "decision": decision,
        "signature_matches": matches,
        "ml_prediction": ml_prediction,
        "reason": reason,
    }


if __name__ == "__main__":
    ornekler = [
        {"method": "GET", "path": "/tienda1/index.jsp", "query": "", "body": ""},
        {"method": "GET", "path": "/urun.jsp", "query": "id=1%27+OR+1%3D1--", "body": ""},
        {"method": "POST", "path": "/tienda1/miembros/editar.jsp", "query": "",
         "body": "modo=registro&login=marjan&password=ce16esi4a9&nombre=Rene%E9&apellidos=Pi%F1ol+"},
    ]
    for r in ornekler:
        res = decide(r)
        print(res["decision"], "|", res["ml_prediction"], "|", res["reason"])