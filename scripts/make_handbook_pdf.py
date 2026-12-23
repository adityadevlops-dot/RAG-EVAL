"""Generate RAG_EVAL_COMPLETE_HANDBOOK.pdf in the project root with reportlab.

Single PDF that contains: your requirements, what was built, the build story
(including the GitHub authorship fix), how RAG / citations / cache / evaluation /
the GRPO loop actually work, the live demo results, how to run and extend it,
industry use cases, production metrics, roadmap, 30-60-90 plan and repo commands.
"""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "RAG_EVAL_COMPLETE_HANDBOOK.pdf"

ss = getSampleStyleSheet()
PURPLE = colors.HexColor("#3b2fb8")
DARK = colors.HexColor("#222244")
MUTED = colors.HexColor("#555577")

TITLE = ParagraphStyle("t", parent=ss["Title"], fontSize=30, leading=35, textColor=PURPLE)
SUB = ParagraphStyle("s", parent=ss["Normal"], alignment=TA_CENTER, fontSize=12.5,
                     leading=17, textColor=MUTED)
H1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=16, leading=21, textColor=PURPLE,
                    spaceBefore=14, spaceAfter=7)
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=12.5, leading=17, textColor=DARK,
                    spaceBefore=10, spaceAfter=4)
BODY = ParagraphStyle("b", parent=ss["Normal"], fontSize=10.3, leading=14.8,
                      alignment=TA_JUSTIFY, spaceAfter=5)
BULLET = ParagraphStyle("bu", parent=BODY, leftIndent=14, bulletIndent=4, spaceAfter=3,
                        alignment=0)
CODE = ParagraphStyle("c", parent=ss["Code"], fontName="Courier", fontSize=8.4, leading=11.6,
                      backColor=colors.HexColor("#f2f2fa"), borderPadding=7, spaceAfter=7,
                      leftIndent=2, rightIndent=2)
CAP = ParagraphStyle("cap", parent=BODY, fontSize=9, textColor=MUTED, spaceBefore=2, spaceAfter=8)


def P(t, style=BODY):
    return Paragraph(t, style)


def UL(items):
    return [Paragraph(f"<bullet>&bull;</bullet> {i}", BULLET) for i in items]


