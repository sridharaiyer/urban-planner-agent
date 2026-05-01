from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

from backend.data_loader import load_data

_vectorizer: TfidfVectorizer | None = None
_tfidf_matrix = None
_documents: list[str] = []


def initialize():
    """Pre-build the TF-IDF index on startup."""
    global _vectorizer, _tfidf_matrix, _documents
    if _vectorizer is not None:
        return
    df = load_data()
    _documents = []
    for _, row in df.iterrows():
        doc = (
            f"Year:{row['Year']} Month:{row['Month']} "
            f"{row['Weekend?']} Hour:{row['Hour']} "
            f"CollisionType:{row['Collision Type']} "
            f"InjuryType:{row['Injury Type']} "
            f"PrimaryFactor:{row['Primary Factor']} "
            f"Location:{row['Reported_Location']}"
        )
        _documents.append(doc)
    _vectorizer = TfidfVectorizer(stop_words="english", max_features=5000)
    _tfidf_matrix = _vectorizer.fit_transform(_documents)


def search(query: str, top_k: int = 10) -> list[dict]:
    """Search crash records using TF-IDF cosine similarity."""
    global _vectorizer, _tfidf_matrix
    if _vectorizer is None:
        initialize()
    query_vec = _vectorizer.transform([query])
    scores = cosine_similarity(query_vec, _tfidf_matrix).flatten()
    top_indices = np.argsort(scores)[-top_k:][::-1]
    df = load_data()
    results = []
    for idx in top_indices:
        if scores[idx] > 0:
            row = df.iloc[idx]
            results.append({
                "score": round(float(scores[idx]), 4),
                "year": int(row["Year"]),
                "month": int(row["Month"]),
                "weekend": row["Weekend?"],
                "hour": int(row["Hour"]),
                "collision_type": row["Collision Type"],
                "injury_type": row["Injury Type"],
                "primary_factor": row["Primary Factor"],
                "location": row["Reported_Location"],
            })
    return results
