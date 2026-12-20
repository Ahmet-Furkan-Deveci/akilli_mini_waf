import pandas as pd
from collections import Counter

from src.detector import scan


def main():
    df = pd.read_csv("data/processed/test.csv").fillna("")
    tp = fp = 0
    fp_by_sig = Counter()
    fp_examples = {}

    for _, row in df.iterrows():
        req = {"method": row["method"], "path": row["path"],
               "query": row["query"], "body": row["body"]}
        matches = scan(req)
        if not matches:
            continue
        if row["label"] == "ATTACK":
            tp += 1
        else:
            fp += 1
            for m in matches:
                fp_by_sig[m["signature_id"]] += 1
                fp_examples.setdefault(m["signature_id"], (req, m["matched_text"]))

    n_attack = (df["label"] == "ATTACK").sum()
    n_normal = (df["label"] == "NORMAL").sum()
    print(f"Yakalanan saldırı: {tp} / {n_attack}")
    print(f"Yanlış alarm     : {fp} / {n_normal}")
    print("\nYanlış alarm veren imzalar:")
    for sig_id, count in fp_by_sig.most_common():
        req, text = fp_examples[sig_id]
        print(f"  {sig_id}: {count} kez | eşleşen: {text!r}")
        print(f"     örnek: {req['method']} {req['path']} ? {req['query'] or req['body']}")


if __name__ == "__main__":
    main()