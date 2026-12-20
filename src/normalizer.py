import re
from urllib.parse import unquote_plus


def normalize(text):
    """Sıra: 1) URL decode (tek sefer)  2) küçük harf  3) boşluk sadeleştirme"""
    if not text:
        return ""
    decoded = unquote_plus(text, encoding="latin-1")
    lowered = decoded.lower()
    return re.sub(r"\s+", " ", lowered).strip()


def normalize_request(req):
    """Orijinal alanları korur, yanına normalize edilmiş hallerini ekler."""
    return {
        **req,
        "norm_path": normalize(req.get("path", "")),
        "norm_query": normalize(req.get("query", "")),
        "norm_body": normalize(req.get("body", "")),
    }


if __name__ == "__main__":
    ornek = "cantidad=%27%3B+DROP+TABLE+usuarios%3B+SELECT+*+FROM+datos"
    print("Önce :", ornek)
    print("Sonra:", normalize(ornek))