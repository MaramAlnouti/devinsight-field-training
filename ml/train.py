"""Train and evaluate the issue category classifier."""
import platform
from pathlib import Path

import joblib
import pandas as pd
import sklearn
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

SEED = 42
FOLDER = Path(__file__).parent

# 1) Load and inspect the data
data = pd.read_csv(FOLDER / "issues.csv")
missing = int(data.isna().sum().sum())
repeated = int(data["text"].str.lower().str.strip().duplicated().sum())
data = data.dropna().drop_duplicates(subset="text")

# 2) Split BEFORE training
train_x, test_x, train_y, test_y = train_test_split(
    data["text"], data["category"], test_size=0.25, random_state=SEED, stratify=data["category"]
)

# 3) Baseline: always guess the most common category
baseline = DummyClassifier(strategy="most_frequent").fit(train_x, train_y)

# 4) Model: TF-IDF and Logistic Regression in one pipeline
model = make_pipeline(TfidfVectorizer(stop_words="english"), LogisticRegression(max_iter=1000))
model.fit(train_x, train_y)

# 5) Evaluate on the test data only
predicted = model.predict(test_x)
labels = sorted(data["category"].unique())
errors = [(t, real, p) for t, real, p in zip(test_x, test_y, predicted) if real != p]

lines = [
    "# Evaluation Results",
    "",
    f"- Seed: {SEED}",
    f"- Python {platform.python_version()}, scikit-learn {sklearn.__version__}, pandas {pd.__version__}",
    f"- Missing values: {missing}, repeated texts: {repeated}",
    f"- Training examples: {len(train_x)}, test examples: {len(test_x)}",
    "",
    f"**Baseline accuracy:** {accuracy_score(test_y, baseline.predict(test_x)):.2f}",
    f"**Model accuracy:** {accuracy_score(test_y, predicted):.2f}",
    "",
    "## Baseline report",
    "```",
    classification_report(test_y, baseline.predict(test_x), zero_division=0),
    "```",
    "## Model report",
    "```",
    classification_report(test_y, predicted, zero_division=0),
    "```",
    "## Confusion matrix (rows = real, columns = predicted)",
    "```",
    pd.DataFrame(confusion_matrix(test_y, predicted, labels=labels), index=labels, columns=labels).to_string(),
    "```",
    f"## Wrong predictions ({len(errors)})",
    "| Text | Real | Predicted |",
    "|---|---|---|",
]
lines += [f"| {t} | {real} | {p} |" for t, real, p in errors]
(FOLDER / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

joblib.dump(model, FOLDER / "model.joblib")
print("\n".join(lines))
