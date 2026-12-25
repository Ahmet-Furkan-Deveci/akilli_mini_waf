import re
import pandas as pd

SPECIAL_CHARS = "'\"<>;%()=-*/"
ENCODED = re.compile(r"%[0-9a-fA-F]{2}")

FEATURE_NAMES = [
    "url_length", "query_param_count", "body_length", "quote_count",
    "special_char_count", "encoded_token_count", "slash_count", "digit_count",
]


def extract_features(req):
    """Bir istekten sayisal ozellikler cikarir. Eksik alanlar bos kabul edilir."""
    path = str(req.get("path") or "")
    query = str(req.get("query") or "")
    body = str(req.get("body") or "")
    url = path + ("?" + query if query else "")
    text = url + body

    return {
        "url_length": len(url),
        "query_param_count": len([p for p in (query + "&" + body).split("&") if "=" in p]),
        "body_length": len(body),
        "quote_count": text.count("'") + text.count('"') + text.lower().count("%27") + text.lower().count("%22"),
        "special_char_count": sum(text.count(c) for c in SPECIAL_CHARS),
        "encoded_token_count": len(ENCODED.findall(text)),
        "slash_count": text.count("/"),
        "digit_count": sum(ch.isdigit() for ch in text),
    }


def build_matrix(df):
    """Tablodaki her satir icin feature cikarir (X) ve etiketleri dondurur (y)."""
    rows = [extract_features(r) for r in df.to_dict("records")]
    X = pd.DataFrame(rows, columns=FEATURE_NAMES)
    y = df["label"].values
    return X, y


if __name__ == "__main__":
    ornek = {"path": "/urun.jsp", "query": "id=1%27+OR+1%3D1--", "body": ""}
    for name, value in extract_features(ornek).items():
        print(f"{name:20} {value}")