# Evaluation

## Why evaluation matters

A retrieval augmented generation system can fail in two independent ways: the retriever can fetch the wrong context, or the generator can produce an unsupported answer from the right context. Evaluation separates these failure modes so engineers know what to fix. This project scores every answer on faithfulness, answer relevancy, context recall, context precision, citation coverage, and answer correctness. The eval harness runs a labelled dataset of questions with reference answers through the pipeline and averages each metric. Scores are computed without an LLM judge so evaluation stays cheap, deterministic, and reproducible offline.

## Faithfulness

Faithfulness measures whether the statements in the answer are supported by the retrieved context. In this codebase, an answer sentence counts as supported when at least half of its significant terms appear somewhere in the retrieved chunks. A faithful answer never invents facts that are absent from the context. Low faithfulness usually means the generator is hallucinating or the context was truncated. The metric is computed per sentence and then averaged over the whole answer.

## Answer relevancy

Answer relevancy measures whether the answer actually addresses the question that was asked. It is computed as the fraction of significant question terms that also appear in the answer. A relevant answer repeats the key entities and concepts from the question. Answers that drift off-topic, for example by summarising a neighbouring section, score low on relevancy even when they are faithful. Relevancy therefore complements faithfulness: an answer can be faithful but irrelevant, or relevant but unfaithful.

## Context recall and precision

Context recall measures how much of the reference answer is covered by the retrieved context. It is the fraction of reference answer terms that appear in the retrieved chunks. Low recall means the retriever missed relevant material, which caps the quality any generator can achieve. Context precision measures how much of the retrieved context is actually relevant to the question. High precision means little noise is passed to the generator, which reduces distraction and cost. Together, recall and precision describe retrieval quality from opposite directions.

## Citation coverage

Citation coverage is the fraction of answer sentences that carry at least one citation. Every sentence in this system is extracted from a specific chunk and tagged with that chunk's citation identifier, such as retrieval#4. Citations let a reader audit any claim by opening the exact source chunk. A coverage of 1.0 means every sentence is traceable. Citation coverage is a hard requirement for trustworthy deployments in legal, medical, and financial domains.

## Answer correctness

Answer correctness compares the generated answer against a human-written reference answer. This project computes a term-level F1 score between the answer and the reference, balancing precision and recall of key terms. Correctness is the metric end users actually feel, because it captures whether the system said the right thing. It depends on both retrieval quality and generation quality, so it usually improves last during optimisation. The overall score reported by the harness averages all available metrics.
