import os
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline

from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.naive_bayes import MultinomialNB

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report
)

# Project paths
BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../..")
)

DATASET_PATH = os.path.join(
    BASE_DIR, "datasets", "combined_training_data.csv"
)

RESULT_PATH = os.path.join(
    BASE_DIR, "ml_model", "training",
    "model_comparison_results.csv"
)

# Load dataset
print("Loading dataset...")

data = pd.read_csv(DATASET_PATH)

data["text"] = data["text"].fillna("").astype(str)
data["label"] = data["label"].astype(str).str.lower().str.strip()

data = data[
    (data["text"].str.strip() != "")
    & data["label"].isin(
        ["legitimate", "suspicious", "fraudulent"]
    )
]

X = data["text"]
y = data["label"]

print("Total records:", len(data))
print("\nClass distribution:")
print(y.value_counts())

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))

# Define models
models = {
    "Logistic Regression": LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        random_state=42
    ),

    "Linear SVM": LinearSVC(
        class_weight="balanced",
        random_state=42
    ),

    "Multinomial Naive Bayes": MultinomialNB()
}

results = []

# Train and evaluate models
for model_name, classifier in models.items():

    print("\n" + "=" * 50)
    print("Training:", model_name)
    print("=" * 50)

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
        ("classifier", classifier)
    ])

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    precision = precision_score(
        y_test,
        predictions,
        average="macro",
        zero_division=0
    )

    recall = recall_score(
        y_test,
        predictions,
        average="macro",
        zero_division=0
    )

    f1 = f1_score(
        y_test,
        predictions,
        average="macro",
        zero_division=0
    )

    report = classification_report(
        y_test,
        predictions,
        labels=["legitimate", "suspicious", "fraudulent"],
        output_dict=True,
        zero_division=0
    )

    fraud_recall = report["fraudulent"]["recall"]

    results.append({
        "Model": model_name,
        "Accuracy": round(accuracy * 100, 2),
        "Precision": round(precision * 100, 2),
        "Recall": round(recall * 100, 2),
        "F1 Score": round(f1 * 100, 2),
        "Fraud Recall": round(fraud_recall * 100, 2)
    })

    print("\nClassification Report:")
    print(classification_report(
        y_test,
        predictions,
        zero_division=0
    ))

# Display comparison
results_df = pd.DataFrame(results)

print("\nFINAL MODEL COMPARISON")
print("=" * 70)
print(results_df.to_string(index=False))

# Save results
results_df.to_csv(RESULT_PATH, index=False)

print("\nResults saved successfully!")
print("Location:", RESULT_PATH)

print("\nML MODEL COMPARISON COMPLETED!")