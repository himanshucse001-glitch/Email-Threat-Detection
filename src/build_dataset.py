import os
import pandas as pd

from pathlib import Path
from email import policy
from email.parser import BytesParser


# Dataset folders and their labels
DATASETS = {
    "dataset/spam": "spam",
    "dataset/easy_ham": "legitimate"
}


# Store extracted emails
email_records = []


def extract_body(msg):

    body_parts = []

    if msg.is_multipart():

        for part in msg.walk():

            if part.get_content_type() == "text/plain":

                if part.get_content_disposition() == "attachment":
                    continue

                try:
                    body_parts.append(part.get_content())

                except Exception:
                    pass

    else:

        try:
            body_parts.append(msg.get_content())

        except Exception:
            pass

    return "\n".join(str(x) for x in body_parts)


# Process both datasets
for folder, label in DATASETS.items():

    print(f"\nProcessing {label} emails...")

    folder_path = Path(folder)

    count = 0

    for file_path in folder_path.rglob("*"):

        if not file_path.is_file():
            continue

        try:

            with open(file_path, "rb") as file:

                msg = BytesParser(
                    policy=policy.default
                ).parse(file)

            sender = str(msg.get("From", ""))
            subject = str(msg.get("Subject", ""))

            body = extract_body(msg)

            email_records.append({

                "sender": sender,

                "subject": subject,

                "body": body,

                "label": label

            })

            count += 1

        except Exception:
            continue

    print("Emails processed:", count)


# Convert into DataFrame
df = pd.DataFrame(email_records)


# Remove duplicate records
df.drop_duplicates(
    subset=["sender", "subject", "body"],
    inplace=True
)


# Save CSV
os.makedirs("dataset", exist_ok=True)

df.to_csv(
    "dataset/email_dataset.csv",
    index=False,
    encoding="utf-8"
)


# Display statistics
print("\n========== DATASET SUMMARY ==========")

print("Total emails:", len(df))

print("\nClass distribution:")

print(df["label"].value_counts())

print("\nCSV FILE CREATED SUCCESSFULLY!")

print("Location: dataset/email_dataset.csv")