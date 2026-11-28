import os
import requests
import pandas as pd

# Create dataset folder
os.makedirs("dataset", exist_ok=True)

# Nazario phishing dataset
url = "https://huggingface.co/datasets/kudzaiprichard/aura-phishing-email-corpus/resolve/main/Nazario.csv"

file_path = "dataset/nazario.csv"

print("Downloading Nazario phishing dataset...")

try:

    response = requests.get(url, timeout=180)
    response.raise_for_status()

    with open(file_path, "wb") as file:
        file.write(response.content)

    print("Download completed!")

    # Read downloaded CSV
    df = pd.read_csv(file_path)

    print("\nDataset loaded successfully!")

    print("Total records:", len(df))

    print("\nAvailable columns:")
    print(df.columns.tolist())

    print("\nLabel distribution:")
    print(df["label"].value_counts())

    print("\nNazario dataset ready!")

except Exception as e:

    print("Error:", e)