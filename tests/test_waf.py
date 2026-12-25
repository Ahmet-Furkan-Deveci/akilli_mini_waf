import re

import pytest

from src.api import app, history
from src.detector import scan
from src.signatures import SIGNATURES
from src.waf import decide


def make_req(path="/index.jsp", query="", body="", method="GET"):
    return {"method": method, "path": path, "query": query, "body": body}


def ids(req):
    """Istege takilan imzalarin kimliklerini dondurur."""
    return [m["signature_id"] for m in scan(req)]


@pytest.fixture
def client():
    """Her API testi bos bir kayit listesiyle baslar."""
    history.clear()
    return app.test_client()


# 1) Normal istek hicbir imzaya takilmamali
def test_normal_request_is_clean():
    assert ids(make_req(query="id=5&search=laptop")) == []


# 2) SQL Injection
def test_sql_injection_detected():
    assert "SQLI-001" in ids(make_req(query="id=1 union select user, pass from users"))


# 3) XSS (body alaninda, kodlanmis script etiketi)
def test_xss_detected_in_body():
    assert "XSS-001" in ids(make_req(method="POST", body="mesaj=%3Cscript%3Ealert(1)%3C%2Fscript%3E"))


# 4) Path Traversal
def test_path_traversal_detected():
    assert "PT-001" in ids(make_req(query="file=../../etc/passwd"))


# 5) Kodlanmis saldiri ham halde kacar, normalizasyondan sonra yakalanir
def test_encoded_attack_needs_normalization():
    query = "id=1%27+OR+1%3D1--"
    assert not any(sig["regex"].search(query) for sig in SIGNATURES)
    assert "SQLI-002" in ids(make_req(query=query))


# 6) Yanlis alarm: eski kural takiliyordu, yeni kural takilmiyor
def test_false_positive_fixed_after_tuning():
    old_rule = r";\s*(drop|delete|insert|update|truncate)\s+\w+"
    comment = "great product; update me when it is back in stock"
    assert re.search(old_rule, comment)
    assert ids(make_req(method="POST", body="comentario=" + comment)) == []
    # Gercek saldiri hala yakalaniyor
    assert "SQLI-003" in ids(make_req(query="id=1; drop table users"))


# 7) Eksik veya bozuk istek uygulamayi cokertmemeli
@pytest.mark.parametrize("raw", ["{bozuk json", "[]", '{"method": "GET"}', '{"method": "GET", "uri": 5}'])
def test_bad_input_returns_400(client, raw):
    res = client.post("/api/check", data=raw, content_type="application/json")
    assert res.status_code == 400
    assert "error" in res.get_json()
    assert client.get("/api/stats").get_json()["total_requests"] == 0


# 8) Imza motoru ve ML farkli sonuc verdiginde karar
def test_decision_when_engines_disagree():
    normal = make_req(query="id=5")
    attack = make_req(query="id=1' or 1=1")
    assert decide(attack, ml_prediction="NORMAL")["decision"] == "BLOCK"
    assert decide(normal, ml_prediction="ATTACK")["decision"] == "REVIEW"
    assert decide(normal, ml_prediction="NORMAL")["decision"] == "ALLOW"


# 9) API'ye gonderilen istek alerts ve stats'ta gorunmeli
def test_api_result_visible_in_alerts_and_stats(client):
    res = client.post("/api/check", json={"method": "GET", "uri": "/urun.jsp?id=1%27+OR+1%3D1--"})
    assert res.status_code == 200
    assert res.get_json()["decision"] == "BLOCK"

    alerts = client.get("/api/alerts").get_json()
    assert alerts["count"] == 1
    assert alerts["alerts"][0]["request"]["path"] == "/urun.jsp"

    stats = client.get("/api/stats").get_json()
    assert stats["total_requests"] == 1
    assert stats["decisions"]["BLOCK"] == 1
    assert stats["attack_types"] == {"SQL Injection": 1}