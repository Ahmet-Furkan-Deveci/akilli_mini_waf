import os
import pandas as pd
from sklearn.model_selection import train_test_split

from src.parser import parse_file

RAW = "data/raw"
OUT = "data/processed"

FILES = [
    ("normalTrafficTraining.txt", "NORMAL"),
    ("normalTrafficTest.txt", "NORMAL"),
    ("anomalousTrafficTest.txt", "ATTACK"),
]


def load_all():
    """Üç dosyayı okur, etiket ekler ve tek tabloda birleştirir."""
    rows = []
    for file_name, label in FILES:
        for req in parse_file(os.path.join(RAW, file_name)):
            req["label"] = label
            rows.append(req)
    return pd.DataFrame(rows)


def build():
    df = load_all()
    print("Ham istek sayısı:", len(df))

    df = df.drop_duplicates(subset=["method", "path", "query", "body"])
    print("Tekrarlar silindikten sonra:", len(df))
    print(df["label"].value_counts())

    train, test = train_test_split(
        df, test_size=0.2, random_state=42, stratify=df["label"]
    )

    os.makedirs(OUT, exist_ok=True)
    train.to_csv(os.path.join(OUT, "train.csv"), index=False)
    test.to_csv(os.path.join(OUT, "test.csv"), index=False)
    print("Train:", len(train), "| Test:", len(test))


if __name__ == "__main__":
    build()