import os
import requests
import tarfile

os.makedirs("dataset", exist_ok=True)

url = "https://spamassassin.apache.org/old/publiccorpus/20030228_easy_ham.tar.bz2"

file_path = "dataset/easy_ham.tar.bz2"

print("Downloading legitimate email dataset...")

response = requests.get(url, timeout=120)
response.raise_for_status()

with open(file_path, "wb") as file:
    file.write(response.content)

print("Download completed!")

print("Extracting dataset...")

with tarfile.open(file_path, "r:bz2") as tar:
    tar.extractall(path="dataset", filter="data")

print("Legitimate email dataset extracted successfully!")