"""
Flask backend for the Sentiment Analysis website.
Serves the frontend and provides a prediction API.
Model is trained dynamically from Python code on startup — no .pkl files needed.
"""

import os
import re
import json
import numpy as np
from flask import Flask, request, jsonify, send_from_directory
from train_model import train_and_get_model

# ── Config ──
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(SCRIPT_DIR, "model")
STATIC_DIR = os.path.join(SCRIPT_DIR, "static")

app = Flask(__name__, static_folder=STATIC_DIR)

# ── Train model dynamically from Python code ──
print("Training model from Python code (no .pkl files)...")
tfidf_vec, model = train_and_get_model()
print("Model trained and ready!")

# ── Stopwords (same as training) ──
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


# ── Routes ──

@app.route("/")
def index():
    return send_from_directory(STATIC_DIR, "index.html")

@app.route("/<path:path>")
def serve_static(path):
    return send_from_directory(STATIC_DIR, path)

@app.route("/api/predict", methods=["POST"])
def predict():
    data = request.get_json()
    review = data.get("review", "")

    if not review.strip():
        return jsonify({"error": "Please provide a review text."}), 400

    clean = preprocess(review)
    X = tfidf_vec.transform([clean])

    # Get prediction and confidence
    prediction = model.predict(X)[0]
    # LogisticRegression has predict_proba; LinearSVC uses decision_function
    if hasattr(model, "predict_proba"):
        proba = model.predict_proba(X)[0]
        confidence = float(max(proba))
        pos_prob = float(proba[1])
        neg_prob = float(proba[0])
    else:
        decision = model.decision_function(X)[0]
        confidence = float(min(abs(decision) / 2.0, 1.0))
        pos_prob = confidence if prediction == 1 else 1 - confidence
        neg_prob = 1 - pos_prob

    sentiment = "positive" if prediction == 1 else "negative"

    return jsonify({
        "sentiment": sentiment,
        "confidence": round(confidence * 100, 1),
        "positive_probability": round(pos_prob * 100, 1),
        "negative_probability": round(neg_prob * 100, 1),
        "word_count": len(review.split()),
        "processed_word_count": len(clean.split())
    })

@app.route("/api/results")
def get_results():
    results_path = os.path.join(MODEL_DIR, "results.json")
    with open(results_path, "r") as f:
        return jsonify(json.load(f))


if __name__ == "__main__":
    print("\n🎬 Sentiment Analysis Server running at http://localhost:5000\n")
    app.run(debug=True, port=5000)
