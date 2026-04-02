"""
Q1. Sentiment Analysis Mini Project
Topic: Movie Review Sentiment Analysis using IMDB Dataset
Dataset: IMDB Dataset.csv (50,000 reviews — using 5,000 subset)
Algorithms: Naive Bayes, Logistic Regression, SVM
Features: BoW and TF-IDF
"""

import os
import re
import copy
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.model_selection import train_test_split
from sklearn.metrics import (accuracy_score, confusion_matrix,
                              precision_score, recall_score, f1_score)

# ─────────────────────────────────────────────
# 1. LOAD IMDB DATASET
# ─────────────────────────────────────────────
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(SCRIPT_DIR, "IMDB Dataset.csv")

print("Loading IMDB Dataset...")
df_full = pd.read_csv(csv_path)
print(f"Full dataset: {len(df_full)} reviews")
print(df_full["sentiment"].value_counts())

# Use a stratified sample of 5,000 reviews for faster training
df = df_full.groupby("sentiment", group_keys=False).apply(
    lambda x: x.sample(n=2500, random_state=42)
).reset_index(drop=True)

print(f"\nWorking subset: {len(df)} reviews (2500 positive + 2500 negative)")

# ─────────────────────────────────────────────
# 2. TEXT PRE-PROCESSING
# ─────────────────────────────────────────────
STOPWORDS = {"a","an","the","and","or","but","in","on","at","to","for","of",
             "with","this","that","is","was","it","i","he","she","they","we",
             "be","been","have","has","had","do","did","will","would","could",
             "should","its","my","your","our","their","from","by","as","so",
             "if","not","no","are","were","about","up","out","one","all","her",
             "his","him","me","us","you","every","each","some","just","very",
             "more","most","also","into","there","than","then","every"}

def preprocess(text):
    # Remove HTML tags (IMDB reviews contain <br /> tags)
    text = re.sub(r"<[^>]+>", " ", text)
    text = text.lower()
    text = re.sub(r"[^a-z\s]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    tokens = [w for w in text.split() if w not in STOPWORDS and len(w) > 2]
    return " ".join(tokens)

print("Preprocessing reviews...")
df["clean"] = df["review"].apply(preprocess)

# ─────────────────────────────────────────────
# 3. FEATURE EXTRACTION
# ─────────────────────────────────────────────
X = df["clean"]
y = (df["sentiment"] == "positive").astype(int)  # 1=positive, 0=negative

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y)

print(f"Train: {len(X_train)} | Test: {len(X_test)}")

bow_vec   = CountVectorizer(max_features=5000)
tfidf_vec = TfidfVectorizer(max_features=5000)

X_train_bow   = bow_vec.fit_transform(X_train)
X_test_bow    = bow_vec.transform(X_test)
X_train_tfidf = tfidf_vec.fit_transform(X_train)
X_test_tfidf  = tfidf_vec.transform(X_test)

# ─────────────────────────────────────────────
# 4. TRAIN & EVALUATE (3 classifiers x 2 feature sets)
# ─────────────────────────────────────────────
classifiers = {
    "Naive Bayes":         MultinomialNB(alpha=0.5),
    "Logistic Regression": LogisticRegression(C=1.0, max_iter=1000, random_state=42),
    "SVM":                 LinearSVC(C=1.0, max_iter=2000, random_state=42),
}

results = []
cms = {}

print("\nTraining classifiers...")
for name, clf in classifiers.items():
    for feat_name, Xtr, Xte in [("BoW", X_train_bow, X_test_bow),
                                  ("TF-IDF", X_train_tfidf, X_test_tfidf)]:
        clf_copy = copy.deepcopy(clf)
        clf_copy.fit(Xtr, y_train)
        preds = clf_copy.predict(Xte)

        acc  = accuracy_score(y_test, preds)
        prec = precision_score(y_test, preds, zero_division=0)
        rec  = recall_score(y_test, preds, zero_division=0)
        f1   = f1_score(y_test, preds, zero_division=0)
        cm   = confusion_matrix(y_test, preds)

        results.append({"Model": name, "Features": feat_name,
                         "Accuracy": round(acc, 4),
                         "Precision": round(prec, 4),
                         "Recall": round(rec, 4),
                         "F1-Score": round(f1, 4)})
        cms[f"{name}|{feat_name}"] = cm
        print(f"  {name} ({feat_name}): Accuracy={acc:.4f}, F1={f1:.4f}")

results_df = pd.DataFrame(results)
print("\n── Results ──────────────────────────────────")
print(results_df.to_string(index=False))

# ─────────────────────────────────────────────
# 5. VISUALISATIONS
# ─────────────────────────────────────────────
fig = plt.figure(figsize=(18, 12))
fig.suptitle("Q1: IMDB Movie Review Sentiment Analysis — Results Dashboard\n(5,000 review subset)",
             fontsize=15, fontweight="bold")

model_names = list(classifiers.keys())

