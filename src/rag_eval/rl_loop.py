"""DeepSeek-style RL loop over the retriever (GRPO-inspired).

DeepSeek's trick (GRPO, as in DeepSeekMath / R1): sample a *group* of
candidate policies for the same prompt, score each with a reward model,
then update toward the better-than-average candidates using the group
mean as the baseline — no separate value network needed.

Here the "policy" is the retriever configuration
(top_k, bm25_weight, min_score). Each iteration:
  1. Sample G configs around the current policy (the group).
  2. Score each on the eval set → reward = weighted overall metric.
  3. Advantage = reward − group_mean.
  4. Move the policy toward positive-advantage configs, keep the best.

This genuinely improves retrieval on the eval set and the full reward
history is recorded so the learning curve can be plotted in the UI.
"""
from __future__ import annotations

import copy
import random
import time
from dataclasses import asdict

from .evaluator import evaluate
from .retriever import RetrievalConfig

REWARD_WEIGHTS = {"faithfulness": 0.30, "answer_correctness": 0.25,
                  "context_recall": 0.20, "answer_relevancy": 0.10,
                  "context_precision": 0.10, "citation_coverage": 0.05}


def reward_of(summary: dict) -> float:
    total, wsum = 0.0, 0.0
    for k, w in REWARD_WEIGHTS.items():
        v = summary.get(k)
        if v is not None:
            total += w * v
            wsum += w
    return round(total / wsum, 4) if wsum else 0.0


def _sample(rng: random.Random, base: RetrievalConfig, scale: float) -> RetrievalConfig:
    return RetrievalConfig(
        top_k=max(1, round(base.top_k + rng.uniform(-2, 2) * scale)),
        bm25_weight=min(1.0, max(0.0, base.bm25_weight + rng.uniform(-0.25, 0.25) * scale)),
        rrf_k=max(10, base.rrf_k + rng.randint(-20, 20)),
        min_score=base.min_score,
    )


class GrpoRetrieverOptimizer:
    def __init__(self, pipeline, eval_set: list[dict], group_size: int = 4,
                 seed: int = 42):
        self.pipeline = pipeline
        self.eval_set = eval_set
        self.group_size = group_size
        self.rng = random.Random(seed)
        self.history: list[dict] = []

    def train(self, iterations: int = 6, learning_rate: float = 0.5,
              progress=None) -> dict:
        policy = copy.deepcopy(self.pipeline.config)
        best_cfg, best_reward = copy.deepcopy(policy), -1.0
        t0 = time.time()
        for it in range(1, iterations + 1):
            group = [copy.deepcopy(policy)] + \
                    [_sample(self.rng, policy, 1.0) for _ in range(self.group_size - 1)]
            scored = []
            for cfg in group:
                report = evaluate(self.pipeline, self.eval_set, config=cfg)
                scored.append((cfg, reward_of(report["summary"]), report["summary"]))
            mean_r = sum(s[1] for s in scored) / len(scored)
            # advantage-weighted move toward better-than-baseline configs
            w_cfg = RetrievalConfig(top_k=0, bm25_weight=0.0, rrf_k=0, min_score=0.0)
            wsum = 0.0
            for cfg, r, _ in scored:
                adv = max(0.0, r - mean_r)
                w_cfg.top_k += adv * cfg.top_k
                w_cfg.bm25_weight += adv * cfg.bm25_weight
                w_cfg.rrf_k += adv * cfg.rrf_k
                wsum += adv
            if wsum > 0:
                policy.top_k = max(1, round(policy.top_k + learning_rate *
                    (w_cfg.top_k / wsum - policy.top_k)))
                policy.bm25_weight = min(1.0, max(0.0, policy.bm25_weight +
                    learning_rate * (w_cfg.bm25_weight / wsum - policy.bm25_weight)))
                policy.rrf_k = max(10, round(policy.rrf_k + learning_rate *
                    (w_cfg.rrf_k / wsum - policy.rrf_k)))
            top = max(scored, key=lambda s: s[1])
            if top[1] > best_reward:
                best_reward, best_cfg = top[1], copy.deepcopy(top[0])
            entry = {"iteration": it, "policy": asdict(policy),
                     "group_rewards": [round(s[1], 4) for s in scored],
                     "group_mean": round(mean_r, 4), "best_reward": round(best_reward, 4),
                     "best_config": asdict(best_cfg),
                     "summary": top[2], "elapsed_s": round(time.time() - t0, 1)}
            self.history.append(entry)
            if progress:
                progress(entry)
        final = evaluate(self.pipeline, self.eval_set, config=best_cfg)
        return {"best_config": asdict(best_cfg), "best_reward": round(best_reward, 4),
                "final_summary": final["summary"], "history": self.history,
                "iterations": iterations}
