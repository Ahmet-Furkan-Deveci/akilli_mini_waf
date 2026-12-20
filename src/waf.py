from src.detector import scan


def decide(req, ml_prediction="NORMAL"):
    """İmza sonuçları ve ML tahmininden nihai kararı üretir."""
    matches = scan(req)

    if matches:
        ids = ", ".join(m["signature_id"] for m in matches)
        decision = "BLOCK"
        reason = f"Saldırı imzası eşleşti: {ids}"
    elif ml_prediction == "ATTACK":
        decision = "REVIEW"
        reason = "İmza eşleşmedi ama ML modeli ATTACK tahmin etti"
    else:
        decision = "ALLOW"
        reason = "İmza eşleşmedi ve ML modeli NORMAL tahmin etti"

    return {
        "decision": decision,
        "signature_matches": matches,
        "ml_prediction": ml_prediction,
        "reason": reason,
    }


if __name__ == "__main__":
    normal = {"method": "GET", "path": "/index.jsp", "query": "id=5", "body": ""}
    saldiri = {"method": "GET", "path": "/urun.jsp", "query": "id=1%27+OR+1%3D1--", "body": ""}

    print("1)", decide(normal)["decision"], "-", decide(normal)["reason"])
    print("2)", decide(saldiri)["decision"], "-", decide(saldiri)["reason"])
    r = decide(normal, ml_prediction="ATTACK")
    print("3)", r["decision"], "-", r["reason"])