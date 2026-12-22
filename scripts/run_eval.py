"""CLI: run the eval harness and print/save the report."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rag_eval.cache import AnswerCache
from rag_eval.evaluator import evaluate, load_eval_set
from rag_eval.pipeline import RagPipeline


def main():
    docs = {p.stem: p.read_text(encoding="utf-8")
            for p in (ROOT / "data" / "corpus").glob("*.md")}
    pipeline = RagPipeline(docs, cache=AnswerCache(ROOT / "data" / "cache.sqlite3"))
    report = evaluate(pipeline, load_eval_set(ROOT / "data" / "eval_set.jsonl"))
    out = ROOT / "data" / "eval_results.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"{'metric':<24} score")
    for k, v in report["summary"].items():
        print(f"{k:<24} {v}")
    print(f"\nFull report -> {out}")


if __name__ == "__main__":
    main()
