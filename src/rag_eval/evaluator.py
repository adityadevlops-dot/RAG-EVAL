"""Evaluation harness: run a labelled eval set through the pipeline,
score every answer, and produce a dataset-level report.

Eval set format (JSONL):
  {"question": "...", "reference_answer": "...", "expected_docs": ["id", ...]}
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from .metrics import RagMetrics
from .pipeline import RagPipeline
from .retriever import RetrievalConfig


def load_eval_set(path: str | Path) -> list[dict]:
    items = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            items.append(json.loads(line))
    return items


def evaluate(pipeline: RagPipeline, eval_set: list[dict],
             config: RetrievalConfig | None = None,
             use_cache: bool = False) -> dict:
    rows = []
    for item in eval_set:
        # eval measures retrieval+generation honestly: bypass cache
        ans = pipeline.ask(item["question"], config=config) \
            if use_cache else _ask_uncached(pipeline, item["question"], config)
        m = RagMetrics.score(item["question"], ans, item.get("reference_answer"))
        expected = item.get("expected_docs") or []
        retrieved_docs = [c["doc_id"] for c in ans.contexts]
        doc_hit = (sum(1 for d in expected if d in retrieved_docs) / len(expected)
                   if expected else None)
        rows.append({"question": item["question"], "answer": ans.answer,
                     "citations": ans.citations, "metrics": m,
                     "expected_doc_hit_rate": doc_hit,
                     "latency_ms": ans.latency_ms})
    keys = ["faithfulness", "answer_relevancy", "context_recall",
            "context_precision", "citation_coverage", "answer_correctness",
            "overall"]
    summary = {}
    for k in keys:
        vals = [r["metrics"][k] for r in rows if r["metrics"].get(k) is not None]
        summary[k] = round(sum(vals) / len(vals), 4) if vals else None
    hit_vals = [r["expected_doc_hit_rate"] for r in rows
                if r["expected_doc_hit_rate"] is not None]
    summary["expected_doc_hit_rate"] = round(sum(hit_vals) / len(hit_vals), 4) if hit_vals else None
    summary["n"] = len(rows)
    summary["mean_latency_ms"] = round(sum(r["latency_ms"] for r in rows) / max(len(rows), 1), 2)
    return {"summary": summary, "results": rows,
            "evaluated_at": time.strftime("%Y-%m-%d %H:%M:%S")}


def _ask_uncached(pipeline: RagPipeline, question: str,
                  config: RetrievalConfig | None):
    import time as _t
    t0 = _t.perf_counter()
    from .generator import llm_generate
    hits = pipeline.retriever.retrieve(question, config=config)
    gen = llm_generate(question, hits) or pipeline.generator.generate(question, hits)
    from .pipeline import Answer
    return Answer(question=question, answer=gen["answer"],
                  citations=gen["citations"], sentences=gen.get("sentences", []),
                  contexts=[{"citation": h.chunk.citation(), "doc_id": h.chunk.doc_id,
                             "heading": h.chunk.heading, "text": h.chunk.text,
                             "score": round(h.score, 6), "bm25": round(h.bm25_score, 4),
                             "dense": round(h.dense_score, 4)} for h in hits],
                  cache_hit="bypassed",
                  latency_ms=round((_t.perf_counter() - t0) * 1000, 2))
