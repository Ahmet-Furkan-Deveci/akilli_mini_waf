import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # grafik penceresi acmadan dosyaya kaydet
import matplotlib.pyplot as plt

OUT = "output"
SPECIAL_CHARS = "'\"<>;%()=-*/"


def load_data():
    """Train ve test dosyalarini birlestirip tek tablo yapar."""
    train = pd.read_csv("data/processed/train.csv")
    test = pd.read_csv("data/processed/test.csv")
    df = pd.concat([train, test]).fillna("")
    df["full_uri"] = df["path"] + "?" + df["query"]
    df["uri_length"] = df["full_uri"].str.len()
    text = df["query"] + df["body"]
    df["special_char_count"] = text.apply(lambda t: sum(t.count(c) for c in SPECIAL_CHARS))
    return df


def save_chart(series, title, file_name, kind="bar"):
    """Bir grafigi output klasorune kaydeder."""
    ax = series.plot(kind=kind, title=title)
    ax.figure.tight_layout()
    ax.figure.savefig(os.path.join(OUT, file_name))
    plt.close(ax.figure)


def main():
    os.makedirs(OUT, exist_ok=True)
    df = load_data()

    print("1) Method dagilimi")
    methods = pd.crosstab(df["method"], df["label"])
    print(methods, "\n")
    save_chart(methods, "Method dagilimi", "1_method_dagilimi.png")

    print("2) URI uzunlugu (sinifa gore)")
    uri = df.groupby("label")["uri_length"].describe()[["mean", "50%", "max"]]
    print(uri.round(1), "\n")
    save_chart(df.groupby("label")["uri_length"].mean(), "Ortalama URI uzunlugu",
               "2_uri_uzunlugu.png")

    print("3) Normal / attack dagilimi")
    labels = df["label"].value_counts()
    print(labels, "\n")
    save_chart(labels, "Normal / Attack dagilimi", "3_sinif_dagilimi.png", kind="pie")

    print("4) Ozel karakter sayisi (sinifa gore)")
    special = df.groupby("label")["special_char_count"].describe()[["mean", "50%", "max"]]
    print(special.round(1), "\n")
    save_chart(df.groupby("label")["special_char_count"].mean(),
               "Ortalama ozel karakter sayisi", "4_ozel_karakter.png")

    print("Grafikler output klasorune kaydedildi.")


if __name__ == "__main__":
    main()