"""End-to-end pipeline: cache → retrieve → generate → cache.

Every answer carries: retrieved chunks with scores, per-sentence
citations, latency timings and cache status — exactly the signals the
eval harness and RL loop need.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

from .cache import AnswerCache
from .chunking import chunk_corpus
from .generator import ExtractiveGenerator, llm_generate
from .retriever import HybridRetriever, RetrievalConfig


@dataclass
class Answer:
    question: str
    answer: str
    citations: list[str] = field(default_factory=list)
    sentences: list[dict] = field(default_factory=list)
    contexts: list[dict] = field(default_factory=list)
    cache_hit: str = "none"
    latency_ms: float = 0.0
    generator: str = "extractive"

    def to_dict(self):
        return {k: getattr(self, k) for k in
                ("question", "answer", "citations", "sentences", "contexts",
                 "cache_hit", "latency_ms", "generator")}


class RagPipeline:
    def __init__(self, docs: dict[str, str], config: RetrievalConfig | None = None,
                 embedder=None, generator=None, cache: AnswerCache | None = None,
                 chunk_size: int = 220, overlap: int = 40, use_cache: bool = True):
        self.chunks = chunk_corpus(docs, chunk_size, overlap)
        self.config = config or RetrievalConfig()
        self.retriever = HybridRetriever(self.chunks, self.config, embedder)
        self.generator = generator or ExtractiveGenerator()
        self.use_cache = use_cache
        self.cache = cache or AnswerCache()

    # -- ask ------------------------------------------------------------
    def ask(self, question: str, top_k: int | None = None,
            config: RetrievalConfig | None = None) -> Answer:
        t0 = time.perf_counter()
        if self.use_cache:
            hit = self.cache.get_exact(question)
            if hit:
                hit["cache_hit"], hit["latency_ms"] = "exact", round(
                    (time.perf_counter() - t0) * 1000, 2)
                return Answer(**{k: hit[k] for k in Answer.__dataclass_fields__
                                 if k in hit})
            sem = self.cache.get_semantic(question, self.retriever.embedder)
            if sem:
                sem["cache_hit"] = "semantic"
                sem["latency_ms"] = round((time.perf_counter() - t0) * 1000, 2)
                return Answer(**{k: sem[k] for k in Answer.__dataclass_fields__
                                 if k in sem})

        hits = self.retriever.retrieve(question, config=config, top_k=top_k)
        gen = llm_generate(question, hits) or self.generator.generate(question, hits)
        ans = Answer(
            question=question,
            answer=gen["answer"],
            citations=gen["citations"],
            sentences=gen.get("sentences", []),
            contexts=[{"citation": h.chunk.citation(), "doc_id": h.chunk.doc_id,
                       "heading": h.chunk.heading, "text": h.chunk.text,
                       "score": round(h.score, 6), "bm25": round(h.bm25_score, 4),
                       "dense": round(h.dense_score, 4)} for h in hits],
            latency_ms=round((time.perf_counter() - t0) * 1000, 2),
            generator="llm" if gen is not None and llm_generate.__defaults__ is None else "extractive",
        )
        if self.use_cache:
            self.cache.put(question, ans.to_dict(), self.retriever.embedder)
        return ans

    # -- corpus helpers --------------------------------------------------
    def stats(self):
        return {"documents": len({c.doc_id for c in self.chunks}),
                "chunks": len(self.chunks),
                "embedder": getattr(self.retriever.embedder, "name", "custom"),
                "cache": self.cache.stats() if self.use_cache else {"entries": 0}}