# Row 1: Confusion matrices (TF-IDF)
for i, mname in enumerate(model_names):
    ax = fig.add_subplot(3, 3, i+1)
    cm = cms[f"{mname}|TF-IDF"]
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=ax,
                xticklabels=["Neg","Pos"], yticklabels=["Neg","Pos"],
                annot_kws={"size": 14, "weight": "bold"})
    ax.set_title(f"{mname}\n(TF-IDF)", fontsize=11, fontweight="bold")
    ax.set_xlabel("Predicted"); ax.set_ylabel("Actual")

# Accuracy comparison
ax4 = fig.add_subplot(3, 3, 4)
pivot_acc = results_df.pivot(index="Model", columns="Features", values="Accuracy")
pivot_acc.plot(kind="bar", ax=ax4, color=["#4472C4","#ED7D31"],
               edgecolor="black", width=0.65)
ax4.set_title("Accuracy Comparison", fontweight="bold")
ax4.set_ylabel("Accuracy"); ax4.set_ylim(0, 1.15)
ax4.set_xticklabels(ax4.get_xticklabels(), rotation=20, ha="right", fontsize=9)
ax4.legend(title="Features", fontsize=8)
for p in ax4.patches:
    ax4.annotate(f"{p.get_height():.2f}",
                 (p.get_x()+p.get_width()/2, p.get_height()+0.01),
                 ha="center", fontsize=8)

# F1-Score comparison
ax5 = fig.add_subplot(3, 3, 5)
pivot_f1 = results_df.pivot(index="Model", columns="Features", values="F1-Score")
pivot_f1.plot(kind="bar", ax=ax5, color=["#70AD47","#FF6B6B"],
              edgecolor="black", width=0.65)
ax5.set_title("F1-Score Comparison", fontweight="bold")
ax5.set_ylabel("F1-Score"); ax5.set_ylim(0, 1.15)
ax5.set_xticklabels(ax5.get_xticklabels(), rotation=20, ha="right", fontsize=9)
ax5.legend(title="Features", fontsize=8)
for p in ax5.patches:
    ax5.annotate(f"{p.get_height():.2f}",
                 (p.get_x()+p.get_width()/2, p.get_height()+0.01),
                 ha="center", fontsize=8)

# Precision & Recall (TF-IDF)
ax6 = fig.add_subplot(3, 3, 6)
tfidf_rows = results_df[results_df["Features"]=="TF-IDF"].set_index("Model")
x = np.arange(len(tfidf_rows))
w = 0.35
b1 = ax6.bar(x - w/2, tfidf_rows["Precision"], w, label="Precision",
             color="#5B9BD5", edgecolor="black")
b2 = ax6.bar(x + w/2, tfidf_rows["Recall"],    w, label="Recall",
             color="#ED7D31", edgecolor="black")
ax6.set_title("Precision vs Recall (TF-IDF)", fontweight="bold")
ax6.set_xticks(x)
ax6.set_xticklabels(tfidf_rows.index, rotation=20, ha="right", fontsize=9)
ax6.set_ylim(0, 1.15); ax6.legend(fontsize=8)
for b in list(b1)+list(b2):
    ax6.annotate(f"{b.get_height():.2f}",
                 (b.get_x()+b.get_width()/2, b.get_height()+0.01),
                 ha="center", fontsize=8)

# Dataset pie chart
ax7 = fig.add_subplot(3, 3, 7)
counts = df["sentiment"].value_counts()
ax7.pie(counts, labels=["Positive","Negative"], autopct="%1.0f%%",
        colors=["#4CAF50","#F44336"], startangle=90,
        textprops={"fontsize": 11})
ax7.set_title("Dataset Distribution", fontweight="bold")

# Word count histogram
ax8 = fig.add_subplot(3, 3, 8)
df["word_count"] = df["clean"].apply(lambda x: len(x.split()))
for sentiment, color, label in [("positive","#4CAF50","Positive"),
                                  ("negative","#F44336","Negative")]:
    subset = df[df["sentiment"]==sentiment]["word_count"]
    ax8.hist(subset, bins=20, alpha=0.65, color=color, label=label, edgecolor="black")
ax8.set_title("Word Count Distribution", fontweight="bold")
ax8.set_xlabel("Words (after preprocessing)")
ax8.set_ylabel("Frequency")
ax8.legend()

# Metric heatmap (TF-IDF only)
ax9 = fig.add_subplot(3, 3, 9)
summary = results_df[results_df["Features"]=="TF-IDF"][
    ["Model","Accuracy","Precision","Recall","F1-Score"]].set_index("Model")
sns.heatmap(summary, annot=True, fmt=".2f", cmap="YlGn", ax=ax9,
            vmin=0, vmax=1, linewidths=0.5,
            annot_kws={"size": 11, "weight": "bold"})
ax9.set_title("Metric Summary (TF-IDF)", fontweight="bold")
ax9.set_yticklabels(ax9.get_yticklabels(), rotation=0, fontsize=9)

plt.tight_layout()
save_path = os.path.join(SCRIPT_DIR, "q1_results.png")
plt.savefig(save_path, dpi=150, bbox_inches="tight")
print(f"\nPlot saved: {save_path}")
print("Q1 complete!")
