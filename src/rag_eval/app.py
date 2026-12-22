"""FastAPI backend for the RAG + Eval dashboard.

Serves the single-page UI from static/index.html and exposes:
  GET  /api/health          pipeline stats
  POST /api/ask             ask a question (cached, cited)
  POST /api/eval            run the eval harness
  POST /api/train           run the GRPO-style RL loop (background-safe)
  GET  /api/docs            list corpus documents
"""
from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .cache import AnswerCache
from .chunking import chunk_corpus
from .evaluator import evaluate, load_eval_set
from .generator import ExtractiveGenerator
from .pipeline import RagPipeline
from .retriever import HybridRetriever, RetrievalConfig
from .rl_loop import GrpoRetrieverOptimizer

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
STATIC = ROOT / "static"

app = FastAPI(title="RAG + Eval", version="1.0.0")

_state: dict = {}


def load_corpus() -> dict[str, str]:
    docs = {}
    for p in sorted((DATA / "corpus").glob("*.md")):
        docs[p.stem] = p.read_text(encoding="utf-8")
    for p in sorted((DATA / "corpus").glob("*.txt")):
        docs[p.stem] = p.read_text(encoding="utf-8")
    return docs


def get_pipeline() -> RagPipeline:
    if "pipeline" not in _state:
        docs = load_corpus()
        cfg = RetrievalConfig(top_k=5, bm25_weight=0.5)
        _state["pipeline"] = RagPipeline(
            docs, config=cfg,
            cache=AnswerCache(DATA / "cache.sqlite3"))
        _state["docs"] = docs
    return _state["pipeline"]


@app.on_event("startup")
async def _startup():
    get_pipeline()


@app.get("/api/health")
def health():
    p = get_pipeline()
    return {"ok": True, **p.stats(), "config": p.config.__dict__}


@app.get("/api/docs")
def docs_list():
    p = get_pipeline()
    return {"documents": [{"doc_id": d, "chars": len(t)} for d, t in
                          sorted(_state["docs"].items())],
            "chunks": len(p.chunks)}


@app.post("/api/ask")
async def ask(req: Request):
    body = await req.json()
    q = (body.get("question") or "").strip()
    if not q:
        return JSONResponse({"error": "question is required"}, status_code=400)
    p = get_pipeline()
    cfg = None
    if "config" in body and isinstance(body["config"], dict):
        c = body["config"]
        cfg = RetrievalConfig(top_k=int(c.get("top_k", p.config.top_k)),
                              bm25_weight=float(c.get("bm25_weight", p.config.bm25_weight)),
                              rrf_k=int(c.get("rrf_k", p.config.rrf_k)))
    ans = await asyncio.to_thread(p.ask, q, None, cfg)
    return ans.to_dict()


@app.post("/api/eval")
async def run_eval(req: Request):
    p = get_pipeline()
    eval_set = load_eval_set(DATA / "eval_set.jsonl")
    return await asyncio.to_thread(evaluate, p, eval_set)


@app.post("/api/train")
async def train(req: Request):
    body = await req.json() if await req.body() else {}
    iterations = int(body.get("iterations", 6))
    p = get_pipeline()
    eval_set = load_eval_set(DATA / "eval_set.jsonl")

    def _run():
        opt = GrpoRetrieverOptimizer(p, eval_set, group_size=int(body.get("group_size", 4)))
        return opt.train(iterations=iterations)

    result = await asyncio.to_thread(_run)
    # adopt the learned config as the live policy
    bc = result["best_config"]
    p.config = RetrievalConfig(**bc)
    p.retriever.config = p.config
    p.cache.clear()
    return result


@app.get("/api/history")
def history():
    return {"history": _state.get("train_history", [])}


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


if STATIC.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC)), name="static")