def T(data, widths, header=True):
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    style = [("FONTSIZE", (0, 0), (-1, -1), 8.9),
             ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c9c9e0")),
             ("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("TOPPADDING", (0, 0), (-1, -1), 4.2),
             ("BOTTOMPADDING", (0, 0), (-1, -1), 4.2),
             ("LEFTPADDING", (0, 0), (-1, -1), 5.5),
             ("RIGHTPADDING", (0, 0), (-1, -1), 5)]
    if header:
        style += [("BACKGROUND", (0, 0), (-1, 0), PURPLE),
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
    canvas.drawString(18 * mm, 10 * mm, "RAG+Eval — Complete Handbook")
    canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build():
    s = []

    # ================= COVER =================
    s += [Spacer(1, 30 * mm),
          P("RAG + EVAL", TITLE),
          P("The Complete Handbook", SUB),
          Spacer(1, 6 * mm),
          P("Everything in one place: what you asked for · what was built and how · the full build story ·<br/>"
            "how RAG, citations, caching, evaluation and the GRPO loop work · the live demo ·<br/>"
            "how to run and extend it · industry use · production metrics and roadmap", SUB),
          Spacer(1, 14 * mm),
          P("Project folder: C:\\Users\\adity\\Desktop\\rag+eval<br/>"
            "GitHub: github.com/adityadevlops-dot/RAG-EVAL<br/>"
            "Author: Aditya Kumar Chaubey &lt;adityadevlops@gmail.com&gt;", SUB),
          Spacer(1, 8 * mm),
          P("Companion documents inside docs/: PROJECT_DOCUMENTATION.pdf (build write-up) and "
            "USER_GUIDE_AND_ROADMAP.pdf (operating guide + roadmap). This handbook supersedes both "
            "as the single read-from-start-to-end document.", SUB),
          Spacer(1, 8 * mm),
          P("Handbook v3 · December 2026", SUB),
          PageBreak()]

    # ================= 1. YOUR BRIEF =================
    s += [P("1. What you asked for — your brief, in one place", H1),
          P("This chapter records every requirement you gave during the build, so that months from now "
            "you can see exactly what the project was meant to be."),
          T([["#", "What you asked for", "Where it lives now"],
             ["1", "Build a resume-ready AI/ML project around RAG + Evaluation.", "The whole repository; resume bullets in Chapter 12."],
             ["2", "RAG with citations, so every sentence points back to its source.", "generator.py (per-sentence [doc#n § Heading]) + citation pills in the UI. Chapter 4."],
             ["3", "Caching, so repeated questions are fast and cheap.", "cache.py: SQLite exact cache + semantic (cosine ≥ 0.92) cache. Chapter 4."],
             ["4", "Automated evaluation with real metrics.", "metrics.py + evaluator.py: faithfulness, relevancy, recall, precision, citation coverage, correctness, overall, doc-hit. Chapter 6."],
             ["5", "A DeepSeek GRPO-inspired RL optimization loop.", "rl_loop.py: group sampling, eval reward, group-mean baseline, advantage-weighted update. Chapter 7."],
             ["6", "A modern, polished UI.", "static/index.html: dark glassmorphism dashboard with Chat / Evaluate / RL Train tabs. Chapter 9."],
             ["7", "Push to GitHub at adityadevlops-dot/RAG-EVAL.", "Repository is public at that URL, main branch. Chapter 3.7."],
             ["8", "Every commit must be credited to adityadevlops-dot to grow that account's contribution graph.", "All commits rewritten to adityadevlops@gmail.com and verified via GitHub API as linked to adityadevlops-dot. Repo-local git config set so future commits go there. Chapter 3.7."],
             ["9", "Run it and show how it works live.", "Walkthrough of all three tabs with real outputs captured in Chapter 8."],
             ["10", "A PDF explaining how to use it, what/where to use it, production-level metrics and next steps.", "docs/USER_GUIDE_AND_ROADMAP.pdf (11 pages)."],
             ["11", "A PDF with the working, where and how we are using it, how the project was made, and how RAG and evaluation actually work in detail.", "This handbook (Chapters 3–8) and docs/USER_GUIDE_AND_ROADMAP.pdf Section 3."],
             ["12", "Documentation as PDF, not as a pile of MD files.", "This handbook is the single README-style document; only README.md remains for GitHub visitors."]],
            [10 * mm, 76 * mm, 84 * mm]),
          P("Guiding constraints you set along the way: local-first (must run without paid API keys), "
            "honest engineering (no fake commits, no fabricated numbers), and a real working demo rather "
            "than a mock-up.")]

    # ================= 2. WHAT WAS DELIVERED =================
    s += [P("2. What exists right now — the inventory", H1),
          T([["Item", "Location", "Details"],
             ["Application code", "src/rag_eval/", "11 modules: chunking, embeddings, retriever, cache, generator, pipeline, metrics, evaluator, rl_loop, app, __init__."],
             ["Dashboard", "static/index.html", "Single-page HTML/CSS/JS, no build step, calls the FastAPI backend."],
             ["Knowledge base", "data/corpus/", "3 Markdown documents (retrieval, evaluation, rl_optimization) → 16 chunks."],
             ["Eval set", "data/eval_set.jsonl", "12 labelled questions with reference answers and expected documents."],
             ["Saved results", "data/eval_results.json, data/rl_results.json", "Latest eval scorecard and RL reward history."],
             ["Cache", "data/cache.sqlite3", "SQLite answer cache (safe to delete at any time)."],
             ["Scripts", "scripts/run_eval.py, train_rl.py, make_pdf.py, make_guide_pdf.py, make_handbook_pdf.py", "CLI eval, CLI RL training and PDF generators."],
             ["Tests", "tests/", "8 pytest tests covering chunking, retrieval, cache, metrics, evaluation, RL loop."],
             ["Launcher", "run.ps1", "One-command Windows start (venv + uvicorn on 127.0.0.1:8000)."],
             ["Docs", "docs/PROJECT_DOCUMENTATION.pdf, docs/USER_GUIDE_AND_ROADMAP.pdf, docs/architecture.svg", "Build write-up, operating guide + roadmap, architecture diagram."],
             ["This handbook", "RAG_EVAL_COMPLETE_HANDBOOK.pdf (project root)", "You are reading it."],
             ["Repo basics", "README.md, LICENSE (MIT), requirements.txt, .gitignore", "Public repo description, license, dependencies, ignore rules."],
             ["GitHub", "github.com/adityadevlops-dot/RAG-EVAL", "Public, main branch, 24 commits, all linked to adityadevlops-dot."]],
            [28 * mm, 58 * mm, 84 * mm]),
          P("Measured baseline on the shipped corpus (recorded on 22 Dec 2026): faithfulness 100%, "
            "relevancy 78%, context recall 82%, context precision 72%, citation coverage 100%, answer "
            "correctness 22%, overall 76%, expected-doc hit 100%, mean latency 1.54 ms. After RL training: "
            "reward 0.7219 with top_k = 6, bm25_weight = 0.40, rrf_k = 45.")]

    # ================= 3. BUILD STORY =================
    s += [P("3. The complete build story — how the project was made", H1),
          P("3.1 Design choices made before writing code", H2),
          *UL(["<b>Local-first, zero-cost to run.</b> No OpenAI/Anthropic key and no GPU required: TF-IDF "
               "embeddings + BM25 run on CPU in milliseconds, so anyone (including you on a laptop) can run it. "
               "Real embeddings and LLM generation are optional upgrades via environment variables.",
               "<b>Honest evaluation.</b> Metrics are deterministic and computed from the answer, the "
               "retrieved chunks and a reference answer — no LLM judge needed, so scores are reproducible "
               "offline and the test suite can assert on them.",
               "<b>Citations as a first-class feature.</b> Chunks carry doc_id, heading and index, so every "
               "generated sentence ends with [doc#n § Heading]; the UI also lists the exact chunks used.",
               "<b>RL that is real but honest.</b> GRPO's group-relative baseline idea is applied to a "
               "retriever configuration (3 numbers), not claimed to be LLM training — small enough to run "
               "in seconds, measurable with the same eval harness."]),
          P("3.2 Build order — each layer tested and committed before the next", H2),
          T([["Step", "Layer", "What was written", "Key decision"],
             ["1", "chunking.py", "Heading-aware chunker: 220-word windows, 40-word overlap, md5 chunk ids, doc_id + heading stored per chunk.", "Citations are only useful if a chunk knows where it came from."],
             ["2", "embeddings.py", "TfidfEmbedder (scikit-learn, 1–2 grams, sublinear TF) + optional SentenceTransformerEmbedder; cosine helper.", "Offline fallback first; transformer is a drop-in."],
             ["3", "retriever.py", "BM25Index (Okapi BM25, k1=1.5, b=0.75) + HybridRetriever fusing BM25 and dense ranks with weighted RRF.", "RRF avoids normalising incomparable score scales."],
             ["4", "generator.py", "ExtractiveGenerator picking top 5 query-relevant sentences, each tagged with its citation; optional OpenAI/Anthropic call with a strict grounded prompt.", "Deterministic, hallucination-free default."],
             ["5", "cache.py", "SQLite answers table; SHA-256 exact lookup; in-memory query vectors + cosine ≥ 0.92 semantic lookup; clear() for config changes.", "Cost/latency thinking; gives eval a bypass switch."],
             ["6", "pipeline.py", "RagPipeline: cache → retrieve → generate → store; typed Answer dataclass returned to API and evaluator.", "One object consumed everywhere."],
             ["7", "metrics.py", "RagMetrics: faithfulness, answer relevancy, context recall, context precision, citation coverage, answer correctness, overall.", "RAGAS-style definitions, keyword-based, fully offline."],
             ["8", "evaluator.py", "load_eval_set + evaluate(): cache bypassed, per-question rows, averaged summary, expected-doc hit rate, mean latency.", "Scores always reflect fresh retrieval + generation."],
             ["9", "rl_loop.py", "GrpoRetrieverOptimizer: sample group of configs, score on eval set, advantage = reward − group mean, weighted policy move (lr 0.5), history recorded, best config returned.", "GRPO-inspired, reproducible (seed 42)."],
             ["10", "app.py", "FastAPI endpoints /api/health, /api/docs, /api/ask, /api/eval, /api/train, /api/history; serves static/index.html.", "Backend is a thin JSON layer over the pipeline."],
             ["11", "static/index.html", "Dark glassmorphism dashboard: Chat (answers, citations, sources, sliders), Evaluate (metric bars, per-question table), RL Train (log, reward curve, learned config).", "No build step; one file."],
             ["12", "scripts/ + tests/", "run_eval.py, train_rl.py, make_pdf.py, make_guide_pdf.py, make_handbook_pdf.py; pytest suite (8 tests).", "CLI parity with the UI; tests at every layer."],
             ["13", "docs/ + README + LICENSE", "PDFs, architecture SVG, README, MIT license, .gitignore, PUSH_TO_GITHUB.md.", "Repository looks complete to a visitor."]],
            [10 * mm, 27 * mm, 73 * mm, 60 * mm]),
          P("3.3 How the GitHub repository was published — and how the commit attribution was fixed", H2),
          P("This is worth remembering because it caused real frustration and the fix matters for your "
            "contribution graph:"),
          *UL(["GitHub CLI was installed persistently at %LOCALAPPDATA%\\Programs\\GitHubCLI\\gh.exe and "
               "logged in as <b>adityadevlops-dot</b>.",
               "The first attempt to reach github.com from the terminal timed out, so files were uploaded "
               "through the signed-in Chrome profile — which flattened folders and was later replaced.",
               "Once terminal network access worked, the full local history was force-pushed to "
               "github.com/adityadevlops-dot/RAG-EVAL (branch main), restoring the correct folder structure.",
               "<b>The problem:</b> the commits had been authored with the global git email "
               "adityaworrx@gmail.com, which GitHub maps to the account <b>adityaworxx</b> — so the green "
               "squares went to the wrong account even though the push authenticated as adityadevlops-dot.",
               "<b>The fix:</b> all 22 commits at the time were rewritten (git filter-branch --env-filter) "
               "so both author and committer became Aditya Kumar Chaubey &lt;adityadevlops@gmail.com&gt;, "
               "then force-pushed. GitHub's API confirmed every commit now resolves to "
               "linked_account = adityadevlops-dot.",
               "The repository-local git config was set to that name and email so every future commit "
               "from this folder is credited correctly. (The global git config still has the old email — "
               "only this repo is guaranteed correct unless you change global config.)",
               "Two follow-up commits — the UI glitch fix and the docs PDFs — were made and verified as "
               "linked to adityadevlops-dot (repo now at 24 commits)."]),
          P("Lessons to keep: always check the git author email before the first commit of a new repo "
            "(git config user.email inside the repo), and verify with the GitHub API "
            "(gh api repos/&lt;user&gt;/&lt;repo&gt;/commits) that commits show linked_account = "
            "adityadevlops-dot.")]

    # ================= 4. HOW RAG WORKS =================
    s += [P("4. How RAG works in this project — the complete walkthrough", H1),
          P("4.1 The big picture — one question's journey", H2),
          P("Stages 1–2 run once at server startup; stages 3–8 run on every request:"),
          Paragraph("STARTUP (once)<br/>"
                    "  data/corpus/*.md|*.txt --load--&gt; docs {doc_id: text}<br/>"
                    "  docs --chunk--&gt; chunks (doc_id, heading, index, text)  [16 chunks from 3 docs]<br/>"
                    "  chunks --fit--&gt; TF-IDF matrix (or sentence-transformer vectors) + BM25 index<br/><br/>"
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
          P("4.2 Stage-by-stage — what the code actually does", H2),
          T([["Stage", "Module", "Details"],
             ["1. Load", "app.py load_corpus()", "Reads every .md and .txt in data/corpus/ at startup. The filename without extension is the doc_id (retrieval, evaluation, rl_optimization) and the citation prefix."],
             ["2. Chunk", "chunking.py", "Markdown headings split each document into sections; each section is cut into 220-word windows with 40-word overlap (step = 180 words); pieces under 20 characters are dropped. Each chunk stores an md5 chunk_id, doc_id, heading, chunk_index and citation string doc#index § Heading."],
             ["3. Embed", "embeddings.py", "Default TfidfEmbedder: scikit-learn TfidfVectorizer (1–2 word n-grams, sublinear TF, up to 20,000 features) fitted on all chunks. If EMBEDDING_MODEL is set and sentence-transformers is installed, SentenceTransformerEmbedder replaces it. Vectors are L2-normalised, so cosine similarity is one matrix multiply."],
             ["4. BM25", "retriever.py BM25Index", "Okapi BM25 over lowercased alphanumeric tokens, k1 = 1.5, b = 0.75. IDF = log(1 + (N − n + 0.5)/(n + 0.5)). Term frequency is saturated and normalised by chunk length against average chunk length."],
             ["5. Fuse", "retriever.py HybridRetriever", "Both rankers order all chunks. For each chunk: fused = bm25_weight / (rrf_k + rank_bm25 + 1) + (1 − bm25_weight) / (rrf_k + rank_dense + 1). Sorted by fused score, filtered by min_score, top_k returned with bm25_score, dense_score and fused score."],
             ["6. Generate", "generator.py", "ExtractiveGenerator splits each retrieved chunk into sentences (longer than 25 chars), scores them by count of question keywords present + 0.35 × retrieval score, picks the best 5, restores corpus order and joins them with [doc#n § Heading] after every sentence. If LLM_PROVIDER + API key are set, llm_generate() calls OpenAI or Anthropic with a strict ‘answer ONLY from this context’ prompt."],
             ["7. Cache", "cache.py", "SQLite table answers(qhash, question, payload, vector, created) in data/cache.sqlite3. Exact lookup hashes the normalised question with SHA-256. Semantic lookup compares the query vector to cached question vectors in memory and accepts cosine ≥ 0.92. Responses carry cache_hit = exact | semantic | none | bypassed."],
             ["8. Serve", "app.py + static/index.html", "FastAPI exposes /api/ask, /api/eval, /api/train, /api/health, /api/docs. The dashboard calls them with fetch() and renders answer, citation pills, retrieved sources with score bars, metric bars and the reward chart."]],
            [20 * mm, 34 * mm, 116 * mm]),
          P("4.3 Worked example — tracing a real question", H2),
          P("Live demo question: <b>“What is GRPO and how does the RL loop use it?”</b>"),
          *UL(["BM25 ranks chunks containing the rare terms “grpo” and “rl” highly because they have high IDF in a 16-chunk corpus.",
               "The TF-IDF dense ranker adds chunks that share vocabulary like “reward”, “group”, “candidates” even where exact words differ.",
               "RRF with default weights balances the lists; top 5 fused chunks: rl_optimization#0 § GRPO background, rl_optimization#2 § Reward design, evaluation#3 § Context recall and precision, rl_optimization#1 § GRPO in this project, evaluation#0 § Why evaluation matters.",
               "The extractive generator picked 5 sentences that scored well on query keywords and appended each citation, e.g. “…which is why DeepSeek used it to train reasoning models. [rl_optimization#0 § GRPO background]”.",
               "Every sentence carried a citation → citation coverage 1.0 and the answer is auditable sentence by sentence.",
               "The answer was stored in SQLite; asking again (or a near-identical phrasing with cosine ≥ 0.92) returns from cache with cache_hit = exact or semantic."]),
          P("Why hybrid? BM25 catches exact terms (names, IDs, rare words). Dense/TF-IDF similarity catches "
            "meaning overlap even when wording differs. RRF combines them by rank, so neither score scale "
            "has to be normalised. Moving the BM25 weight slider shows the trade-off live.")]

    # ================= 5. EVALUATION =================
    s += [P("5. How evaluation works — the harness and every metric", H1),
          P("The eval set is <b>data/eval_set.jsonl</b>: one JSON object per line with question, "
            "reference_answer and expected_docs (12 questions shipped). POST /api/eval or "
            "scripts/run_eval.py calls evaluator.evaluate(), which for each question runs the pipeline "
            "with the cache deliberately bypassed (_ask_uncached), so scores always reflect fresh "
            "retrieval + generation. RagMetrics.score() computes six numbers per answer; the harness "
            "adds expected-doc hit rate and latency."),
          T([["Metric", "Exact computation in metrics.py", "Failure it catches"],
             ["Faithfulness", "Split answer into sentences; a sentence is supported if ≥ 50% of its non-stopword terms appear in the retrieved contexts. Score = supported / total sentences.", "Generated content not in context"],
             ["Answer relevancy", "|question keywords ∩ answer keywords| / |question keywords|.", "Answer drifts off-topic"],
             ["Context recall", "|reference-answer keywords ∩ retrieved-context keywords| / |reference-answer keywords|.", "Retriever missed needed passages"],
             ["Context precision", "Share of top-5 contexts whose keyword overlap with the question is ≥ 25%.", "Noisy chunks reach the generator"],
             ["Citation coverage", "Share of answer sentences that carry a citation.", "Uncited claims / broken grounding"],
             ["Answer correctness", "Term-level F1 (bag of non-stopword keywords) between answer and reference answer.", "Right topic, wrong or noisy facts"],
             ["Expected doc hit rate", "Share of expected_docs present in the retrieved contexts.", "Wrong document retrieved"],
             ["Overall", "Arithmetic mean of the six metrics defined for the question.", "One-line health KPI"],
             ["Latency", "Wall-clock ms per question, averaged over the set.", "Performance regressions"]],
            [28 * mm, 82 * mm, 60 * mm]),
          P("The summary averages each metric over questions that have it. Because the extractive "
            "generator copies real sentences, faithfulness and citation coverage are 100% by construction. "
            "Correctness is the hard one (22%): the extractive answer includes surrounding sentences beyond "
            "the exact reference wording — an LLM generator with a tighter prompt is expected to raise it. "
            "The 8 pytest tests assert chunking behaviour, retrieval ordering, exact and semantic cache "
            "hits, metric edge cases, evaluation output shape and that the RL loop does not decrease reward."),
          P("Rule of thumb for reading the scorecard: low recall → retriever is missing documents (fix "
            "top_k/embeddings/reranker); low precision → too much noise reaches the generator (rerank or "
            "lower top_k); low faithfulness → generator invents things (tighten prompt/grounding); low "
            "relevancy → answer drifts (better synthesis).")]

    # ================= 6. GRPO LOOP =================
    s += [P("6. How the GRPO-style RL loop works", H1),
          P("rl_loop.py implements the DeepSeek GRPO idea at the level this project can do honestly: the "
            "“policy” is the retriever configuration, the reward is the weighted evaluation score, and no "
            "value network is trained — the group mean is the baseline. Each iteration:"),
          *UL(["Start from the current policy (top_k, bm25_weight, rrf_k).",
               "Sample a group of group_size configs: current policy plus random neighbours (top_k ± 2, "
               "bm25_weight ± 0.25, rrf_k ± 20, clamped to valid ranges; seeded RNG for reproducibility).",
               "Score each config on the full eval set. Reward = 0.30 faithfulness + 0.25 correctness + "
               "0.20 recall + 0.10 relevancy + 0.10 precision + 0.05 citation coverage (REWARD_WEIGHTS).",
               "Baseline = mean reward of the group; advantage of a config = max(0, reward − mean).",
               "Next policy moves 50% (learning_rate 0.5) toward the advantage-weighted average of "
               "better-than-average configs; the overall best config seen so far is remembered.",
               "After the last iteration the best config is evaluated again; POST /api/train adopts it as "
               "the live policy and clears the cache so new answers use the tuned retriever."]),
          P("Live run on the shipped corpus: iteration 1 group rewards [0.7183, 0.7202, 0.7085, 0.7209], "
            "mean 0.7170; final best reward 0.7219 with top_k = 6, bm25_weight = 0.40, rrf_k = 45. The gain "
            "is small because the 3-document corpus is already easy; on a larger corpus the search space "
            "matters more."),
          P("Honest framing for interviews and your resume: this is <b>GRPO-inspired</b> — it uses GRPO's "
            "group-relative baseline and advantage weighting, but the policy is a 3-number retriever "
            "configuration updated by a lightweight surrogate move, not an LLM trained with token-level "
            "policy gradients. Say exactly that; it is defensible and shows you understand the algorithm.")]

    # ================= 7. LIVE DEMO =================
    s += [P("7. The live demo — what was actually run and seen", H1),
          P("On 22 Dec 2026 the app was started locally and all three tabs were exercised in Chrome:"),
          T([["Tab", "Action", "Observed output"],
             ["Chat", "Asked “What is GRPO and how does the RL loop use it?”",
              "Grounded answer with citation pills (rl_optimization#0 § GRPO background, rl_optimization#2 § Reward design, evaluation#3 § Context recall and precision, rl_optimization#1 § GRPO in this project, evaluation#0 § Why evaluation matters) and 5 retrieved source cards with scores."],
             ["Evaluate", "Pressed “Run evaluation” (12 questions)",
              "Faithfulness 100%, answer relevancy 78%, context recall 82%, context precision 72%, citation coverage 100%, answer correctness 22%, overall 76%, doc-hit 100%, mean latency 1.54 ms."],
             ["RL Train", "6 iterations, group size 4",
              "Log: Iter 1 group rewards [0.7183, 0.7202, 0.7085, 0.7209] mean 0.717 → best 0.7209; … Iter 6 best 0.7219. Learned config top_k = 6, bm25_weight = 0.40, rrf_k = 45, reward 0.7219, faithfulness 100%, overall 76%. Reward curve drawn live; config auto-applied to the live retriever."],
             ["Bug found", "Learned-config panel rendered stray “/span&gt;” text",
              "Root cause: a leftover barRow(...).replace(...) call in static/index.html. Fixed, committed as “fix(ui): remove stray span markup in learned config panel” and pushed."]],
            [20 * mm, 52 * mm, 98 * mm]),
          P("Health endpoint during the demo: GET /api/health returned ok: true, documents: 3, chunks: 16, "
            "embedder: tfidf, cache entries: 1, config: top_k 5, bm25_weight 0.5, rrf_k 60 before training. "
            "One earlier server start attempt failed with WinError 10048 (port already bound) because a "
            "minimised PowerShell window had already taken port 8000."),
          P("How the screens looked: dark navy/violet glassmorphism header (“RAG+EVAL — Retrieval · "
            "Citations · Evaluation · RL Optimization”) with a live status pill (“online · tfidf · 16 "
            "chunks”), three tabs, left chat area and right retrieved-sources panel, metric bars on the "
            "Evaluate tab, and a training log + reward chart + learned-config panel on the RL Train tab.")]

    # ================= 8. HOW TO RUN =================
    s += [P("8. How to run and use it", H1),
          P("8.1 Start the app", H2),
          Paragraph("cd C:\\Users\\adity\\Desktop\\rag+eval<br/>.\\run.ps1<br/><br/>"
                    "# or manually:<br/>"
                    "$env:PYTHONPATH='src'<br/>"
                    "python -m uvicorn rag_eval.app:app --host 127.0.0.1 --port 8000<br/><br/>"
                    "# then open http://127.0.0.1:8000<br/><br/>"
                    "# checks:<br/>"
                    "python -m pytest tests/ -q<br/>"
                    "python scripts/run_eval.py<br/>"
                    "python scripts/train_rl.py", CODE),
          P("Requirements: Python 3.10+ (built on 3.13). No GPU and no API key needed."),
          T([["Symptom", "Fix"],
             ["Port 8000 already in use", "Run with --port 8001, or close the old server window"],
             ["'No module named rag_eval'", "Set PYTHONPATH=src (PowerShell: $env:PYTHONPATH='src')"],
             ["Dashboard shows server offline", "Ensure the uvicorn window is open and on the right port"],
             ["Answers don't change after editing corpus", "Restart the server and delete data/cache.sqlite3"]],
            [60 * mm, 110 * mm]),
          P("8.2 Dashboard tour", H2),
          *UL(["<b>Chat:</b> type a question or click a suggestion chip. The answer appears with a citation "
               "pill per sentence; the right-hand panel lists the exact chunks used (BM25, dense and fused "
               "scores + score bar). Under the answer: cache status (fresh/exact/semantic), latency, "
               "citation count, generator. Retriever sliders: top-k (1–10), BM25 weight (0–1), RRF k "
               "(10–120); “Apply config &amp; clear cache” resets.",
               "<b>Evaluate:</b> “Run evaluation” scores all 12 questions with cache bypassed; seven bars "
               "appear (green ≥ 70%, amber 45–69%, red &lt; 45%) and a per-question table shows where "
               "scores drop. Use it as a regression test after every change.",
               "<b>RL Train:</b> choose iterations (2–14) and group size (2–8); “Start RL training” streams "
               "the group rewards, draws the reward curve, and auto-applies the learned config to the live "
               "retriever (cache cleared)."]),
          P("8.3 What/where to use it", H2),
          T([["Situation", "How to use it"],
             ["Learning and practising RAG", "Ask the shipped corpus about retrieval, evaluation and RL; read the source cards to see how grounding works."],
             ["Your own study knowledge base", "Drop .md/.txt notes into data/corpus/, add 3–10 eval questions per doc to data/eval_set.jsonl, restart, delete the cache, Evaluate → Train."],
             ["Interview demo / portfolio", "Show a cited answer, the scorecard and the reward curve in three clicks; explain the honest GRPO framing."],
             ["Building a product", "Keep the eval harness, cache and optimizer; swap TF-IDF for real embeddings + vector DB + reranker, add LLM generation and abstention (Chapters 10–11)."]],
            [48 * mm, 122 * mm]),
          P("Adding your own data: document filename (without extension) becomes doc_id; write informative "
            "Markdown headings because they become citation sections. Eval line format: "
            "{\"question\": \"...\", \"reference_answer\": \"...\", \"expected_docs\": [\"my_doc\"]}. "
            "Restart the server and delete data/cache.sqlite3 afterwards.")]

    # ================= 9. INDUSTRY =================
    s += [P("9. Where this kind of system is used in industry", H1),
          T([["Domain", "Use", "Why this design fits"],
             ["Internal knowledge base", "HR policies, onboarding, engineering docs Q&A", "Citations let employees verify sources; cache handles repeats"],
             ["Customer support", "Deflect tickets from help-centre articles", "Grounded answers reduce wrong info; eval harness catches regressions"],
             ["Legal &amp; compliance", "Search contracts, regulations, audit material", "Every sentence traceable to a paragraph"],
             ["Healthcare &amp; pharma", "Protocol lookup, clinical documentation support", "Abstention on missing context; faithfulness as safety gate"],
             ["Education", "Course assistant over lecture notes and textbooks", "Students see which passage supports an answer"],
             ["Finance &amp; research", "Earnings calls, filings, research reports Q&A", "Per-question recall/precision exposes coverage gaps"],
             ["Developer tools", "Docs copilot for an API or SDK", "Chunk headings map cleanly to doc pages; eval set is the test suite"]],
            [36 * mm, 70 * mm, 64 * mm]),
          P("When not to use it as-is: open-ended chat, high write throughput, multimodal documents "
            "(images/audio) or multi-tenant SaaS — those need the upgrades in the roadmap.")]

    # ================= 10. PRODUCTION METRICS + ROADMAP =================
    s += [P("10. Production-level metrics and the roadmap", H1),
          P("The current system is a portfolio-grade prototype. These are the metrics a production RAG "
            "service is judged on, and the phases to get there — each phase measurable with the existing "
            "eval harness."),
          T([["Category", "Metric", "Why it matters"],
             ["Quality", "Faithfulness, correctness, citation coverage per release", "Prevents silent quality regressions"],
             ["Quality", "Hallucination rate on unanswerable questions", "Safety and trust"],
             ["Retrieval", "Recall@k, MRR, nDCG, empty-result rate", "Diagnoses whether to fix data or model"],
             ["Performance", "Latency p50/p95/p99 (retrieval, LLM, cache), QPS", "User experience and SLOs"],
             ["Cost", "Cost per query, tokens per answer, cache hit ratio", "Control spend; caching often saves 30–60%"],
             ["Reliability", "Error rate (5xx), timeout rate, uptime, fallback rate", "Operational health"],
             ["Product", "Deflection rate, answer acceptance, thumbs-up rate", "Business value"],
             ["Data freshness", "Ingestion lag, index age, failed documents", "Stale answers are wrong answers"]],
            [28 * mm, 66 * mm, 76 * mm]),
          P("Suggested SLOs for a pilot: p95 latency &lt; 2 s (classic retrieval) or &lt; 6 s (with LLM), "
            "faithfulness ≥ 0.95, citation coverage = 1.0, error rate &lt; 0.5%, cache hit ratio tracked "
            "per release."),
          P("Phase 1 — Retrieval quality", H2),
          *UL(["Real embedding model (bge-small, all-MiniLM-L6-v2, e5-small) + vector DB (pgvector, Qdrant, Chroma, FAISS).",
               "Cross-encoder reranker over top-20 → top-5 (biggest single quality win). Add MMR to cut duplicate chunks.",
               "Query rewriting (HyDE / multi-query) and metadata filters (date, department, access level).",
               "Measure: recall@k, MRR, nDCG, context precision."]),
          P("Phase 2 — Trustworthy generation", H2),
          *UL(["LLM provider with a strict grounded prompt and inline citations; streaming output.",
               "Abstention: below a score threshold say “not found in the corpus” instead of guessing.",
               "Clickable citations to the source passage; structured output {answer, citations[], confidence, unanswerable}.",
               "Red-team set of unanswerable questions to track hallucination rate."]),
          P("Phase 3 — Evaluation at scale", H2),
          *UL(["Expand eval set to 100–500 questions with slices per document and question type.",
               "LLM-as-judge grading for correctness/groundedness with human spot-checks; adopt RAGAS or DeepEval.",
               "CI gate: block merges when overall drops or faithfulness &lt; 0.9; snapshot golden scores in git.",
               "User feedback (thumbs) logged into the eval set."]),
          P("Phase 4 — Operations, architecture and security", H2),
          *UL(["Dockerfile + docker-compose (app + vector DB + monitoring); CI/CD with tests + eval gate.",
               "Auth, rate limiting, quotas, API keys; per-tenant isolation and per-document access control.",
               "Structured logging + OpenTelemetry traces (retrieve → rerank → generate spans).",
               "Incremental ingestion queue, document versioning, DB backups, rolling deploys with health checks.",
               "Prompt-injection defence (retrieved text is data, never instructions), PII redaction, audit log, "
               "secret management, dependency scanning."])]

    # ================= 11. MAKE IT BIG =================
    s += [P("11. How to make it big — plan, resume and interviews", H1),
          P("<b>Make the corpus real.</b> A RAG project is judged by its knowledge base and eval set more "
            "than by the code. Pick one rich domain you know and build 100+ well-labelled questions."),
          P("<b>Add differentiators one per week:</b>"),
          *UL(["Weeks 1–2: real embeddings + vector DB + reranker; commit eval improvements.",
               "Weeks 3–4: LLM answers + streaming UI + abstention; red-team eval set.",
               "Weeks 5–6: richer UI with source preview and feedback buttons.",
               "Weeks 7–8: monitoring dashboard (latency, cost, cache hit rate, faithfulness over time).",
               "Weeks 9–10: Docker + deploy with auth; write a blog post.",
               "Weeks 11–12: second domain or multi-tenant demo; CI with eval gates."]),
          P("<b>Grow commits honestly.</b> Every document, eval question, metric, test and experiment is a "
            "real commit. Use Conventional Commits (feat/fix/docs/test/data/chore), keep PRs small, and keep "
            "the repo-local git email set to adityadevlops@gmail.com. Over a few months this becomes "
            "hundreds of genuine commits that hold up in an interview."),
          P("Resume bullets you can use now:", H2),
          *UL(["Built a local-first RAG system with hybrid BM25 + dense retrieval (RRF fusion), per-sentence "
               "citations and SQLite exact/semantic answer caching; FastAPI backend and dark single-page dashboard.",
               "Designed a RAGAS-style evaluation harness (faithfulness, relevancy, recall, precision, "
               "citation coverage, correctness) over a labelled eval set; achieved 100% faithfulness and 100% "
               "citation coverage on the baseline.",
               "Implemented a DeepSeek GRPO-inspired optimizer that tunes retriever hyperparameters against "
               "eval reward using a group-relative baseline; integrated CLI, 8 unit tests and eval artifacts."]),
          P("Interview questions to be ready for: why RRF instead of score averaging; how faithfulness is "
            "computed and its limits (keyword overlap, not entailment); why the cache must be cleared when "
            "config changes; what GRPO's baseline is and why no value network is needed; recall vs precision "
            "for retrieval tuning; why the extractive generator cannot hallucinate."),
          P("11.1 30-60-90 day plan", H2),
          T([["Window", "Focus", "Deliverables"],
             ["Days 1–30", "Master the system; real corpus + eval set; real embeddings and reranker", "200+ eval questions; recall/precision report; 10+ real commits"],
             ["Days 31–60", "LLM generation with abstention; red-team set; CI eval gate; Docker", "Hallucination-rate table; Dockerfile + compose; CI workflow; demo video"],
             ["Days 61–90", "Deploy with auth; monitoring; blog post; polish README", "Public demo; latency/cost dashboard; blog + LinkedIn post; 100+ total commits"]],
            [22 * mm, 68 * mm, 80 * mm]),
          P("Next concrete steps, in order: run .\\run.ps1 and use the three tabs yourself; add 3 of your own "
            "documents and 10 eval questions and re-run Evaluate/Train; install sentence-transformers and set "
            "EMBEDDING_MODEL=all-MiniLM-L6-v2 and compare scores; implement a cross-encoder reranker with a test.")]

    # ================= 12. GITHUB OPS =================
    s += [P("12. Repository and GitHub operations — keep it credited to you", H1),
          T([["Fact", "Value"],
             ["Remote", "origin → https://github.com/adityadevlops-dot/RAG-EVAL.git (branch main)"],
             ["Repo-local git identity", "Aditya Kumar Chaubey &lt;adityadevlops@gmail.com&gt; (overrides global config in this folder only)"],
             ["Global git config", "still adityaworrx@gmail.com — do not commit outside this folder with it if you want credit"],
             ["GitHub CLI", "%LOCALAPPDATA%\\Programs\\GitHubCLI\\gh.exe, logged in as adityadevlops-dot (keyring)"],
             ["Verification", "gh api repos/adityadevlops-dot/RAG-EVAL/commits?per_page=1 → author.login = adityadevlops-dot"],
             ["Commits at last check", "24, every one linked to adityadevlops-dot"]],
            [46 * mm, 124 * mm]),
          P("Daily commands from the project folder:", H2),
          Paragraph("cd C:\\Users\\adity\\Desktop\\rag+eval<br/>"
                    "git status<br/>"
                    "git add -A<br/>"
                    "git commit -m \"feat: describe the change\"<br/>"
                    "git push origin main<br/><br/>"
                    "# verify the latest commit is credited to you:<br/>"
                    "$gh = \"$env:LOCALAPPDATA\\Programs\\GitHubCLI\\gh.exe\"<br/>"
                    "&amp; $gh api \"repos/adityadevlops-dot/RAG-EVAL/commits?per_page=1\"", CODE),
          P("If a push or `gh` call times out, the network to github.com is intermittent — simply retry. "
            "If you ever see commits credited to adityaworxx, the author email was wrong: check "
            "git config user.email inside the repo and rewrite with filter-branch plus a force push "
            "(as done in Chapter 3.3). To make all future repos on this PC default to your account, run "
            "once: git config --global user.email \"adityadevlops@gmail.com\" (not yet applied).")]

    # ================= 13. QUICK REFERENCE =================
    s += [PageBreak(),
          P("13. One-page quick reference", H1),
          T([["I want to…", "Do this"],
             ["Start the app", "cd Desktop\\rag+eval → .\\run.ps1 → open http://127.0.0.1:8000"],
             ["Ask with citations", "Chat tab, or POST /api/ask {\"question\": \"...\"}"],
             ["See the scorecard", "Evaluate tab → Run evaluation, or python scripts/run_eval.py"],
             ["Train the retriever", "RL Train tab → Start RL training, or python scripts/train_rl.py"],
             ["Use my own documents", "Put .md/.txt in data/corpus/, add questions to data/eval_set.jsonl, restart, delete data/cache.sqlite3"],
             ["Tune retrieval by hand", "Sliders in Chat: top_k, bm25_weight, rrf_k → Apply config &amp; clear cache"],
             ["Run the tests", "python -m pytest tests/ -q (8 tests)"],
             ["Rebuild this PDF", "python scripts/make_handbook_pdf.py"],
             ["Rebuild the guide PDF", "python scripts/make_guide_pdf.py"],
             ["Rebuild the build write-up", "python scripts/make_pdf.py"],
             ["Push changes to GitHub", "git add -A → git commit -m \"...\" → git push origin main"],
             ["Reset answers", "Delete data/cache.sqlite3 (or restart with a fresh DB)"],
             ["See metrics definitions", "Chapter 5 of this handbook; Section 7 of USER_GUIDE_AND_ROADMAP.pdf"],
             ["Plan production work", "Chapter 10 (metrics + phases) and Chapter 11 (12-week plan)"]],
            [44 * mm, 126 * mm]),
          P("File map at a glance", H2),
          Paragraph("rag+eval/<br/>"
                    "  RAG_EVAL_COMPLETE_HANDBOOK.pdf     ← this file<br/>"
                    "  docs/PROJECT_DOCUMENTATION.pdf    build write-up<br/>"
                    "  docs/USER_GUIDE_AND_ROADMAP.pdf  operating guide + roadmap<br/>"
                    "  docs/architecture.svg             pipeline diagram<br/>"
                    "  src/rag_eval/                     chunking, embeddings, retriever, cache, generator,<br/>"
                    "                                    pipeline, metrics, evaluator, rl_loop, app<br/>"
                    "  static/index.html                 dashboard UI<br/>"
                    "  data/corpus/                      knowledge base (.md/.txt)<br/>"
                    "  data/eval_set.jsonl               labelled eval questions<br/>"
                    "  scripts/                          run_eval, train_rl, make_*_pdf<br/>"
                    "  tests/                            pytest suite (8 tests)<br/>"
                    "  run.ps1                           one-command launcher", CODE),
          Spacer(1, 6 * mm),
          P("— End of handbook —", SUB)]

    doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm,
                            topMargin=15 * mm, bottomMargin=17 * mm,
                            title="RAG+Eval — Complete Handbook",
                            author="Aditya Kumar Chaubey")
    doc.build(s, onFirstPage=page_footer, onLaterPages=page_footer)
    print(f"Wrote {OUT} ({OUT.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    build()
