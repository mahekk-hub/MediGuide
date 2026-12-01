"""
train.py
Trains a disease-prediction classifier on ml/dataset/symptoms_disease.csv
and saves the trained model (+ the symptom vocabulary it was trained with)
to ml/saved_models/disease_model.pkl.

Run:
    python ml/train.py
(regenerates the dataset first if it doesn't exist yet)
"""

import os

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

from preprocessing import DATASET_PATH, generate_dataset

ML_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(ML_DIR, "saved_models", "disease_model.pkl")


def train():
    if not os.path.exists(DATASET_PATH):
        print("Dataset not found — generating it from data/diseases.json ...")
        generate_dataset()

    df = pd.read_csv(DATASET_PATH)
    vocab = [c for c in df.columns if c != "disease"]
    X = df[vocab]
    y = df["disease"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=200, max_depth=12, class_weight="balanced", random_state=42
    )
    model.fit(X_train, y_train)

    acc = accuracy_score(y_test, model.predict(X_test))
    print(f"Hold-out accuracy: {acc:.2%} on {len(X_test)} test rows")

    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(
        {"model": model, "vocab": vocab, "classes": list(model.classes_)}, MODEL_PATH
    )
    print(f"Saved model -> {MODEL_PATH}")
    return model, vocab, acc


if __name__ == "__main__":
    train()
