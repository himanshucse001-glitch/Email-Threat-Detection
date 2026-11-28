
import pandas as pd
import joblib
import os

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix
)

# Create model directory
os.makedirs("models", exist_ok=True)
os.makedirs("reports", exist_ok=True)

print("Loading master dataset...")

# Load dataset
df = pd.read_csv(
    "dataset/master_email_dataset.csv"
)

# Handle missing values
df["subject"] = df["subject"].fillna("")
df["body"] = df["body"].fillna("")

# Combine subject and body
df["email_text"] = (
    df["subject"].astype(str)
    + " "
    + df["body"].astype(str)
)

# Remove empty emails
df = df[df["email_text"].str.strip() != ""].copy()

# Prepare input and output
X = df["email_text"]
y = df["label"].astype(str).str.lower().str.strip()

print("\nDataset size:", len(df))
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

print("\nTraining samples:", len(X_train))
print("Testing samples:", len(X_test))


# MODEL 1: NAIVE BAYES BASELINE

print("\nTraining Naive Bayes model...")

nb_model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            max_features=20000,
            ngram_range=(1, 2),
            stop_words="english"
        )
    ),
    (
        "classifier",
        MultinomialNB()
    )
])

nb_model.fit(X_train, y_train)

nb_predictions = nb_model.predict(X_test)

nb_f1 = f1_score(
    y_test,
    nb_predictions,
    average="macro"
)

print("\nNAIVE BAYES RESULTS")

print("Macro F1:", round(nb_f1, 4))

print(classification_report(
    y_test,
    nb_predictions,
    zero_division=0
))


# MODEL 2: LOGISTIC REGRESSION

print("\nTraining Logistic Regression model...")

lr_model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            max_features=20000,
            ngram_range=(1, 2),
            stop_words="english"
        )
    ),
    (
        "classifier",
        LogisticRegression(
            max_iter=1000,
            class_weight="balanced"
        )
    )
])

lr_model.fit(X_train, y_train)

lr_predictions = lr_model.predict(X_test)

lr_f1 = f1_score(
    y_test,
    lr_predictions,
    average="macro"
)

print("\nLOGISTIC REGRESSION RESULTS")

print("Macro F1:", round(lr_f1, 4))

print(classification_report(
    y_test,
    lr_predictions,
    zero_division=0
))


# Save models
joblib.dump(
    nb_model,
    "models/naive_bayes_model.pkl"
)

joblib.dump(
    lr_model,
    "models/logistic_regression_model.pkl"
)


# Save comparison report
comparison = pd.DataFrame({
    "Model": [
        "Naive Bayes",
        "Logistic Regression"
    ],
    "Macro_F1": [
        nb_f1,
        lr_f1
    ]
})

comparison.to_csv(
    "reports/model_comparison.csv",
    index=False
)

# Save confusion matrices
for name, predictions in [
    ("naive_bayes", nb_predictions),
    ("logistic_regression", lr_predictions)
]:

    cm = confusion_matrix(
        y_test,
        predictions,
        labels=sorted(y.unique())
    )

    pd.DataFrame(
        cm,
        index=sorted(y.unique()),
        columns=sorted(y.unique())
    ).to_csv(
        f"reports/{name}_confusion_matrix.csv"
    )


print("\n================================")
print("MODEL TRAINING COMPLETED!")
print("================================")

print("\nSaved models:")
print("models/naive_bayes_model.pkl")
print("models/logistic_regression_model.pkl")

print("\nSaved reports:")
print("reports/model_comparison.csv")
