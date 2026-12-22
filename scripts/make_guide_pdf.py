"""Generate docs/USER_GUIDE_AND_ROADMAP.pdf with reportlab."""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "USER_GUIDE_AND_ROADMAP.pdf"

ss = getSampleStyleSheet()
TITLE = ParagraphStyle("t", parent=ss["Title"], fontSize=26, leading=31,
                       textColor=colors.HexColor("#3b2fb8"))
SUB = ParagraphStyle("s", parent=ss["Normal"], alignment=TA_CENTER, fontSize=12.5,
                     leading=17, textColor=colors.HexColor("#555577"))
H1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=16, leading=21,
                    textColor=colors.HexColor("#3b2fb8"), spaceBefore=14, spaceAfter=7)
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=12.5, leading=17,
                    textColor=colors.HexColor("#222244"), spaceBefore=10, spaceAfter=4)
BODY = ParagraphStyle("b", parent=ss["Normal"], fontSize=10.5, leading=15,
                      alignment=TA_JUSTIFY, spaceAfter=5)
BULLET = ParagraphStyle("bu", parent=BODY, leftIndent=14, bulletIndent=4,
                        spaceAfter=3, alignment=0)
CODE = ParagraphStyle("c", parent=ss["Code"], fontSize=9, leading=12.5,
                      backColor=colors.HexColor("#f2f2fa"), borderPadding=7, spaceAfter=7)
SMALL = ParagraphStyle("sm", parent=BODY, fontSize=8.5, textColor=colors.HexColor("#666688"))
CAP = ParagraphStyle("cap", parent=BODY, fontSize=9, textColor=colors.HexColor("#555577"),
                     spaceBefore=2, spaceAfter=8)


def P(t, style=BODY):
    return Paragraph(t, style)


def UL(items):
    return [Paragraph(f"<bullet>&bull;</bullet> {i}", BULLET) for i in items]


def T(data, widths, header=True):
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    style = [("FONTSIZE", (0, 0), (-1, -1), 9.3),
             ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c9c9e0")),
             ("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("TOPPADDING", (0, 0), (-1, -1), 4.5),
             ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
             ("LEFTPADDING", (0, 0), (-1, -1), 6)]
    if header:
        style += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#3b2fb8")),
                  ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                  ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                  ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                   [colors.HexColor("#f6f6fc"), colors.white])]
    t.setStyle(TableStyle(style))
    return t


