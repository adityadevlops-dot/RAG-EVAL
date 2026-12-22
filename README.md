# 🧠 RAG+Eval — Retrieval, Citations, Evaluation & RL Optimization

A complete, **local-first RAG system** with an evaluation harness and a
DeepSeek-style (GRPO-inspired) reinforcement-learning loop that learns the
best retriever configuration automatically. No API key required.

![architecture](docs/architecture.svg)

## What it does

| Layer | Implementation |
|---|---|
| **Chunking** | Heading-aware splitting (220 words, 40 overlap), stable chunk IDs |
| **Retrieval** | Hybrid: BM25 (lexical) + TF-IDF/dense (semantic), fused with Reciprocal Rank Fusion |
| **Generation** | Cited extractive answers by default; optional OpenAI/Anthropic via env vars |
| **Caching** | SQLite exact + semantic cache (cosine ≥ 0.92) — repeat questions answer in ms |
| **Evaluation** | RAGAS-style metrics: faithfulness, answer relevancy, context recall/precision, citation coverage, answer correctness |
| **RL optimization** | GRPO-style group policy search over `(top_k, bm25_weight, rrf_k)` with a weighted reward |

## Quick start

```powershell
# Windows (one click)
.\run.ps1

# or manually
pip install -r requirements.txt
$env:PYTHONPATH = "src"
python -m uvicorn rag_eval.app:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000** — ask questions, run evals, train the RL loop.

Optional real embeddings: set `EMBEDDING_MODEL=all-MiniLM-L6-v2` and
`pip install sentence-transformers`. Optional LLM answers: set
`LLM_PROVIDER=openai` + `OPENAI_API_KEY` (or `anthropic`).

## API

- `GET /api/health` — pipeline stats & config
- `POST /api/ask` — `{question, config?}` → cited answer + sources + cache status
- `POST /api/eval` — run the eval harness over `data/eval_set.jsonl`
- `POST /api/train` — `{iterations, group_size}` → GRPO training result

## Tests

```bash
python -m pytest tests/ -q
python scripts/run_eval.py        # writes data/eval_results.json
python scripts/train_rl.py        # trains + prints the reward curve
```

## Project layout

```
src/rag_eval/   chunking · embeddings · retriever · cache · generator · pipeline · metrics · evaluator · rl_loop · app
static/         dashboard UI (chat / eval / RL train)
data/corpus/    knowledge base documents
data/eval_set.jsonl
scripts/        run_eval.py · train_rl.py
tests/          pytest suite
docs/           PROJECT_DOCUMENTATION.pdf (full write-up) · USER_GUIDE_AND_ROADMAP.pdf (how to use, how it works, production roadmap)
```

## The GRPO idea (DeepSeek-style)

DeepSeek's GRPO (DeepSeekMath / R1) samples a **group** of candidates per
prompt, scores each with a reward, uses the group mean as baseline, and
reinforces better-than-average candidates — no value network needed.
Here the "policy" is the retriever config, the "reward" is the eval
score, and the optimizer moves the policy toward positive-advantage
configs each iteration. Watch the reward curve climb live in the UI.

## License

MIT
