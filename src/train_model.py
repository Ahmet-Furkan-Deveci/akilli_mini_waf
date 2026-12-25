import os
import joblib
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, confusion_matrix, ConfusionMatrixDisplay)

from src.features import build_matrix, FEATURE_NAMES

MODEL_PATH = "output/model.pkl"
LABELS = ["NORMAL", "ATTACK"]


def main():
    train = pd.read_csv("data/processed/train.csv").fillna("")
    test = pd.read_csv("data/processed/test.csv").fillna("")
    X_train, y_train = build_matrix(train)
    X_test, y_test = build_matrix(test)

    # Model sadece train verisiyle egitilir, test verisi hic gorulmez
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    print("Accuracy :", round(accuracy_score(y_test, y_pred), 4))
    print("Precision:", round(precision_score(y_test, y_pred, pos_label="ATTACK"), 4))
    print("Recall   :", round(recall_score(y_test, y_pred, pos_label="ATTACK"), 4))
    print("F1       :", round(f1_score(y_test, y_pred, pos_label="ATTACK"), 4))

    cm = confusion_matrix(y_test, y_pred, labels=LABELS)
    print("\nConfusion Matrix (satir=gercek, sutun=tahmin):")
    print(pd.DataFrame(cm, index=LABELS, columns=LABELS))
    ConfusionMatrixDisplay(cm, display_labels=LABELS).plot()
    plt.savefig("output/5_confusion_matrix.png")
    plt.close()

    # Modelin hangi ozellige ne kadar onem verdigi (aciklanabilirlik)
    importance = pd.Series(model.feature_importances_, index=FEATURE_NAMES)
    print("\nFeature importance:")
    print(importance.sort_values(ascending=False).round(3))

    os.makedirs("output", exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    print("\nModel kaydedildi:", MODEL_PATH)


if __name__ == "__main__":
    main()