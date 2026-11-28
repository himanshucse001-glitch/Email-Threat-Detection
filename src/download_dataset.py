
import os
import requests
import tarfile

# Create dataset directory
os.makedirs("dataset", exist_ok=True)

# SpamAssassin public dataset
url = "https://spamassassin.apache.org/old/publiccorpus/20030228_spam.tar.bz2"

file_path = "dataset/spam.tar.bz2"

print("Downloading SpamAssassin dataset...")

response = requests.get(url, timeout=120)
response.raise_for_status()

with open(file_path, "wb") as file:
    file.write(response.content)

print("Download completed!")

# Extract dataset
print("Extracting dataset...")

with tarfile.open(file_path, "r:bz2") as tar:
    tar.extractall(path="dataset", filter="data")

print("Dataset extracted successfully!")