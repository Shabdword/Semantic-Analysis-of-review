"""
Train and save the sentiment analysis model for the web app.
Uses TF-IDF + Logistic Regression (best combo from analysis).
Also computes and saves all model results for the dashboard.
"""

import os
import re
import json
import copy
import numpy as np
import pandas as pd

from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.model_selection import train_test_split
from sklearn.metrics import (accuracy_score, confusion_matrix,
                              precision_score, recall_score, f1_score)

# ── Config ──
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(SCRIPT_DIR, "IMDB Dataset for report.csv")
MODEL_DIR = os.path.join(SCRIPT_DIR, "model")
os.makedirs(MODEL_DIR, exist_ok=True)

# ── Stopwords ──
STOPWORDS = {"a","an","the","and","or","but","in","on","at","to","for","of",
             "with","this","that","is","was","it","i","he","she","they","we",
             "be","been","have","has","had","do","did","will","would","could",
             "should","its","my","your","our","their","from","by","as","so",
             "if","not","no","are","were","about","up","out","one","all","her",
             "his","him","me","us","you","every","each","some","just","very",
             "more","most","also","into","there","than","then","every"}

def preprocess(text):
    text = re.sub(r"<[^>]+>", " ", text)
    text = text.lower()
    text = re.sub(r"[^a-z\s]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    tokens = [w for w in text.split() if w not in STOPWORDS and len(w) > 2]
    return " ".join(tokens)


def train_and_get_model():
    """
    Train all classifiers on the IMDB dataset and return the best
    TF-IDF vectorizer and Logistic Regression model directly in memory.
    No .pkl files are created.

    Returns:
        tfidf_vec: fitted TfidfVectorizer
        best_model: trained LogisticRegression model
    """
    print("Loading IMDB Dataset...")
    df_full = pd.read_csv(CSV_PATH)
    print(f"Full dataset: {len(df_full)} reviews")

    # Use a stratified sample of 5,000 reviews
    pos_count = min(2500, len(df_full[df_full["sentiment"] == "positive"]))
    neg_count = min(2500, len(df_full[df_full["sentiment"] == "negative"]))
    sample_size = min(pos_count, neg_count)

    df = df_full.groupby("sentiment", group_keys=False).apply(
        lambda x: x.sample(n=sample_size, random_state=42)
    ).reset_index(drop=True)

    print(f"Working subset: {len(df)} reviews")

    print("Preprocessing reviews...")
    df["clean"] = df["review"].apply(preprocess)

    X = df["clean"]
    y = (df["sentiment"] == "positive").astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y)

    print(f"Train: {len(X_train)} | Test: {len(X_test)}")

    # Feature extraction
    bow_vec = CountVectorizer(max_features=5000)
    tfidf_vec = TfidfVectorizer(max_features=5000)

    X_train_bow = bow_vec.fit_transform(X_train)
    X_test_bow = bow_vec.transform(X_test)
    X_train_tfidf = tfidf_vec.fit_transform(X_train)
    X_test_tfidf = tfidf_vec.transform(X_test)

    # Classifiers
    classifiers = {
        "Naive Bayes": MultinomialNB(alpha=0.5),
        "Logistic Regression": LogisticRegression(C=1.0, max_iter=1000, random_state=42),
        "SVM": LinearSVC(C=1.0, max_iter=2000, random_state=42),
    }

    results = []

    print("\nTraining classifiers...")
    best_model = None

    for name, clf in classifiers.items():
        for feat_name, Xtr, Xte, vec in [
            ("BoW", X_train_bow, X_test_bow, bow_vec),
            ("TF-IDF", X_train_tfidf, X_test_tfidf, tfidf_vec)
        ]:
            clf_copy = copy.deepcopy(clf)
            clf_copy.fit(Xtr, y_train)
            preds = clf_copy.predict(Xte)

            acc = accuracy_score(y_test, preds)
            prec = precision_score(y_test, preds, zero_division=0)
            rec = recall_score(y_test, preds, zero_division=0)
            f1 = f1_score(y_test, preds, zero_division=0)
            cm = confusion_matrix(y_test, preds)

            results.append({
                "model": name,
                "features": feat_name,
                "accuracy": round(acc, 4),
                "precision": round(prec, 4),
                "recall": round(rec, 4),
                "f1": round(f1, 4),
                "confusion_matrix": cm.tolist()
            })

            print(f"  {name} ({feat_name}): Accuracy={acc:.4f}, F1={f1:.4f}")

            # Track best model (TF-IDF + Logistic Regression)
            if name == "Logistic Regression" and feat_name == "TF-IDF":
                best_model = clf_copy

    # Save results JSON for frontend dashboard
    dashboard_data = {
        "dataset": {
            "total_reviews": len(df_full),
            "subset_used": len(df),
            "positive": int(df_full[df_full["sentiment"] == "positive"].shape[0]),
            "negative": int(df_full[df_full["sentiment"] == "negative"].shape[0]),
            "train_size": len(X_train),
            "test_size": len(X_test)
        },
        "results": results
    }

    results_path = os.path.join(MODEL_DIR, "results.json")
    with open(results_path, "w") as f:
        json.dump(dashboard_data, f, indent=2)

    print(f"Results saved to: {results_path}")
    print("Training complete!")

    return tfidf_vec, best_model


if __name__ == "__main__":
    tfidf_vec, model = train_and_get_model()
    print(f"\nModel type: {type(model).__name__}")
    print("Ready for predictions!")
