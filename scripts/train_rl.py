"""CLI: train the GRPO-style retriever optimizer."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rag_eval.cache import AnswerCache
from rag_eval.evaluator import load_eval_set
from rag_eval.pipeline import RagPipeline
from rag_eval.rl_loop import GrpoRetrieverOptimizer


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--iterations", type=int, default=8)
    ap.add_argument("--group-size", type=int, default=4)
    args = ap.parse_args()

    docs = {p.stem: p.read_text(encoding="utf-8")
            for p in (ROOT / "data" / "corpus").glob("*.md")}
    pipeline = RagPipeline(docs, cache=AnswerCache(ROOT / "data" / "cache.sqlite3"))
    opt = GrpoRetrieverOptimizer(pipeline, load_eval_set(ROOT / "data" / "eval_set.jsonl"),
                                 group_size=args.group_size)

    def cb(e):
        print(f"iter {e['iteration']:>2}  group={[round(r,3) for r in e['group_rewards']]}"
              f"  mean={e['group_mean']}  best={e['best_reward']}")

    result = opt.train(iterations=args.iterations, progress=cb)
    print("\nBest config:", result["best_config"], "reward:", result["best_reward"])
    print("Final summary:", result["final_summary"])
    out = ROOT / "data" / "rl_results.json"
    out.write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
