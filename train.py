"""Train the internship scam detector.

Reads fake_job_postings.csv (Kaggle: "Real / Fake Job Posting Prediction"),
trains a TF-IDF + logistic regression pipeline, and saves it to model.pkl.

Usage:
    python train.py
"""
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

CSV_PATH = "fake_job_postings.csv"
MODEL_PATH = "model.pkl"

# Free-text columns in the Kaggle CSV that describe the posting.
TEXT_COLS = ["title", "company_profile", "description", "requirements", "benefits"]


def load():
    df = pd.read_csv(CSV_PATH)
    df = df.dropna(subset=["fraudulent"])
    for col in TEXT_COLS:
        df[col] = df[col].fillna("")
    df["text"] = df[TEXT_COLS].agg("\n".join, axis=1)
    return df["text"], df["fraudulent"].astype(int)


def main():
    X, y = load()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    model = Pipeline(
        [
            ("tfidf", TfidfVectorizer(stop_words="english", ngram_range=(1, 2), min_df=2)),
            # class_weight="balanced" compensates for fakes being rare in the data.
            ("clf", LogisticRegression(class_weight="balanced", max_iter=1000)),
        ]
    )
    model.fit(X_train, y_train)
    print(classification_report(y_test, model.predict(X_test), target_names=["genuine", "fraudulent"]))
    joblib.dump(model, MODEL_PATH)
    print(f"Saved {MODEL_PATH}")


if __name__ == "__main__":
    main()
