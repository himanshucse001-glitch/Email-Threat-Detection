import pandas as pd
from pathlib import Path

print("Starting dataset merging...")

# Load existing SpamAssassin dataset
spam_df = pd.read_csv(
    "dataset/email_dataset.csv"
)

# Keep required columns
spam_df = spam_df[
    ["sender", "subject", "body", "label"]
].copy()

# Add source information
spam_df["source"] = "SpamAssassin"

# Load Nazario dataset
nazario_df = pd.read_csv(
    "dataset/nazario.csv",
    low_memory=False
)

# Check required columns
required = ["sender", "subject", "body", "label"]

missing = [
    col for col in required
    if col not in nazario_df.columns
]

if missing:
    raise ValueError(
        f"Nazario dataset is missing columns: {missing}"
    )

nazario_df = nazario_df[required].copy()

# Nazario corpus is phishing-labelled
nazario_df["label"] = "phishing"

nazario_df["source"] = "Nazario"

# Combine datasets
master_df = pd.concat(
    [spam_df, nazario_df],
    ignore_index=True
)

# Handle missing values
for col in ["sender", "subject", "body"]:
    master_df[col] = master_df[col].fillna("").astype(str)

# Remove exact duplicate records
master_df.drop_duplicates(
    subset=["sender", "subject", "body"],
    inplace=True
)

# Save master dataset
master_df.to_csv(
    "dataset/master_email_dataset.csv",
    index=False
)

# Display statistics
print("\nMASTER DATASET CREATED!")

print("\nTotal emails:", len(master_df))

print("\nClass distribution:")

print(master_df["label"].value_counts())

print("\nSource distribution:")

print(master_df["source"].value_counts())

print("\nSaved: dataset/master_email_dataset.csv")