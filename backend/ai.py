"""Category prediction and duplicate suggestions."""
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

MODEL_PATH = Path(__file__).parent.parent / "ml" / "model.joblib"
# Only load a model file that we trained ourselves.
model = joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None

THRESHOLD = 0.3


def predict_category(text: str) -> str | None:
    if model is None:
        return None
    return str(model.predict([text])[0])


def similar_issues(issue, others, limit=3):
    """Return (issue, score) pairs with similar wording."""
    others = [o for o in others if o.id != issue.id]
    if not others:
        return []
    texts = [f"{i.title} {i.description}" for i in [issue, *others]]
    try:
        matrix = TfidfVectorizer(stop_words="english").fit_transform(texts)
    except ValueError:  # no useful words
        return []
    scores = cosine_similarity(matrix[0], matrix[1:])[0]
    pairs = sorted(zip(others, scores), key=lambda p: p[1], reverse=True)
    return [(o, round(float(s), 2)) for o, s in pairs if s >= THRESHOLD][:limit]
