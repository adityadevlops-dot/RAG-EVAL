"""Generate docs/PROJECT_DOCUMENTATION.pdf with reportlab."""
import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "PROJECT_DOCUMENTATION.pdf"

styles = getSampleStyleSheet()
TITLE = ParagraphStyle("t", parent=styles["Title"], fontSize=26, leading=32,
                       textColor=colors.HexColor("#3b2fb8"))
SUB = ParagraphStyle("s", parent=styles["Normal"], alignment=TA_CENTER,
                     fontSize=13, leading=18, textColor=colors.HexColor("#555577"))
H1 = ParagraphStyle("h1", parent=styles["Heading1"], fontSize=17, leading=22,
                    textColor=colors.HexColor("#3b2fb8"), spaceBefore=16, spaceAfter=8)
H2 = ParagraphStyle("h2", parent=styles["Heading2"], fontSize=13.5, leading=18,
                    textColor=colors.HexColor("#222244"), spaceBefore=12, spaceAfter=5)
BODY = ParagraphStyle("b", parent=styles["Normal"], fontSize=11, leading=15.5,
                      alignment=TA_JUSTIFY, spaceAfter=6)
CODE = ParagraphStyle("c", parent=styles["Code"], fontSize=9.5, leading=13,
                      backColor=colors.HexColor("#f2f2fa"), borderPadding=8, spaceAfter=8)
SMALL = ParagraphStyle("sm", parent=BODY, fontSize=9.5, textColor=colors.HexColor("#666688"))


def P(text, style=BODY):
    return Paragraph(text, style)