def page_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#8888aa"))
    canvas.drawString(18 * mm, 10 * mm, "RAG+Eval — User Guide & Production Roadmap")
    canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build():
    s = []
    # ---------------- cover ----------------
    s += [Spacer(1, 36 * mm), P("RAG + EVAL", TITLE),
          P("User Guide, Use Cases &amp; Roadmap to Production", SUB),
          Spacer(1, 8 * mm),
          P("How to run it · how to use every feature · where it creates value in industry ·<br/>"
            "what production-grade metrics to track · how to grow it into a flagship project", SUB),
          Spacer(1, 16 * mm),
          P("Companion to PROJECT_DOCUMENTATION.pdf (which explains what was built and how). "
            "This guide explains how to operate it, how everything works under the hood (Section 3), "
            "where it is useful, and what to build next.", SUB),
          Spacer(1, 10 * mm),
          P("Repository: github.com/adityadevlops-dot/RAG-EVAL", SUB),
          PageBreak()]

    # ---------------- 1. quick start ----------------
    s += [P("1. Quick start (copy-paste)", H1),
          P("Requirements: Python 3.10+ (built on 3.13). Everything runs offline on CPU — no GPU, no API key."),
          P("Windows — one command:", BODY),
          Paragraph("cd Desktop\\rag+eval<br/>.\\run.ps1", CODE),
          P("macOS / Linux:", BODY),
          Paragraph("cd Desktop/rag+eval<br/>python3 -m venv .venv &amp;&amp; source .venv/bin/activate<br/>"
                    "pip install -r requirements.txt<br/>"
                    "PYTHONPATH=src python -m uvicorn rag_eval.app:app --host 127.0.0.1 --port 8000", CODE),
          P("Then open <b>http://127.0.0.1:8000</b> in Chrome. The server is healthy when the top-right "
            "pill says “online · tfidf · 16 chunks”."),
          P("Verify the install in 3 commands:", BODY),
          Paragraph("python -m pytest tests/ -q          # 8 tests should pass<br/>"
                    "python scripts/run_eval.py         # prints eval scorecard, writes data/eval_results.json<br/>"
                    "python scripts/train_rl.py         # runs GRPO loop, writes data/rl_results.json", CODE),
          P("Stop the server with Ctrl+C in its window. Your data stays in <b>data/</b> (corpus, eval set, "
            "SQLite cache). Delete <b>data/cache.sqlite3</b> any time to force fresh answers."),
          P("Troubleshooting", H2),
          T([["Symptom", "Fix"],
             ["Port 8000 already in use", "Run on another port: --port 8001, or close the old server window"],
             ["'No module named rag_eval'", "Set PYTHONPATH=src (PowerShell: $env:PYTHONPATH='src')"],
             ["Dashboard shows 'server offline'", "Make sure the uvicorn window is still open and on port 8000"],
             ["Answers don't change after editing corpus", "Restart the server and delete data/cache.sqlite3"],
             ["pip install fails behind a proxy", "pip install -r requirements.txt --proxy ... or use offline wheels"]],
            [52 * mm, 118 * mm])]

    # ---------------- 2. dashboard tour ----------------
    s += [P("2. Dashboard tour — what each tab does", H1),
          P("💬 Chat — ask questions about the corpus", H2),
          *UL(["Type a question or click a suggestion chip. The answer appears with a citation pill for "
               "every sentence: <b>doc#chunk § Heading</b> (e.g. rl_optimization#0 § GRPO background).",
               "The right-hand <b>Retrieved sources</b> panel lists the exact chunks used, with BM25, dense "
               "and fused scores plus a score bar. Click a citation pill to see which chunk it maps to.",
               "Under the answer: ⚡ cache status (fresh / exact / semantic), latency in ms, citation count, generator.",
               "Left/right cards below show corpus KPIs: documents, chunks, cached answers.",
               "Retriever controls: top-k (1–10), BM25 weight (0–1), RRF constant k (10–120). Move them and ask "
               "again to see retrieval change; hit 'Apply config &amp; clear cache' to reset."]),
          P("📊 Evaluate — score the pipeline", H2),
          *UL(["Press 'Run evaluation'. The harness runs all 12 labelled questions with the cache bypassed "
               "(so scores reflect real retrieval + generation).",
               "Seven bars appear: faithfulness, answer relevancy, context recall, context precision, citation "
               "coverage, answer correctness, overall. Green ≥ 70%, amber 45–69%, red &lt; 45%.",
               "Below, the per-question table shows each question, its answer preview, and per-metric scores — "
               "the fastest way to find which question type fails.",
               "Use it as a regression test: change something, re-run, compare the overall score."]),
          P("🚀 RL Train — let the optimizer tune retrieval", H2),
          *UL(["Pick iterations (2–14) and group size (2–8); press 'Start RL training'.",
               "Each iteration samples a group of retriever configs, scores each on the eval set, and moves "
               "the policy toward better-than-average configs (GRPO group-relative advantage).",
               "The log shows group rewards, group mean, best reward; the Reward curve draws best reward per "
               "iteration; the Learned config panel shows the winning top_k, bm25_weight and rrf_k, which are "
               "auto-applied to the live retriever (and the cache is cleared)."]),
          P("Expected result on the shipped corpus: best reward moves from ~0.718 to ~0.722 with "
            "top_k ≈ 6, bm25_weight ≈ 0.40, rrf_k ≈ 45. On a richer corpus the gains are larger.")]

    # ---------------- 3. how it all works ----------------
    s += [P("3. How everything works — the complete walkthrough", H1),
          P("This section explains, in plain language and with the real formulas from the code, how the "
            "project was built, how RAG works end to end in this repo, how a question becomes a cited "
            "answer, how evaluation scores it, how the RL loop tunes retrieval, and where/how the system "
            "is being used right now."),
          P("3.1 The big picture — one question's journey", H2),
          P("A single question passes through eight stages. Stages 1–2 happen once at server startup; "
            "stages 3–8 happen on every request:"),
          Paragraph("STARTUP (once)<br/>"
                    "  data/corpus/*.md|*.txt  --load--&gt;  docs {doc_id: text}<br/>"
                    "  docs --chunk--&gt;  chunks (doc_id, heading, index, text)   [16 chunks from 3 docs]<br/>"
                    "  chunks --fit--&gt;  TF-IDF matrix (or sentence-transformer vectors) + BM25 index<br/><br/>"
                    "PER QUESTION<br/>"
                    "  question --&gt; normalise --&gt; [cache: exact hash? semantic cosine &gt;= 0.92?] --hit--&gt; answer<br/>"
                    "       | miss<br/>"
                    "       v<br/>"
                    "  BM25 lexical scores  +  dense cosine scores<br/>"
                    "       v<br/>"
                    "  Reciprocal Rank Fusion (weighted) --&gt; top_k chunks<br/>"
                    "       v<br/>"
                    "  grounded generation: extractive (default) or LLM (optional)<br/>"
                    "       v<br/>"
                    "  answer with one citation per sentence + contexts + latency + generator<br/>"
                    "       v<br/>"
                    "  write to SQLite cache --&gt; JSON --&gt; dashboard renders answer, citations, sources",
                    CODE),
          P("3.2 Stage-by-stage — how RAG works in this codebase", H2),
          T([["Stage", "Module", "What actually happens"],
             ["1. Load", "app.py load_corpus()", "Reads every .md and .txt in data/corpus/ at startup. The filename without extension becomes the doc_id (retrieval, evaluation, rl_optimization) and the prefix of every citation."],
             ["2. Chunk", "chunking.py", "Markdown headings split the document into sections; each section is cut into 220-word windows with 40-word overlap (step = 180 words); fragments under 20 characters are dropped. Every chunk stores an md5 chunk_id, doc_id, heading, chunk_index and its citation string doc#index § Heading."],
             ["3. Embed", "embeddings.py", "Default is TfidfEmbedder: scikit-learn TfidfVectorizer (1–2 word n-grams, sublinear TF, up to 20,000 features) fitted on all chunks. If EMBEDDING_MODEL is set and sentence-transformers is installed, SentenceTransformerEmbedder replaces it. Vectors are L2-normalised so cosine similarity is one matrix multiply."],
             ["4. BM25", "retriever.py BM25Index", "Classic Okapi BM25 over lowercased alphanumeric tokens, k1 = 1.5, b = 0.75. IDF = log(1 + (N − n + 0.5)/(n + 0.5)); term frequency is saturated and normalised by document length against the average chunk length."],
             ["5. Fuse", "retriever.py HybridRetriever", "Both rankers order all chunks. For each chunk: fused = bm25_weight / (rrf_k + rank_bm25 + 1) + (1 − bm25_weight) / (rrf_k + rank_dense + 1). Chunks are sorted by fused score, filtered by min_score, and the top_k are returned with bm25_score, dense_score and fused score."],
             ["6. Generate", "generator.py", "ExtractiveGenerator splits each retrieved chunk into sentences (longer than 25 characters), scores them by the number of question keywords present plus 0.35 × retrieval score, picks the best 5, restores corpus order, and joins them with [doc#n § Heading] after every sentence. If LLM_PROVIDER and an API key are set, llm_generate() calls OpenAI or Anthropic with a strict “answer ONLY from this context” prompt and returns the same structured answer."],
             ["7. Cache", "cache.py", "SQLite table answers(qhash, question, payload, vector, created) at data/cache.sqlite3. Exact lookups hash the normalised question with SHA-256; semantic lookups compare the query vector against cached question vectors in memory and accept a match at cosine ≥ 0.92. The response is flagged cache_hit = exact | semantic | none | bypassed."],
             ["8. Serve", "app.py + static/index.html", "FastAPI exposes /api/ask, /api/eval, /api/train, /api/health, /api/docs. The vanilla HTML/CSS/JS dashboard calls them with fetch() and renders the answer, citation pills, retrieved sources with score bars, metric bars and the reward chart. No frontend build step."]],
            [22 * mm, 34 * mm, 114 * mm]),
          P("3.3 Worked example — tracing a real question", H2),
          P("We asked: <b>“What is GRPO and how does the RL loop use it?”</b> during the live demo."),
          *UL(["Tokenisation keeps grpo, rl, loop, use, how. BM25 ranks chunks containing “grpo” and “rl” highly because those terms are rare in the 16-chunk corpus (high IDF).",
               "The TF-IDF dense ranker adds chunks that share vocabulary like “reward”, “group”, “candidates” even where the exact words differ.",
               "RRF with the default weights balances the two lists; the top 5 fused chunks in the live run were rl_optimization#0 § GRPO background, rl_optimization#2 § Reward design, evaluation#3 § Context recall and precision, rl_optimization#1 § GRPO in this project, evaluation#0 § Why evaluation matters.",
               "The extractive generator picked 5 sentences that scored well on query keywords and appended a citation to each: e.g. “…which is why DeepSeek used it to train reasoning models. [rl_optimization#0 § GRPO background]”. Every sentence carried a citation, so citation coverage = 1.0 and the answer is auditable sentence by sentence.",
               "The same request was written into SQLite; asking again (or a near-identical phrasing, cosine ≥ 0.92) is answered from cache in well under a millisecond with cache_hit = exact or semantic."]),
          P("3.4 How evaluation works — the harness and every metric", H2),
          P("The eval set is <b>data/eval_set.jsonl</b>: 12 lines, each with a question, a reference answer and "
            "expected_docs. The Evaluate tab or POST /api/eval calls evaluator.evaluate(), which for each "
            "question runs the pipeline with the cache deliberately bypassed (_ask_uncached), so scores "
            "always reflect fresh retrieval + generation. For every answer RagMetrics.score() computes six "
            "numbers, and the harness adds expected-doc hit rate and latency:"),
          T([["Metric", "Exact computation in metrics.py", "Typical failure it catches"],
             ["Faithfulness", "Split answer into sentences; a sentence is supported if ≥ 50% of its non-stopword terms appear in the retrieved contexts. Score = supported / total sentences.", "Generator invented content not in context"],
             ["Answer relevancy", "|question keywords ∩ answer keywords| / |question keywords|.", "Answer drifts off-topic or ignores the question"],
             ["Context recall", "|reference-answer keywords ∩ retrieved-context keywords| / |reference-answer keywords|.", "Retriever missed passages needed to answer"],
             ["Context precision", "Fraction of the top-5 contexts whose keyword overlap with the question is ≥ 25%.", "Too many irrelevant chunks reach the generator"],
             ["Citation coverage", "Share of answer sentences that carry a citation.", "Uncited claims / broken grounding"],
             ["Answer correctness", "Term-level F1 (bag of non-stopword keywords) between answer and reference answer.", "Right topic, wrong facts or too much filler"],
             ["Expected doc hit rate", "Share of expected_docs that appeared in the retrieved contexts (harness-level).", "Retriever picks the wrong document"],
             ["Overall", "Arithmetic mean of the six metrics defined for the question.", "One-line health KPI to track"],
             ["Latency", "Wall-clock milliseconds per question, averaged across the set.", "Performance regressions"]],
            [30 * mm, 78 * mm, 62 * mm]),
          P("The report’s summary is the mean of each metric over all questions with results. Because the "
            "extractive generator copies real sentences, faithfulness and citation coverage are 100% by "
            "construction; correctness is the hard one (22% here) because the answer includes surrounding "
            "sentences beyond the exact reference wording — that is the number an LLM generator with a "
            "tighter prompt is expected to raise. The 8 unit tests in tests/ check chunking, retrieval "
            "ordering, cache hits, metric edge cases, evaluation shape and RL improvement."),
          P("3.5 How the GRPO-style RL loop works", H2),
          P("rl_loop.py implements the DeepSeek GRPO idea at the level this project can do honestly: the "
            "“policy” is the retriever configuration, the reward is the weighted evaluation score, and no "
            "value network is trained — the group mean is the baseline. Each iteration:"),
          *UL(["Start from the current policy (top_k, bm25_weight, rrf_k).",
               "Sample a group of group_size configs: the current policy plus random neighbours "
               "(top_k ± 2, bm25_weight ± 0.25, rrf_k ± 20, all clamped to valid ranges; seeded RNG for reproducibility).",
               "Score every config by running the full eval set; reward = 0.30 faithfulness + 0.25 correctness "
               "+ 0.20 recall + 0.10 relevancy + 0.10 precision + 0.05 citation coverage (weights in REWARD_WEIGHTS).",
               "Baseline = mean reward of the group; advantage of each config = max(0, reward − mean).",
               "The next policy moves 50% (learning_rate 0.5) toward the advantage-weighted average of "
               "better-than-average configs; the overall best config seen so far is remembered.",
               "After the last iteration the best config is evaluated again and returned with the full history, "
               "then POST /api/train adopts it as the live policy and clears the cache."]),
          P("On the shipped corpus the live run produced group rewards like [0.7183, 0.7202, 0.7085, 0.7209] "
            "(iteration 1, mean 0.7170) and ended at best reward 0.7219 with top_k = 6, bm25_weight = 0.40, "
            "rrf_k = 45 — a real, measured improvement, small because the 3-document corpus is already easy. "
            "On a bigger corpus the search space matters more and the curve climbs further."),
          P("Honest framing for interviews and your resume: this is <b>GRPO-inspired</b> — it uses GRPO's "
            "group-relative baseline and advantage weighting, but the policy is a 3-number retriever config "
            "optimised by a lightweight surrogate update, not an LLM with token-level policy gradients. "
            "Say it exactly like that; it is defensible and shows you understand the algorithm."),
          P("3.6 How the project was built — construction order and module map", H2),
          P("The repo was built bottom-up, one testable layer at a time, with a unit test and a commit at "
            "each step:"),
          T([["Step", "Layer", "Key design decision"],
             ["1", "chunking.py", "Heading-aware + overlapping chunks that carry doc_id and heading, because citations are only useful if a chunk knows where it came from."],
             ["2", "embeddings.py + retriever.py", "TF-IDF fallback so the project runs offline with zero API keys, BM25 alongside it, and RRF fusion instead of score averaging so incomparable score scales never have to be normalised."],
             ["3", "generator.py", "Extractive generation first: deterministic, hallucination-free, and every sentence cites its chunk. LLM providers are an optional drop-in."],
             ["4", "cache.py", "SQLite exact cache + vector similarity semantic cache: shows cost/latency thinking and gives the eval harness a “bypass cache” switch."],
             ["5", "pipeline.py", "RagPipeline wires chunk → retrieve → generate → cache and returns a typed Answer dataclass — the single object both the API and the evaluator consume."],
             ["6", "metrics.py + evaluator.py", "RAGAS-style metrics computed deterministically (no LLM judge), cache bypass, per-question rows and averaged summary."],
             ["7", "rl_loop.py", "GRPO group sampling + eval reward + advantage-weighted policy move, with the full history recorded for plotting."],
             ["8", "app.py + static/index.html", "FastAPI JSON API and a dark glassmorphism single-page dashboard with three tabs: Chat, Evaluate, RL Train."],
             ["9", "scripts/ + tests/ + docs/", "run_eval.py, train_rl.py, make_pdf.py, make_guide_pdf.py; 8 pytest tests; README, architecture diagram and PDFs."]],
            [13 * mm, 40 * mm, 117 * mm]),
          P("Technology stack: Python 3.13, NumPy, scikit-learn (TF-IDF), FastAPI, Uvicorn, SQLite (standard "
            "library), ReportLab (documents), pytest; vanilla HTML/CSS/JavaScript for the UI. Nothing needs "
            "a GPU, a cloud account or an API key to run."),
          P("3.7 Where and how it is being used right now", H2),
          P("On this machine the system runs as a local service at <b>http://127.0.0.1:8000</b> over the "
            "shipped corpus of 3 documents → 16 chunks. The way it is used day to day:"),
          *UL(["<b>As a working lab:</b> open the dashboard, ask across the corpus in Chat, read the source "
               "cards and citation pills, run Evaluate for the baseline, run RL Train, then ask the same "
               "question again under the tuned retriever and compare sources and latency.",
               "<b>As your own knowledge base:</b> replace data/corpus/ with your notes, handbooks or docs, add "
               "eval questions, restart, delete the cache, and Evaluate/Train on your own material (Section 5).",
               "<b>As a regression harness:</b> before and after changing chunking, retrieval, prompts or the "
               "generator, run Evaluate and keep the summary as a snapshot; the RL loop uses the same scorecard as its reward.",
               "<b>As a demo/portfolio piece:</b> a recruiter or interviewer can watch a cited answer, a "
               "scorecard and a reward curve in three clicks, and the repo explains each layer.",
               "<b>As the base for a production product:</b> the eval harness, cache and optimizer carry over "
               "unchanged when the retriever and generator are upgraded in Section 9."]),
          P("What it is NOT being used for yet: it is single-process, local-only and unauthenticated, with "
            "a small hand-written eval set and a 3-document corpus — so it is a portfolio-grade prototype, "
            "not a live multi-user service until the production roadmap (Sections 9–11) is applied.")]

    # ---------------- 4. CLI/API ----------------
    s += [P("4. CLI and API reference", H1),
          P("HTTP API (JSON, no auth — local only)", H2),
          T([["Endpoint", "Body / Query", "Returns"],
             ["GET /api/health", "—", "documents, chunks, embedder, cache entries, live config"],
             ["GET /api/docs", "—", "document list with sizes"],
             ["POST /api/ask", "{\"question\": \"...\", \"config\": {\"top_k\":5, \"bm25_weight\":0.5, \"rrf_k\":60}}",
              "answer, citations, sentences, contexts (chunk, score, bm25, dense), cache_hit, latency_ms"],
             ["POST /api/eval", "—", "summary scores + per-question results"],
             ["POST /api/train", "{\"iterations\": 6, \"group_size\": 4}", "best_config, best_reward, final_summary, history[]"]],
            [30 * mm, 68 * mm, 72 * mm]),
          P("Example with curl:", BODY),
          Paragraph("curl -X POST http://127.0.0.1:8000/api/ask -H \"Content-Type: application/json\" ^<br/>"
                    "&nbsp;&nbsp;-d \"{\\\"question\\\":\\\"What does the answer cache do?\\\"}\"", CODE),
          P("Python scripts", H2),
          T([["Script", "What it does", "Output"],
             ["scripts/run_eval.py", "Runs the eval harness on data/eval_set.jsonl", "data/eval_results.json"],
             ["scripts/train_rl.py --iterations 8 --group-size 4", "Runs GRPO training, prints reward per round", "data/rl_results.json"],
             ["scripts/make_pdf.py", "Rebuilds docs/PROJECT_DOCUMENTATION.pdf", "PDF"],
             ["scripts/make_guide_pdf.py", "Rebuilds this PDF", "PDF"],
             ["python -m pytest tests/ -q", "Unit tests for chunking, retrieval, cache, metrics, eval, RL", "8 passed"]],
            [72 * mm, 64 * mm, 34 * mm])]

    # ---------------- 4. adding your own data ----------------
    s += [P("5. Using it with your own knowledge base", H1),
          P("<b>Add documents:</b> drop .md or .txt files into <b>data/corpus/</b>. The filename (without "
            "extension) becomes the document id and the citation prefix. Markdown headings become citation "
            "sections, so write informative headings."),
          P("<b>Add evaluation questions:</b> append one JSON object per line to <b>data/eval_set.jsonl</b>:"),
          Paragraph("{\"question\": \"...\", \"reference_answer\": \"...\", \"expected_docs\": [\"my_doc\"]}", CODE),
          P("Every eval question should have a short reference answer and the expected document id(s). "
            "Aim for 3–10 questions per document, including some unanswerable ones to test abstention."),
          P("<b>Restart the server</b> (corpus is loaded at startup) and delete <b>data/cache.sqlite3</b> "
            "so old answers are not reused. Then run Evaluate to establish a baseline and RL Train to tune retrieval."),
          P("Good corpora to start with: your college notes, product docs, API docs, a company handbook, "
            "government scheme PDFs (convert to text), research papers on a narrow topic, or your own project READMEs."),
          P("Rule of thumb for quality: 200–2,000 chunks is a sweet spot for this TF-IDF/BM25 setup. "
            "For tens of thousands of chunks move to a real embedding model and a vector database (Section 9).")]

    # ---------------- 5. configuration ----------------
    s += [P("6. Configuration and optional upgrades", H1),
          T([["Setting", "Default", "Effect", "How to enable"],
             ["EMBEDDING_MODEL", "unset (TF-IDF)", "Dense semantic retrieval with a transformer model", "pip install sentence-transformers; set EMBEDDING_MODEL=all-MiniLM-L6-v2"],
             ["LLM_PROVIDER", "unset (extractive)", "Fluent LLM-written answers grounded on the same context", "Set LLM_PROVIDER=openai + OPENAI_API_KEY, or anthropic + ANTHROPIC_API_KEY"],
             ["OPENAI_MODEL / ANTHROPIC_MODEL", "gpt-4o-mini / claude-sonnet-4-5", "Which model writes the answer", "Set env var"],
             ["Chunk size / overlap", "220 / 40 words", "Granularity vs context; tune with eval", "RagPipeline(chunk_size=..., overlap=...)"],
             ["Retriever config", "top_k=5, bm25=0.5, rrf_k=60", "Retrieval behavior; learned by RL", "Sliders in UI or POST /api/ask config"]],
            [30 * mm, 29 * mm, 50 * mm, 61 * mm]),
          P("Important: the default extractive generator cannot hallucinate, which is why faithfulness and "
            "citation coverage are 100%. With an LLM provider, answers get more fluent and answer-correctness "
            "rises, but you must re-run Evaluate and watch faithfulness for hallucinations.")]

    # ---------------- 6. metrics ----------------
    s += [P("7. Metrics handbook — what each number means", H1),
          T([["Metric", "Question it answers", "How it is computed here", "Target"],
             ["Faithfulness", "Is every claim supported by retrieved context?", "Share of answer sentences whose key terms mostly appear in retrieved chunks (≥50% overlap)", "≥ 0.90"],
             ["Answer relevancy", "Does the answer address the question?", "Share of significant question terms that appear in the answer", "≥ 0.75"],
             ["Context recall", "Did retrieval find what the reference answer needs?", "Share of reference-answer terms present in retrieved chunks", "≥ 0.80"],
             ["Context precision", "Is retrieved context relevant or noisy?", "Share of top-k chunks with meaningful question-term overlap", "≥ 0.70"],
             ["Citation coverage", "Can every sentence be traced to a source?", "Share of answer sentences carrying a citation", "= 1.00"],
             ["Answer correctness", "Does the answer match the reference?", "Term-level F1 between answer and reference answer", "≥ 0.60 with LLM"],
             ["Expected doc hit rate", "Did the right document appear in top-k?", "Share of expected docs present in retrieved docs", "≥ 0.95"],
             ["Overall", "One-number health score", "Mean of available metrics", "track over time"],
             ["Reward (RL)", "Training signal", "Weighted metrics: faithfulness .30, correctness .25, recall .20, relevancy .10, precision .10, citations .05", "rising"]],
            [28 * mm, 43 * mm, 74 * mm, 25 * mm]),
          P("Current measured baseline on the shipped corpus: faithfulness 100%, relevancy 78%, recall 82%, "
            "precision 72%, citation coverage 100%, correctness 22%, overall 76%, doc-hit 100%, latency ~1.5 ms. "
            "Correctness is low because the extractive answer includes extra context around the right facts; "
            "an LLM generator or shorter extractive answers will raise it."),
          P("Reading the metrics: low recall → the retriever is missing documents (fix retrieval: top_k, "
            "embeddings, reranking). Low precision → too much noise reaches the generator (fix: rerank or "
            "lower top_k). Low faithfulness → generator invents things (fix: prompt/grounding). Low relevancy → "
            "answer drifts (fix: better prompt or answer synthesis).")]

    # ---------------- 7. where useful ----------------
    s += [P("8. Where this is useful — industry use cases", H1),
          T([["Domain", "What it is used for", "Why this system fits"],
             ["Internal company knowledge base", "HR policies, onboarding, engineering docs Q&A with citations", "Citations let employees verify the source; cache handles repeated questions"],
             ["Customer support", "Deflect tickets by answering from help-center articles", "Grounded answers reduce wrong info; eval harness catches regressions before release"],
             ["Legal &amp; compliance", "Search contracts, regulations, audit material", "Every sentence traceable to the exact paragraph; audit logs possible"],
             ["Healthcare &amp; pharma", "Protocol lookup, clinical documentation support", "Abstention on missing context matters; faithfulness metric is the safety gate"],
             ["Education", "Course assistant trained on lecture notes and textbooks", "Students can see which passage supports an answer"],
             ["Finance &amp; research", "Earnings calls, filings, research reports Q&A", "Recall/precision per question type shows coverage gaps"],
             ["Developer tools", "Docs copilot for an API or SDK", "Chunk headings map cleanly to doc pages; eval set = test suite"]],
            [36 * mm, 68 * mm, 66 * mm]),
          P("When NOT to use it as-is: open-ended chat, high write throughput, multimodal (images/audio) "
            "documents, or multi-tenant SaaS. Those need the upgrades in the roadmap below.")]

    # ---------------- 8. production roadmap ----------------
    s += [P("9. Roadmap: from prototype to production", H1),
          P("The current system is a strong research/portfolio prototype. To make it production-grade, "
            "work through these phases in order — each phase is measurable with the existing eval harness."),
          P("Phase 1 — Retrieval quality", H2),
          *UL(["Upgrade embeddings to a real model (bge-small, all-MiniLM-L6-v2, e5-small) and store vectors "
               "in a vector DB (pgvector, Qdrant, Chroma, FAISS).",
               "Add a cross-encoder reranker over top-20 → top-5 (biggest single quality win).",
               "Add MMR (maximal marginal relevance) to reduce duplicate chunks.",
               "Add query rewriting (HyDE / multi-query) for vague questions.",
               "Add metadata filters (date, department, access level) before retrieval.",
               "Measure: recall@k, MRR, nDCG, context precision."]),
          P("Phase 2 — Trustworthy generation", H2),
          *UL(["Use an LLM provider for fluent answers; keep the strict grounded prompt with inline citations.",
               "Implement abstention: if top score is below a threshold, say 'not found in the corpus' instead of guessing.",
               "Make citations clickable to the source passage; return chunk offsets.",
               "Add a structured output schema: {answer, citations[], confidence, unanswerable}.",
               "Track hallucination rate on a red-team set (questions whose answers are not in the corpus)."]),
          P("Phase 3 — Evaluation at scale", H2),
          *UL(["Expand the eval set to 100–500 questions, with slices per document and per question type.",
               "Add LLM-as-judge grading for correctness and groundedness, with human spot-checks.",
               "Adopt RAGAS or DeepEval in CI: block merges when overall drops or faithfulness &lt; 0.9.",
               "Add golden-set regression tests: snapshot scores in git and diff on each PR.",
               "Add user feedback (👍/👎) and log failing questions into the eval set."]),
          P("Phase 4 — Production metrics (what to monitor)", H2),
          T([["Category", "Metric", "Why it matters"],
             ["Quality", "Faithfulness, correctness, citation coverage per release", "Prevents silent quality regressions"],
             ["Quality", "Hallucination rate on unanswerable questions", "Safety and trust"],
             ["Retrieval", "Recall@k, MRR, nDCG, empty-result rate", "Diagnoses whether to fix data or model"],
             ["Performance", "Latency p50/p95/p99 (retrieval, LLM, cache), throughput QPS", "User experience and SLOs"],
             ["Cost", "Cost per query, tokens per answer, cache hit ratio", "Control spend; caching often saves 30–60%"],
             ["Reliability", "Error rate (5xx), timeout rate, uptime, fallback rate", "Operational health"],
             ["Product", "Deflection rate, answer acceptance, thumbs-up rate, search-to-click", "Business value"],
             ["Data freshness", "Ingestion lag, index age, failed documents", "Stale answers are wrong answers"]],
            [28 * mm, 68 * mm, 74 * mm]),
          P("Suggested SLOs for a production pilot: p95 latency &lt; 2 s (without LLM) or &lt; 6 s (with LLM), "
            "faithfulness ≥ 0.95, citation coverage = 1.0, error rate &lt; 0.5%, cache hit ratio tracked per release."),
          P("Phase 5 — Operations &amp; architecture", H2),
          *UL(["Containerize: Dockerfile + docker-compose (app + vector DB + monitoring).",
               "Add authentication, rate limiting, per-user quotas and API keys.",
               "Add structured logging and OpenTelemetry traces (retrieve → rerank → generate spans).",
               "Add incremental ingestion with a queue/worker and document versioning.",
               "Add backups for the DB and a blue/green or rolling deploy with health checks.",
               "Add CI/CD: tests + eval gate + container build + deploy."]),
          P("Phase 6 — Security &amp; governance", H2),
          *UL(["Prompt-injection defense: treat retrieved text as data, never instructions; strip hidden instructions.",
               "Per-document access control and tenant isolation so retrieval cannot leak other users' files.",
               "PII detection/redaction before indexing and before logging.",
               "Audit log of every question, retrieved chunk and answer for compliance.",
               "Secret management and dependency scanning (pip-audit, Dependabot)."])]

    # ---------------- 9. how to make it big ----------------
    s += [P("10. How to make it big and useful for your career", H1),
          P("<b>Make the corpus real.</b> A RAG project is judged by its knowledge base and eval set more "
            "than by the code. Pick one rich domain you know (IIT Madras course notes, a programming "
            "language's docs, an open government dataset, a startup's public docs) and build 100+ "
            "well-labelled questions. Real domain depth is what makes recruiters remember it."),
          P("<b>Add the differentiators, one per week:</b>"),
          *UL(["Week 1–2: real embeddings + vector DB + reranker; commit eval improvements.",
               "Week 3–4: LLM answers + streaming UI + abstention; add red-team eval set.",
               "Week 5–6: React/Next.js UI (or keep the single-page app) with source preview and feedback buttons.",
               "Week 7–8: monitoring dashboard (latency, cost, cache hit rate, faithfulness over time).",
               "Week 9–10: Docker + deploy to a cloud VPS/Render/Fly.io with auth; write a blog post.",
               "Week 11–12: multi-tenant demo or a second domain to show generality; add CI with eval gates."]),
          P("<b>Grow commits honestly.</b> Every document, eval question, metric, test and experiment is a "
            "real commit. Use Conventional Commits (feat/fix/docs/test/data/chore) and keep PRs small. "
            "Over a few months this easily becomes hundreds of genuine commits — the kind that show up in "
            "your contribution graph and hold up in an interview."),
          P("<b>Write about it.</b> One README architecture diagram, a short demo video/GIF, and a blog post "
            "(“What I learned building a DeepSeek-GRPO-inspired retriever optimizer”) make the project visible. "
            "Link the repo on your resume and LinkedIn."),
          P("Resume bullets you can use now:", H2),
          *UL(["Built a local-first RAG system with hybrid BM25+semantic retrieval (RRF fusion), per-sentence "
               "citations, and SQLite exact/semantic answer caching; FastAPI backend + modern dashboard.",
               "Designed a RAGAS-style evaluation harness (faithfulness, relevance, recall, precision, citation "
               "coverage, correctness) over a labelled eval set; achieved 100% faithfulness and 100% citation coverage.",
               "Implemented a DeepSeek GRPO-inspired RL loop that automatically tunes retriever hyperparameters "
               "against eval reward with group-relative advantage; integrated CI-ready evaluation and 8 unit tests."]),
          P("Interview questions you should be able to answer after using the system: why RRF instead of "
            "score averaging; how faithfulness is computed and its limitations; why caching needs to be cleared "
            "when the config changes; what GRPO's baseline is and why it needs no value network; what recall vs "
            "precision means for retrieval tuning.")]

    # ---------------- 10. 30-60-90 ----------------
    s += [P("11. 30-60-90 day plan", H1),
          T([["Window", "Focus", "Deliverables"],
             ["Days 1–30", "Master the current system; real corpus + eval set; real embeddings &amp; reranker",
              "200+ eval questions; recall/precision improvement report; 10+ real commits"],
             ["Days 31–60", "LLM generation with abstention; red-team set; CI eval gate; Docker",
              "Hallucination-rate table; Dockerfile + compose; CI workflow; demo video"],
             ["Days 61–90", "Deploy with auth; monitoring; blog post; polish README",
              "Public live demo; latency/cost dashboard screenshot; blog + LinkedIn post; 100+ total commits"]],
            [22 * mm, 66 * mm, 82 * mm]),
          P("Next concrete steps (do in this order):", H2),
          *UL(["Run .\\run.ps1 and complete the three tabs yourself (5 min).",
               "Add 3 of your own documents to data/corpus and 10 eval questions; re-run Evaluate and Train.",
               "Install sentence-transformers and set EMBEDDING_MODEL=all-MiniLM-L6-v2; compare metrics.",
               "Implement a cross-encoder reranker module + test; commit."]),
          Spacer(1, 8 * mm),
          P("— End of guide —", SUB)]

    doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=17 * mm, rightMargin=17 * mm,
                            topMargin=15 * mm, bottomMargin=17 * mm,
                            title="RAG+Eval — User Guide & Production Roadmap",
                            author="Aditya Kumar Chaubey")
    doc.build(s, onFirstPage=page_footer, onLaterPages=page_footer)
    print(f"Wrote {OUT} ({OUT.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    build()
