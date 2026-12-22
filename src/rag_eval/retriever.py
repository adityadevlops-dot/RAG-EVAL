"""Hybrid retrieval: BM25 (lexical) + dense cosine, fused with
Reciprocal Rank Fusion (RRF). Configurable weights — these are the
exact knobs the GRPO-style optimizer tunes later."""
from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass

import numpy as np

from .chunking import Chunk
from .embeddings import get_embedder, cosine


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


@dataclass
class RetrievalConfig:
    top_k: int = 5
    bm25_weight: float = 0.5      # 0..1, rest goes to dense
    rrf_k: int = 60
    min_score: float = 0.0


@dataclass
class ScoredChunk:
    chunk: Chunk
    score: float
    bm25_score: float = 0.0
    dense_score: float = 0.0


class BM25Index:
    def __init__(self, docs: list[list[str]], k1: float = 1.5, b: float = 0.75):
        self.docs = docs
        self.k1, self.b = k1, b
        self.N = len(docs)
        self.avgdl = (sum(len(d) for d in docs) / self.N) if self.N else 1.0
        df = Counter()
        for d in docs:
            df.update(set(d))
        self.idf = {t: math.log(1 + (self.N - n + 0.5) / (n + 0.5)) for t, n in df.items()}
        self.tf = [Counter(d) for d in docs]

    def scores(self, query_tokens: list[str]) -> np.ndarray:
        out = np.zeros(self.N)
        for t in set(query_tokens):
            if t not in self.idf:
                continue
            for i in range(self.N):
                f = self.tf[i].get(t, 0)
                if not f:
                    continue
                dl = len(self.docs[i]) or 1
                denom = f + self.k1 * (1 - self.b + self.b * dl / self.avgdl)
                out[i] += self.idf[t] * f * (self.k1 + 1) / denom
        return out


class HybridRetriever:
    def __init__(self, chunks: list[Chunk], config: RetrievalConfig | None = None,
                 embedder=None):
        self.chunks = chunks
        self.config = config or RetrievalConfig()
        self.embedder = embedder or get_embedder()
        self.embedder.fit([c.text for c in chunks]) if hasattr(self.embedder, "fit") else None
        self.matrix = self.embedder.embed([c.text for c in chunks])
        norms = np.linalg.norm(self.matrix, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        self.matrix = self.matrix / norms
        self.bm25 = BM25Index([_tokens(c.text) for c in chunks])

    def retrieve(self, query: str, config: RetrievalConfig | None = None,
                 top_k: int | None = None) -> list[ScoredChunk]:
        cfg = config or self.config
        k = top_k or cfg.top_k
        q_dense = self.embedder.embed_query(query)
        dense = self.matrix @ (q_dense / (np.linalg.norm(q_dense) or 1.0))
        bm25 = self.bm25.scores(_tokens(query))

        def rank(scores):
            return {int(i): r for r, i in enumerate(np.argsort(-scores))}

        r_dense, r_bm25 = rank(dense), rank(bm25)
        fused: dict[int, float] = defaultdict(float)
        for i in range(len(self.chunks)):
            fused[i] += (1 - cfg.bm25_weight) / (cfg.rrf_k + r_dense[i] + 1)
            fused[i] += cfg.bm25_weight / (cfg.rrf_k + r_bm25[i] + 1)
        order = sorted(fused.items(), key=lambda x: -x[1])[:k]
        return [ScoredChunk(self.chunks[i], s, float(bm25[i]), float(dense[i]))
                for i, s in order if s >= cfg.min_score]
