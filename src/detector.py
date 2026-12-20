from src.normalizer import normalize_request
from src.signatures import SIGNATURES

FIELDS = ["path", "query", "body"]


def scan(req):
    """İsteği normalize eder ve tüm imzalarla karşılaştırır."""
    norm = normalize_request(req)
    matches = []
    for field in FIELDS:
        text = norm["norm_" + field]
        if not text:
            continue
        for sig in SIGNATURES:
            found = sig["regex"].search(text)
            if found:
                matches.append({
                    "signature_id": sig["id"],
                    "attack_type": sig["type"],
                    "matched_field": field,
                    "severity": sig["severity"],
                    "description": sig["description"],
                    "matched_text": found.group(0),
                })
    return matches


if __name__ == "__main__":
    ornekler = [
        {"method": "GET", "path": "/tienda1/index.jsp", "query": "id=5", "body": ""},
        {"method": "GET", "path": "/urun.jsp", "query": "id=1%27+OR+1%3D1--", "body": ""},
        {"method": "POST", "path": "/yorum.jsp", "query": "",
         "body": "mesaj=%3Cscript%3Ealert(1)%3C%2Fscript%3E"},
        {"method": "GET", "path": "/dosya.jsp", "query": "ad=..%2F..%2Fetc%2Fpasswd", "body": ""},
    ]
    for r in ornekler:
        print(r["method"], r["path"], "->", r["query"] or r["body"])
        sonuc = scan(r)
        if not sonuc:
            print("   temiz")
        for m in sonuc:
            print("  ", m["signature_id"], "|", m["attack_type"], "|",
                  m["matched_field"], "|", m["severity"], "|", m["matched_text"])
        print()