import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

from src.detector import scan
from src.features import build_matrix

MODEL_PATH = "output/model.pkl"


def metrics(y_true, y_pred):
    return {
        "Accuracy": accuracy_score(y_true, y_pred),
        "Precision": precision_score(y_true, y_pred, pos_label="ATTACK", zero_division=0),
        "Recall": recall_score(y_true, y_pred, pos_label="ATTACK", zero_division=0),
        "F1": f1_score(y_true, y_pred, pos_label="ATTACK", zero_division=0),
    }


def main():
    df = pd.read_csv("data/processed/test.csv").fillna("")
    model = joblib.load(MODEL_PATH)

    X, _ = build_matrix(df)
    df["ml"] = model.predict(X)
    df["sig"] = ["ATTACK" if scan(r) else "NORMAL" for r in df.to_dict("records")]

    print("Metrik karsilastirmasi (ayni test verisi):")
    table = pd.DataFrame({"Imza motoru": metrics(df["label"], df["sig"]),
                          "ML (Random Forest)": metrics(df["label"], df["ml"])})
    print(table.round(4), "\n")

    attack = df["label"] == "ATTACK"
    normal = df["label"] == "NORMAL"
    cases = {
        "1) Ikisi de saldiri dedi": (df["sig"] == "ATTACK") & (df["ml"] == "ATTACK"),
        "2) Sadece imza yakaladi": (df["sig"] == "ATTACK") & (df["ml"] == "NORMAL"),
        "3) Sadece ML yakaladi": (df["sig"] == "NORMAL") & (df["ml"] == "ATTACK") & attack,
        "4) Normal ama saldiri denildi": normal & ((df["sig"] == "ATTACK") | (df["ml"] == "ATTACK")),
    }
    for name, mask in cases.items():
        print(f"{name}: {mask.sum()}")
        if mask.sum() > 0:
            row = df[mask].iloc[0]
            print(f"   ornek: {row['method']} {row['path']} ? {(row['query'] or row['body'])[:80]}")

    df.to_csv("output/comparison.csv", index=False)
    print("\nDetaylar output/comparison.csv dosyasina kaydedildi.")


if __name__ == "__main__":
    main()