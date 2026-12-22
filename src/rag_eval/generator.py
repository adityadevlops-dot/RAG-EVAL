"""Answer generation.

Default: extractive synthesis — picks the most relevant sentences from
retrieved chunks and stitches them into an answer where every sentence
carries a citation like [doc-id#3]. Deterministic, offline, auditable.

If OPENAI_API_KEY / ANTHROPIC_API_KEY is set in the environment and
LLM_PROVIDER is configured, generate() routes to that provider instead
and still returns the retrieved context for citation grounding.
"""
from __future__ import annotations

import os
import re

from .retriever import ScoredChunk

STOP = set("""a an the is are was were be been being what which who whom whose when where
why how does do did can could should would may might must shall will i you he she it we they
this that these those of in on at to for from with by about as into""".split())


def _sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", text.replace("\n", " "))
    return [p.strip() for p in parts if len(p.strip()) > 25]


def _relevant_terms(q: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9]+", q.lower()) if t not in STOP and len(t) > 2}


class ExtractiveGenerator:
    name = "extractive"

    def generate(self, question: str, hits: list[ScoredChunk],
                 max_sentences: int = 5) -> dict:
        if not hits:
            return {"answer": "I couldn't find anything relevant in the corpus for "
                              "that question. Try rephrasing or adding more documents.",
                    "citations": [], "sentences": []}
        terms = _relevant_terms(question)
        scored: list[tuple[float, str, ScoredChunk]] = []
        for hit in hits:
            for sent in _sentences(hit.chunk.text):
                low = sent.lower()
                overlap = sum(1 for t in terms if t in low)
                score = overlap + 0.35 * hit.score * 10
                scored.append((score, sent, hit))
        scored.sort(key=lambda x: -x[0])
        picked = scored[:max_sentences]
        # keep original corpus order for readability
        picked.sort(key=lambda x: hits.index(x[2]))
        sentences, citations, seen = [], [], set()
        for _, sent, hit in picked:
            cite = hit.chunk.citation()
            sentences.append({"text": sent, "citation": cite})
            if cite not in seen:
                seen.add(cite)
                citations.append(cite)
        answer = " ".join(f"{s['text']} [{s['citation']}]" for s in sentences)
        return {"answer": answer, "citations": citations, "sentences": sentences}


def llm_generate(question: str, hits: list[ScoredChunk]) -> dict | None:
    provider = os.getenv("LLM_PROVIDER", "").strip().lower()
    context = "\n\n".join(f"[{h.chunk.citation()}] {h.chunk.text}" for h in hits)
    prompt = (f"Answer the question using ONLY the context below. Cite sources "
              f"like [doc#n] inline.\n\nContext:\n{context}\n\nQuestion: {question}")
    try:
        if provider == "openai" and os.getenv("OPENAI_API_KEY"):
            import urllib.request, json
            body = json.dumps({"model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                               "messages": [{"role": "user", "content": prompt}]}).encode()
            req = urllib.request.Request(
                "https://api.openai.com/v1/chat/completions", data=body,
                headers={"Content-Type": "application/json",
                         "Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"})
            with urllib.request.urlopen(req, timeout=60) as r:
                txt = json.loads(r.read())["choices"][0]["message"]["content"]
            return {"answer": txt, "citations": [h.chunk.citation() for h in hits],
                    "sentences": [{"text": txt, "citation": ""}]}
        if provider == "anthropic" and os.getenv("ANTHROPIC_API_KEY"):
            import urllib.request, json
            body = json.dumps({"model": os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-5"),
                               "max_tokens": 1024,
                               "messages": [{"role": "user", "content": prompt}]}).encode()
            req = urllib.request.Request(
                "https://api.anthropic.com/v1/messages", data=body,
                headers={"Content-Type": "application/json",
                         "x-api-key": os.environ["ANTHROPIC_API_KEY"],
                         "anthropic-version": "2023-06-01"})
            with urllib.request.urlopen(req, timeout=60) as r:
                txt = json.loads(r.read())["content"][0]["text"]
            return {"answer": txt, "citations": [h.chunk.citation() for h in hits],
                    "sentences": [{"text": txt, "citation": ""}]}
    except Exception:
        return None
    return None


def get_generator():
    return ExtractiveGenerator()
