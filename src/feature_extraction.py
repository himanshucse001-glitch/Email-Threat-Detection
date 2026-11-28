
import pandas as pd
import re
import numpy as np
from urllib.parse import urlparse
from ipaddress import ip_address


# Load original dataset
df = pd.read_csv("dataset/email_dataset.csv")


# Suspicious keywords
urgent_words = [
    "urgent", "immediately", "verify",
    "suspended", "limited", "expire",
    "action required", "account blocked"
]

credential_words = [
    "password", "otp", "login",
    "credit card", "bank details",
    "pin", "credentials"
]


# Extract email URLs
def extract_urls(text):

    if pd.isna(text):
        return []

    pattern = r'https?://[^\s<>"\']+|www\.[^\s<>"\']+'

    return re.findall(pattern, str(text), re.I)


# Count suspicious keywords
def count_keywords(text, keywords):

    text = str(text).lower()

    return sum(
        text.count(word) for word in keywords
    )


# Extract URL features
def url_features(urls):

    url_count = len(urls)

    max_url_length = 0
    ip_url_count = 0

    for url in urls:

        if url.startswith("www."):
            url = "http://" + url

        max_url_length = max(
            max_url_length, len(url)
        )

        try:

            hostname = urlparse(url).hostname

            if hostname:
                try:
                    ip_address(hostname)
                    ip_url_count += 1

                except ValueError:
                    pass

        except Exception:
            pass

    return url_count, max_url_length, ip_url_count


# Extract sender domain
def get_sender_domain(sender):

    match = re.search(
        r'[\w.+-]+@([\w.-]+\.[a-zA-Z]{2,})',
        str(sender)
    )

    return match.group(1).lower() if match else ""


# Extract features from every email
features = []

for _, row in df.iterrows():

    subject = str(row["subject"])
    body = str(row["body"])

    full_text = subject + " " + body

    urls = extract_urls(full_text)

    url_count, max_url_length, ip_count = (
        url_features(urls)
    )

    sender_domain = get_sender_domain(
        row["sender"]
    )

    features.append({

        "urgent_keyword_count":
            count_keywords(full_text, urgent_words),

        "credential_keyword_count":
            count_keywords(full_text, credential_words),

        "url_count": url_count,

        "max_url_length": max_url_length,

        "ip_based_url_count": ip_count,

        "sender_domain": sender_domain,

        "email_length": len(full_text),

        "label": row["label"]

    })


# Create feature dataset
feature_df = pd.DataFrame(features)


# Save features
feature_df.to_csv(
    "dataset/email_features.csv",
    index=False
)


print("\nFEATURE EXTRACTION COMPLETED!")

print("Total emails:", len(feature_df))

print("\nExtracted features:")

print(feature_df.head())

print("\nSaved: dataset/email_features.csv")
