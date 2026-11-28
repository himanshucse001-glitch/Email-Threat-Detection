
import os
from pathlib import Path
from email import policy
from email.parser import BytesParser

# Dataset location
DATASET_PATH = Path("dataset/spam")

# Counters
total_emails = 0

print("\n========== EMAIL DATASET ANALYSIS ==========\n")

# Read all files
for file_path in DATASET_PATH.rglob("*"):

    if not file_path.is_file():
        continue

    try:
        with open(file_path, "rb") as file:
            msg = BytesParser(
                policy=policy.default
            ).parse(file)

        sender = msg.get("From", "Unknown")
        subject = msg.get("Subject", "No Subject")

        # Extract email body
        body = msg.get_body(preferencelist=("plain",))

        if body:
            email_body = body.get_content()
        else:
            email_body = ""

        total_emails += 1

        # Display first 5 emails
        if total_emails <= 5:

            print(f"\nEMAIL {total_emails}")
            print("-" * 45)

            print("Sender:", sender)
            print("Subject:", subject)

            print("Body:")
            print(email_body[:300])

    except Exception as e:
        print("Could not read:", file_path.name)

print("\n============================================")
print("TOTAL EMAILS:", total_emails)
print("DATASET ANALYSIS COMPLETED!")
