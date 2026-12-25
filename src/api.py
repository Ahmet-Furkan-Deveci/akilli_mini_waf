from collections import Counter
from datetime import datetime

from flask import Flask, jsonify, request

from src.waf import decide

app = Flask(__name__)
app.json.sort_keys = False

# Analiz sonuclari uygulama calistigi surece bellekte tutulur
history = []


def parse_input(data):
    """Gelen JSON'u dogrular ve WAF'in bekledigi istek formatina cevirir."""
    if not isinstance(data, dict):
        raise ValueError("Gecerli bir JSON nesnesi gonderin")

    method = data.get("method")
    uri = data.get("uri")
    body = data.get("body") or ""

    if not isinstance(method, str) or not method.strip():
        raise ValueError("method alani zorunlu ve metin olmali")
    if not isinstance(uri, str) or not uri.strip():
        raise ValueError("uri alani zorunlu ve metin olmali")
    if not isinstance(body, str):
        raise ValueError("body alani metin olmali")

    path, _, query = uri.strip().partition("?")
    return {"method": method.strip().upper(), "path": path, "query": query, "body": body}


@app.post("/api/check")
def check():
    """Bir HTTP istegini analiz eder, sonucu kaydeder ve dondurur."""
    try:
        req = parse_input(request.get_json(silent=True))
    except ValueError as err:
        return jsonify({"error": str(err)}), 400

    result = decide(req)
    history.append({
        "id": len(history) + 1,
        "time": datetime.now().isoformat(timespec="seconds"),
        "request": req,
        **result,
    })
    return jsonify(result)


@app.get("/api/alerts")
def alerts():
    """BLOCK ve REVIEW kararlarini alarm olarak listeler."""
    items = [h for h in history if h["decision"] != "ALLOW"]
    return jsonify({"count": len(items), "alerts": items})


@app.get("/api/stats")
def stats():
    """Toplam istek, karar dagilimi ve saldiri turu sayilarini dondurur."""
    decisions = Counter(h["decision"] for h in history)
    attack_types = Counter()
    for h in history:
        # Ayni istekte ayni tur birden fazla eslesirse bir kez sayilir
        attack_types.update({m["attack_type"] for m in h["signature_matches"]})
    return jsonify({
        "total_requests": len(history),
        "decisions": {d: decisions[d] for d in ("ALLOW", "BLOCK", "REVIEW")},
        "attack_types": dict(attack_types),
    })


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)