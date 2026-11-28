import pandas as pd
import re
import html


# Load dataset
df = pd.read_csv("dataset/email_dataset.csv")

print("Dataset loaded successfully!")
print("Total emails:", len(df))


# Text cleaning function
def clean_text(text):

    if pd.isna(text):
        return ""

    text = str(text)

    # Decode HTML entities
    text = html.unescape(text)

    # Remove HTML tags
    text = re.sub(r"<[^>]+>", " ", text)

    # Convert to lowercase
    text = text.lower()

    # Remove URLs
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)

    # Remove email addresses
    text = re.sub(
        r"\b[\w.+-]+@[\w.-]+\.\w+\b",
        " ",
        text
    )

    # Remove special characters
    text = re.sub(r"[^a-zA-Z\s]", " ", text)

    # Remove extra spaces
    text = re.sub(r"\s+", " ", text).strip()

    return text


# Clean subject and body
df["clean_subject"] = df["subject"].apply(clean_text)

df["clean_body"] = df["body"].apply(clean_text)


# Combine subject and body
df["clean_email"] = (
    df["clean_subject"] + " " + df["clean_body"]
).str.strip()


# Remove empty emails
df = df[df["clean_email"].str.len() > 0].copy()


# Save cleaned dataset
df.to_csv(
    "dataset/cleaned_email_dataset.csv",
    index=False
)


print("\nPREPROCESSING COMPLETED!")

print("Total cleaned emails:", len(df))

print("\nClass distribution:")
print(df["label"].value_counts())

print("\nSample cleaned email:")
print(df["clean_email"].iloc[0])

print("\nSaved: dataset/cleaned_email_dataset.csv")