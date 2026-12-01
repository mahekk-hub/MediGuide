"""
preprocessing.py
Turns the static disease knowledge base (data/diseases.json) into:
  1. a symptom vocabulary (sorted list of every known symptom)
  2. binary "multi-hot" feature vectors for a given list of symptoms
  3. a synthetic labeled training set (ml/dataset/symptoms_disease.csv) built
     from subsets of each disease's symptom list, with a little injected
     noise, so the classifier in train.py has enough rows to learn from.

Kept dependency-free (stdlib only) so it can run before scikit-learn/pandas
are even needed.
"""

import csv
import itertools
import json
import os
import random

ML_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(ML_DIR)
DISEASES_PATH = os.path.join(PROJECT_ROOT, "data", "diseases.json")
DATASET_PATH = os.path.join(ML_DIR, "dataset", "symptoms_disease.csv")

RANDOM_SEED = 42


def load_diseases():
    with open(DISEASES_PATH, "r", encoding="utf-8") as f:
        raw = json.load(f)
    return raw["diseases"]


def build_vocabulary(diseases):
    vocab = set()
    for d in diseases:
        vocab.update(d["symptoms"])
    return sorted(vocab)


def vectorize(symptoms, vocab):
    """Binary multi-hot vector: 1 if vocab[i] is present in `symptoms`, else 0."""
    present = set(s.lower().strip() for s in symptoms)
    return [1 if v in present else 0 for v in vocab]


def _symptom_subsets(symptoms, min_size=2, max_variants=4):
    """
    Yield a handful of meaningful subsets of a disease's symptom list:
    the full set plus a capped number of smaller combinations, so larger
    symptom lists don't explode the dataset size.
    """
    n = len(symptoms)
    if n <= min_size:
        yield tuple(symptoms)
        return

    yield tuple(symptoms)  # the complete, "textbook" presentation

    for size in range(max(min_size, n - 2), n):
        combos = list(itertools.combinations(symptoms, size))
        random.shuffle(combos)
        for combo in combos[:max_variants]:
            yield combo


def generate_dataset(out_path=DATASET_PATH, noise_rate=0.25):
    random.seed(RANDOM_SEED)
    diseases = load_diseases()
    vocab = build_vocabulary(diseases)

    rows = []
    for d in diseases:
        all_symptoms = d["symptoms"]
        foreign_pool = [s for s in vocab if s not in all_symptoms]
        for subset in _symptom_subsets(all_symptoms):
            symptoms = list(subset)
            if foreign_pool and random.random() < noise_rate:
                symptoms.append(random.choice(foreign_pool))
            vector = vectorize(symptoms, vocab)
            rows.append(vector + [d["name"]])

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(vocab + ["disease"])
        writer.writerows(rows)

    return out_path, len(rows), len(vocab)


if __name__ == "__main__":
    path, n_rows, n_features = generate_dataset()
    print(f"Wrote {n_rows} rows x {n_features} symptom features -> {path}")
