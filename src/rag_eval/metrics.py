"""RAGAS-style evaluation metrics (no LLM judge required).

- Faithfulness: fraction of answer claims supported by retrieved context.
- Answer relevancy: overlap between question and answer key terms.
- Answer correctness: F1 against a reference answer (when provided).
- Context recall: fraction of reference-answer terms found in retrieved context.
- Context precision: how much of the retrieved context is actually relevant.
- Citation coverage: answers with at least one citation per sentence.
"""
from __future__ import annotations

import re
from collections import Counter

STOP = set("""a an the is are was were be been being what which who whom whose when where
why how does do did can could should would may might must shall will i you he she it we they
this that these those of in on at to for from with by about as into than then too very""".split())


def _terms(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", text.lower())
            if t not in STOP and len(t) > 2]


def _f1(pred_terms: list[str], ref_terms: list[str]) -> float:
    if not ref_terms:
        return 0.0
    p, r = Counter(pred_terms), Counter(ref_terms)
    common = sum((p & r).values())
    if common == 0:
        return 0.0
    prec = common / max(len(pred_terms), 1)
    rec = common / len(ref_terms)
    return 2 * prec * rec / (prec + rec)


class RagMetrics:
    @staticmethod
    def faithfulness(answer: str, contexts: list[str], sentences: list[dict] | None = None) -> float:
        """Share of answer sentences whose key terms appear in context."""
        ctx_terms = set(" ".join(contexts).lower().split())
        sents = [s["text"] for s in sentences] if sentences else \
            [s.strip() for s in re.split(r"(?<=[.!?])\s+", answer) if s.strip()]
        if not sents:
            return 0.0
        supported = 0
        for s in sents:
            terms = _terms(s)
            if not terms:
                supported += 1
                continue
            hit = sum(1 for t in terms if t in ctx_terms)
            if hit / len(terms) >= 0.5:
                supported += 1
        return supported / len(sents)

    @staticmethod
    def answer_relevancy(question: str, answer: str) -> float:
        q, a = set(_terms(question)), set(_terms(answer))
        if not q:
            return 0.0
        return len(q & a) / len(q)

    @staticmethod
    def context_recall(reference_answer: str, contexts: list[str]) -> float:
        ref = set(_terms(reference_answer))
        if not ref:
            return 0.0
        ctx = set(_terms(" ".join(contexts)))
        return len(ref & ctx) / len(ref)

    @staticmethod
    def context_precision(question: str, contexts: list[str], top_k: int = 5) -> float:
        q = set(_terms(question))
        if not q or not contexts:
            return 0.0
        relevant = 0
        for i, c in enumerate(contexts[:top_k], start=1):
            overlap = len(q & set(_terms(c))) / max(len(q), 1)
            if overlap >= 0.25:
                relevant += 1
        return relevant / min(top_k, len(contexts))

    @staticmethod
    def citation_coverage(sentences: list[dict]) -> float:
        if not sentences:
            return 0.0
        return sum(1 for s in sentences if s.get("citation")) / len(sentences)

    @staticmethod
    def answer_correctness(answer: str, reference: str) -> float:
        return _f1(_terms(answer), _terms(reference))

    @classmethod
    def score(cls, question: str, answer_obj, reference: str | None = None) -> dict:
        contexts = [c["text"] for c in answer_obj.contexts]
        out = {
            "faithfulness": round(cls.faithfulness(answer_obj.answer, contexts,
                                                    answer_obj.sentences), 4),
            "answer_relevancy": round(cls.answer_relevancy(question, answer_obj.answer), 4),
            "context_recall": round(cls.context_recall(reference or "", contexts), 4) if reference else None,
            "context_precision": round(cls.context_precision(question, contexts), 4),
            "citation_coverage": round(cls.citation_coverage(answer_obj.sentences), 4),
            "answer_correctness": round(cls.answer_correctness(answer_obj.answer, reference), 4) if reference else None,
        }
        vals = [v for v in out.values() if v is not None]
        out["overall"] = round(sum(vals) / len(vals), 4) if vals else 0.0
        return out
