# RL Optimization

## GRPO background

Group Relative Policy Optimization (GRPO) is the reinforcement learning algorithm popularised by DeepSeekMath and DeepSeek-R1. Instead of training a separate value network to estimate baselines, GRPO samples a group of candidate outputs for the same prompt. Every candidate receives a reward from a reward model or from verifiable checks such as exact answers. The baseline for each candidate is simply the mean reward of its group. The advantage of a candidate is its reward minus the group mean, so candidates that beat their siblings are reinforced and weaker ones are discouraged. This makes GRPO memory efficient and stable, which is why DeepSeek used it to train reasoning models.

## GRPO in this project

This project applies the GRPO idea to retriever configuration search. The policy is not a neural network; it is the triple of top_k, bm25_weight, and rrf_k that controls hybrid retrieval. Each training iteration samples a group of four configurations around the current policy. Every configuration is scored by running the full evaluation set and computing a weighted reward from faithfulness, correctness, recall, relevancy, precision, and citation coverage. Candidates with positive advantage pull the policy toward themselves, weighted by their advantage. The best configuration ever seen is retained and adopted as the live policy when training ends.

## Reward design

The reward in this project is a weighted average of the evaluation metrics. Faithfulness receives the largest weight because unsupported answers are the most dangerous failure mode. Answer correctness receives the second largest weight because it reflects end user value. Context recall, answer relevancy, context precision, and citation coverage share the remaining weight. A single scalar reward keeps the policy update simple while still reflecting the multi-objective nature of RAG quality. Reward shaping like this mirrors how DeepSeek combined accuracy rewards with format rewards during RL training.

## Caching

The answer cache stores generated answers in a SQLite database keyed by a hash of the normalised question. Exact cache hits return in a few milliseconds without any retrieval or generation. A semantic cache additionally compares the new question embedding against cached question embeddings. When cosine similarity exceeds a threshold of 0.92, the cached answer is reused because it was grounded in essentially the same context. Cache hits are flagged in the API response so users can distinguish fresh answers from reused ones. The cache is cleared whenever the retriever configuration changes, because old answers were produced under a different policy.

## System architecture

The system has four layers. The chunking layer splits documents into heading-aware chunks with stable identifiers. The retrieval layer fuses BM25 and dense rankings with Reciprocal Rank Fusion. The generation layer produces extractive cited answers by default and can optionally call an LLM provider. The evaluation and RL layers sit above the pipeline, measuring quality and optimising the retriever policy. A FastAPI backend exposes ask, eval, and train endpoints, and a single-page dashboard visualises chat, metrics, and the reward curve. Everything runs locally with no API key required.
