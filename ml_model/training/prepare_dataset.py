import pandas as pd
import os

BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../..")
)

DATASET_DIR = os.path.join(BASE_DIR, "datasets")

print("Loading three datasets...")

# 1. EMSCAD dataset
emscad = pd.read_csv(
    os.path.join(DATASET_DIR, "EMSCAD.csv")
)

emscad_columns = [
    "title", "location", "company_profile",
    "description", "requirements", "benefits",
    "employment_type", "required_experience",
    "required_education", "industry", "function"
]

emscad["text"] = (
    emscad[emscad_columns]
    .fillna("")
    .astype(str)
    .agg(" ".join, axis=1)
)

emscad["label"] = emscad["fraudulent"].map({
    "f": "legitimate",
    "t": "fraudulent"
})

emscad = emscad[["text", "label"]]

# 2. Internship dataset
internship = pd.read_csv(
    os.path.join(DATASET_DIR, "internship_dataset.csv")
)

internship["text"] = (
    internship["title"].fillna("").astype(str)
    + " "
    + internship["text"].fillna("").astype(str)
)

internship = internship[["text", "label"]]

# 3. Student scam pattern dataset
student = pd.read_csv(
    os.path.join(DATASET_DIR, "student_scam_patterns.csv")
)

student = student[["text", "label"]]

# Combine all three datasets
combined = pd.concat(
    [emscad, internship, student],
    ignore_index=True
)

# Clean data
combined["text"] = combined["text"].fillna("").astype(str)
combined["label"] = combined["label"].str.lower().str.strip()

valid_labels = [
    "legitimate",
    "suspicious",
    "fraudulent"
]

combined = combined[
    (combined["text"].str.strip() != "")
    & combined["label"].isin(valid_labels)
]

# Remove exact duplicates
combined = combined.drop_duplicates(
    subset=["text", "label"]
)

# Save combined dataset
output_path = os.path.join(
    DATASET_DIR,
    "combined_training_data.csv"
)

combined.to_csv(output_path, index=False)

print("\nTHREE DATASETS COMBINED SUCCESSFULLY")
print("-----------------------------------")

print("Total records:", len(combined))

print("\nCategory distribution:")
print(combined["label"].value_counts())

print("\nDataset saved at:")
print(output_path)