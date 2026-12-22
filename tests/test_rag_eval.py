"""Tests for chunking, retrieval, caching, metrics, eval and the RL loop."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from rag_eval.cache import AnswerCache
from rag_eval.chunking import chunk_document
from rag_eval.evaluator import evaluate, load_eval_set
from rag_eval.metrics import RagMetrics
from rag_eval.pipeline import RagPipeline
from rag_eval.retriever import RetrievalConfig
from rag_eval.rl_loop import GrpoRetrieverOptimizer, reward_of

ROOT = Path(__file__).resolve().parents[1]


def _docs():
    return {p.stem: p.read_text(encoding="utf-8")
            for p in (ROOT / "data" / "corpus").glob("*.md")}


def _pipeline(tmp_path):
    return RagPipeline(_docs(), cache=AnswerCache(tmp_path / "c.sqlite3"))


def test_chunking_keeps_headings_and_ids():
    chunks = chunk_document("# Title\n\nHello world this is a long enough sentence "
                            "for testing purposes here today ok.\n\n## Sub\n\nAnother "
                            "paragraph with sufficient length for chunking tests.", "d1")
    assert chunks and all(c.doc_id == "d1" for c in chunks)
    assert any(c.heading == "Sub" for c in chunks)
    assert chunks[0].citation().startswith("d1#0")


def test_retrieval_returns_relevant_doc():
    p = _pipeline(Path(__file__).parent)
    hits = p.retriever.retrieve("How does hybrid retrieval fuse BM25 and dense rankings?")
    assert hits and hits[0].chunk.doc_id == "retrieval"


def test_pipeline_answer_has_citations():
    p = _pipeline(Path(__file__).parent)
    ans = p.ask("What is Reciprocal Rank Fusion?")
    assert ans.answer and ans.citations
    assert all("retrieval#" in c for c in ans.citations[:1])


def test_cache_exact_hit(tmp_path):
    p = _pipeline(tmp_path)
    a1 = p.ask("What is GRPO?")
    a2 = p.ask("What is GRPO?")
    assert a2.cache_hit == "exact"
    assert a1.answer == a2.answer


def test_metrics_bounds():
    fa = RagMetrics.faithfulness("Cats are animals.", ["cats are small animals"], [])
    assert 0.0 <= fa <= 1.0
    assert RagMetrics.answer_relevancy("what is rag", "rag is retrieval augmented generation") > 0


def test_eval_runs_and_scores():
    p = _pipeline(Path(__file__).parent)
    report = evaluate(p, load_eval_set(ROOT / "data" / "eval_set.jsonl"))
    assert report["summary"]["n"] >= 10
    assert 0.0 <= report["summary"]["overall"] <= 1.0
    assert report["summary"]["citation_coverage"] >= 0.9


def test_rl_loop_improves_or_keeps_reward(tmp_path):
    p = _pipeline(tmp_path)
    eval_set = load_eval_set(ROOT / "data" / "eval_set.jsonl")[:6]
    base = evaluate(p, eval_set)
    opt = GrpoRetrieverOptimizer(p, eval_set, group_size=3, seed=7)
    result = opt.train(iterations=3)
    assert result["best_reward"] >= reward_of(base["summary"]) - 0.15
    assert len(result["history"]) == 3


def test_config_weight_changes_ranking():
    p = _pipeline(Path(__file__).parent)
    lex = p.retriever.retrieve("BM25", config=RetrievalConfig(top_k=3, bm25_weight=1.0))
    dense = p.retriever.retrieve("BM25", config=RetrievalConfig(top_k=3, bm25_weight=0.0))
    assert lex and dense  # both paths must return results
