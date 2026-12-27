import pandas as pd
import os
import joblib

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# Project directories
BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../..")
)

DATASET_PATH = os.path.join(
    BASE_DIR, "datasets", "combined_training_data.csv"
)

MODEL_DIR = os.path.join(BASE_DIR, "ml_model", "saved")
MODEL_PATH = os.path.join(
    MODEL_DIR, "job_scam_pipeline.joblib"
)

os.makedirs(MODEL_DIR, exist_ok=True)

print("Loading training dataset...")

data = pd.read_csv(DATASET_PATH)

X = data["text"].fillna("")
y = data["label"]

print("Total records:", len(data))

print("\nSplitting dataset...")

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("Training records:", len(X_train))
print("Testing records:", len(X_test))

# Create machine learning pipeline
model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            stop_words="english",
            max_features=50000,
            ngram_range=(1, 2),
            min_df=2,
            sublinear_tf=True
        )
    ),
    (
        "classifier",
        LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            random_state=42
        )
    )
])

print("\nTraining Scam Shield AI model...")

model.fit(X_train, y_train)

print("\nEvaluating model...")

predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("\nMODEL ACCURACY")
print("----------------")
print(f"{accuracy * 100:.2f}%")

print("\nCLASSIFICATION REPORT")
print("----------------------")

print(
    classification_report(
        y_test,
        predictions,
        zero_division=0
    )
)

print("\nCONFUSION MATRIX")
print("-----------------")

print(confusion_matrix(
    y_test,
    predictions,
    labels=["legitimate", "suspicious", "fraudulent"]
))

print("\nSaving trained model...")

joblib.dump(model, MODEL_PATH)

print("\nTRAINING COMPLETED SUCCESSFULLY!")
print("Model saved at:")
print(MODEL_PATH)