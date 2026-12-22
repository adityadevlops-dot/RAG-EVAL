"""Embeddings with a graceful fallback.

Default backend is TF-IDF (fast, fully offline, deterministic).
If `sentence-transformers` is installed and EMBEDDING_MODEL is set,
a real dense embedding model is used instead.
"""
from __future__ import annotations

import os
import numpy as np


class TfidfEmbedder:
    name = "tfidf"

    def __init__(self, max_features: int = 20000):
        from sklearn.feature_extraction.text import TfidfVectorizer
        self.vectorizer = TfidfVectorizer(max_features=max_features,
                                          ngram_range=(1, 2), sublinear_tf=True)
        self._fitted = False

    def fit(self, texts: list[str]):
        self.vectorizer.fit(texts)
        self._fitted = True
        return self

    def embed(self, texts: list[str]) -> np.ndarray:
        if not self._fitted:
            self.fit(texts)
        return self.vectorizer.transform(texts).toarray().astype(np.float32)

    def embed_query(self, text: str) -> np.ndarray:
        return self.embed([text])[0]


class SentenceTransformerEmbedder:
    name = "sentence-transformers"

    def __init__(self, model: str = "all-MiniLM-L6-v2"):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer(model)

    def fit(self, texts: list[str]):
        return self

    def embed(self, texts: list[str]) -> np.ndarray:
        return self.model.encode(texts, normalize_embeddings=True).astype(np.float32)

    def embed_query(self, text: str) -> np.ndarray:
        return self.embed([text])[0]


def get_embedder():
    model = os.getenv("EMBEDDING_MODEL", "").strip()
    if model:
        try:
            return SentenceTransformerEmbedder(model)
        except Exception:
            pass
    return TfidfEmbedder()


def cosine(a: np.ndarray, b: np.ndarray) -> float:
    denom = (np.linalg.norm(a) * np.linalg.norm(b))
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)