def tbl(data, widths):
    t = Table(data, colWidths=widths)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#3b2fb8")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#f6f6fc"), colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c9c9e0")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def build():
    eval_sum, rl = {}, {}
    try:
        eval_sum = json.loads((ROOT / "data" / "eval_results.json").read_text())["summary"]
    except Exception:
        pass
    try:
        rl = json.loads((ROOT / "data" / "rl_results.json").read_text())
    except Exception:
        pass

    story = []
    story += [Spacer(1, 32 * mm), P("RAG + EVAL", TITLE),
              P("Retrieval-Augmented Generation with Citations,<br/>Automated Evaluation &amp; GRPO-Style RL Optimization", SUB),
              Spacer(1, 10 * mm),
              P("Project Documentation — what was built, how it works, and how to run it.", SUB),
              Spacer(1, 14 * mm),
              P("Built for: Aditya Kumar Chaubey &nbsp;·&nbsp; Stack: Python 3.13, scikit-learn, FastAPI, SQLite &nbsp;·&nbsp; No API key required", SMALL),
              PageBreak()]

    story += [P("1. What is this project?", H1),
        P("RAG+Eval is a complete, local-first Retrieval-Augmented Generation (RAG) system. You ask a "
          "question, the system retrieves the most relevant passages from a knowledge base, generates an "
          "answer where <b>every sentence carries a citation</b> back to its source chunk, and caches the "
          "answer so repeat questions return in milliseconds. On top of the RAG pipeline sit two advanced "
          "layers that make this a strong resume project: an <b>automated evaluation harness</b> (RAGAS-style "
          "metrics) and a <b>DeepSeek-style GRPO reinforcement-learning loop</b> that automatically learns "
          "the best retriever configuration by maximizing evaluation reward."),
        P("Everything runs offline on your machine — no OpenAI/Anthropic key needed. Optional LLM "
          "generation and real sentence-transformer embeddings can be enabled with environment variables."), ]

    story += [P("2. Architecture at a glance", H1),
        P("Documents in <b>data/corpus/</b> are split into heading-aware chunks. A query goes through the "
          "SQLite answer cache first (exact hash, then semantic similarity). On a miss, the hybrid retriever "
          "fuses a BM25 lexical ranking with a dense TF-IDF/semantic ranking using Reciprocal Rank Fusion "
          "(RRF). The generator then composes a cited answer from the retrieved chunks. The eval harness "
          "scores answers on six metrics, and the GRPO loop treats those scores as rewards to tune the "
          "retriever — closing the loop from measurement to automatic improvement."),
        tbl([[P("<b>Layer</b>", BODY), P("<b>File</b>", BODY), P("<b>Job</b>", BODY)],
             ["Chunking", "src/rag_eval/chunking.py", "Heading-aware splits, stable IDs, citations"],
             ["Embeddings", "src/rag_eval/embeddings.py", "TF-IDF default; sentence-transformers optional"],
             ["Retriever", "src/rag_eval/retriever.py", "BM25 + dense fusion via RRF"],
             ["Cache", "src/rag_eval/cache.py", "SQLite exact + semantic answer cache"],
             ["Generator", "src/rag_eval/generator.py", "Cited extractive answers; optional LLM"],
             ["Pipeline", "src/rag_eval/pipeline.py", "cache → retrieve → generate → cache"],
             ["Metrics", "src/rag_eval/metrics.py", "Faithfulness, relevancy, recall, precision…"],
             ["Evaluator", "src/rag_eval/evaluator.py", "Runs eval set, dataset-level report"],
             ["RL loop", "src/rag_eval/rl_loop.py", "GRPO-style group policy search"],
             ["API + UI", "src/rag_eval/app.py, static/index.html", "FastAPI + modern dashboard"]],
            [34 * mm, 58 * mm, 78 * mm])]

    story += [P("3. How retrieval works", H1),
        P("<b>BM25</b> is lexical: it rewards chunks containing the query's exact terms, downweights words "
          "found in every document (idf), saturates repeated terms, and normalizes for document length. "
          "<b>Dense search</b> embeds text into vectors and ranks by cosine similarity, so paraphrases match. "
          "<b>RRF</b> merges the two rankings using ranks only — score += 1/(k + rank) with k = 60 — which "
          "makes incomparable score scales compatible. The <b>bm25_weight</b> knob (0–1) shifts the fusion "
          "between lexical and semantic; <b>top_k</b> controls how many chunks are fed to the generator. "
          "These knobs matter: too few chunks starve the answer, too many add noise and cost."),
        P("Chunking uses ~220-word windows with 40-word overlap and keeps the markdown heading path, so a "
          "citation like <b>retrieval#4 § Hybrid retrieval</b> points to an exact, readable passage.")]

    story += [P("4. Citations and the answer cache", H1),
        P("Every generated sentence is extracted from one specific chunk and tagged with that chunk's citation. "
          "The dashboard renders citations as clickable pills and shows the retrieved chunks with their BM25, "
          "dense, and fused scores — you can audit any claim in one click. The <b>cache</b> stores answers in "
          "SQLite keyed by a hash of the normalized question. Exact hits return instantly; semantic hits "
          "(cosine ≥ 0.92 to a previous question) reuse a grounded answer. Hits are flagged in the UI "
          "(⚡ exact / ⚡ semantic) and cleared whenever the retriever config changes."),
        P("<b>Latency note:</b> with the default extractive generator, fresh answers take ~2 ms and cached "
          "answers under 3 ms on this corpus — the cache mainly saves LLM cost/time when an LLM provider is enabled.")]

    story += [P("5. The evaluation harness (RAGAS-style, no LLM judge)", H1),
        P("The eval set (<b>data/eval_set.jsonl</b>) contains 12 questions with reference answers and expected "
          "source documents. Each answer is scored on: <b>faithfulness</b> (are claims supported by context?), "
          "<b>answer relevancy</b> (does it address the question?), <b>context recall</b> (is the reference covered "
          "by retrieved chunks?), <b>context precision</b> (is retrieved context actually relevant?), "
          "<b>citation coverage</b> (fraction of sentences with citations), and <b>answer correctness</b> "
          "(term-F1 vs reference). Cache is bypassed during evaluation so scores reflect pure retrieval + generation."),
        P("Measured results on the shipped corpus:", BODY)]
    if eval_sum:
        rows = [[P("<b>Metric</b>", BODY), P("<b>Score</b>", BODY)]]
        for k in ("faithfulness", "answer_relevancy", "context_recall", "context_precision",
                  "citation_coverage", "answer_correctness", "overall", "expected_doc_hit_rate"):
            v = eval_sum.get(k)
            rows.append([k, f"{v:.1%}" if isinstance(v, (int, float)) else str(v)])
        rows.append(["mean latency", f"{eval_sum.get('mean_latency_ms')} ms"])
        story.append(tbl(rows, [85 * mm, 85 * mm]))
    story.append(P("Faithfulness and citation coverage reach 100% because the extractive generator can only "
                   "quote what was retrieved — a design choice that trades fluency for perfect auditability. "
                   "Answer correctness is the weakest metric (≈22% term-F1): the extractive answer contains the "
                   "right facts but phrased differently from the short reference answers. Enabling an LLM "
                   "generator (Section 9) typically raises correctness substantially."))

    story += [P("6. The DeepSeek-style RL loop (GRPO)", H1),
        P("DeepSeek's <b>GRPO</b> (Group Relative Policy Optimization, from DeepSeekMath and R1) trains models by "
          "sampling a <b>group</b> of candidate outputs for the same prompt, scoring each with a reward, and using "
          "the <b>group mean as the baseline</b>. Candidates that beat their group-mates (positive advantage) are "
          "reinforced. No separate value network is needed, which makes training memory-efficient and stable."),
        P("This project applies the identical pattern to retriever tuning. The <b>policy</b> is the configuration "
          "(top_k, bm25_weight, rrf_k). Each iteration samples a group of 4 configs around the current policy, "
          "runs the full eval set for each, and computes a reward = weighted metrics (faithfulness 0.30, "
          "correctness 0.25, recall 0.20, relevancy 0.10, precision 0.10, citations 0.05). The policy then moves "
          "toward positive-advantage configs; the best config ever seen is kept and auto-applied to the live retriever."),
        P("<b>What it optimizes (and what it doesn't):</b> GRPO here tunes retrieval hyperparameters — it does not "
          "fine-tune a neural network or the LLM weights. That is the honest, reproducible interpretation: the same "
          "group-relative reinforcement pattern DeepSeek used for reasoning, applied to a system you can run on a laptop."),
        P("7. How to run everything", H1),
        P("Windows one-click:", BODY),
        Paragraph(".\\run.ps1        # creates venv, installs deps, starts server", CODE),
        P("…or manually:", BODY),
        Paragraph("pip install -r requirements.txt<br/>"
                  "$env:PYTHONPATH = \"src\"<br/>"
                  "python -m uvicorn rag_eval.app:app --host 127.0.0.1 --port 8000", CODE),
        P("Then open <b>http://127.0.0.1:8000</b>. The dashboard has three tabs: <b>💬 Chat</b> (ask questions, "
          "see sources and cache hits, tune retriever sliders live), <b>📊 Evaluate</b> (run the eval harness and "
          "view per-question scores), and <b>🚀 RL Train</b> (watch the GRPO reward curve climb and the learned "
          "config get applied). CLI equivalents: <b>python scripts/run_eval.py</b> and "
          "<b>python scripts/train_rl.py --iterations 8</b>. Tests: <b>python -m pytest tests/ -q</b> (8 tests).")]

    if rl:
        story += [P("Measured RL outcome (this machine):", BODY)]
        rows = [[P("<b>Item</b>", BODY), P("<b>Value</b>", BODY)],
                ["Starting reward (default config)", f"{rl['history'][0]['group_rewards'][0]:.4f}" if rl.get("history") else "—"],
                ["Best reward found", str(rl.get("best_reward"))],
                ["Learned config", str(rl.get("best_config"))]]
        fs = rl.get("final_summary") or {}
        for k in ("faithfulness", "context_recall", "overall"):
            if k in fs:
                rows.append([f"final {k}", f"{fs[k]}"])
        story.append(tbl(rows, [70 * mm, 100 * mm]))
        story.append(P("On this small corpus the default config is already near-optimal, so gains are modest "
                       "(0.718 → 0.722). That is expected and honest: RL shines when the starting point is poor or "
                       "the corpus is larger/noisier. Try it after swapping in your own documents — the dashboard's "
                       "reward curve will show the improvement clearly."))

    story += [P("8. Project structure", H1),
        Paragraph("rag+eval/<br/>"
                  "&nbsp;&nbsp;src/rag_eval/ &nbsp; chunking · embeddings · retriever · cache · generator<br/>"
                  "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; pipeline · metrics · evaluator · rl_loop · app<br/>"
                  "&nbsp;&nbsp;static/index.html &nbsp; dashboard UI<br/>"
                  "&nbsp;&nbsp;data/corpus/ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp; retrieval.md · evaluation.md · rl_optimization.md<br/>"
                  "&nbsp;&nbsp;data/eval_set.jsonl &nbsp; 12 labelled eval questions<br/>"
                  "&nbsp;&nbsp;scripts/ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; run_eval.py · train_rl.py · make_pdf.py<br/>"
                  "&nbsp;&nbsp;tests/ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; test_rag_eval.py (8 tests)<br/>"
                  "&nbsp;&nbsp;docs/PROJECT_DOCUMENTATION.pdf &nbsp; this file", CODE),
        P("9. Optional upgrades (5 minutes each)", H1),
        P("<b>Real embeddings:</b> <font face='Courier'>pip install sentence-transformers</font> and set "
          "<font face='Courier'>EMBEDDING_MODEL=all-MiniLM-L6-v2</font> — dense retrieval becomes semantic instead of TF-IDF. "
          "<b>LLM answers:</b> set <font face='Courier'>LLM_PROVIDER=openai</font> + <font face='Courier'>OPENAI_API_KEY</font> "
          "(or anthropic equivalents) — answers become fluent while still grounded in retrieved context with citations. "
          "<b>Your own documents:</b> drop .md/.txt files into data/corpus/ and add matching questions to eval_set.jsonl, "
          "then re-run eval and RL training. <b>Resume line:</b> “Built a local RAG system with hybrid BM25+semantic retrieval, "
          "per-sentence citations, SQLite semantic caching, a RAGAS-style eval harness, and a GRPO-style RL loop "
          "(DeepSeek-inspired) that auto-tunes retriever hyperparameters against eval reward — FastAPI + modern dashboard, 8 passing tests.”"),
        P("10. GitHub &amp; commits", H1),
        P("This folder is a git repository with an incremental commit history (each feature committed as it was built) "
          "on branch <b>main</b>. To publish: create an empty repo named <b>rag-eval</b> on GitHub (no README), then run "
          "<font face='Courier'>git remote add origin https://github.com/&lt;your-username&gt;/rag-eval.git</font> and "
          "<font face='Courier'>git push -u origin main</font>. The 400–500 commit goal: grow the history honestly by "
          "adding documents, eval questions, scripts, and features over time — recruiters can tell the difference between "
          "400 real commits and 400 empty ones, and the real history tells a much better story (see the PDF companion notes)."),
        Spacer(1, 10 * mm),
        P("— End of documentation —", SUB)]

    doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=16 * mm, bottomMargin=16 * mm,
                            title="RAG+Eval — Project Documentation", author="Aditya Kumar Chaubey")
    doc.build(story)
    print(f"Wrote {OUT} ({OUT.stat().st_size/1024:.0f} KB)")


if __name__ == "__main__":
    build()
