"""Two-level answer cache.

1. Exact cache — normalised question hash → stored answer (SQLite).
2. Semantic cache — if a similar question was asked before (cosine above
   threshold), reuse its grounded context/answer and flag the hit.

Caches are what let repeated questions answer in milliseconds instead
of re-running retrieval + generation.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import threading
import time
from pathlib import Path

import numpy as np


def _norm(q: str) -> str:
    return " ".join(q.lower().strip().strip("?").split())


class AnswerCache:
    def __init__(self, db_path: str | Path = "data/cache.sqlite3",
                 semantic_threshold: float = 0.92):
        self.db_path = str(db_path)
        self.threshold = semantic_threshold
        self._lock = threading.Lock()
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
        self._mem_q: dict[str, np.ndarray] = {}
        self._load_vectors()

    def _conn(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        with self._conn() as c:
            c.execute("""CREATE TABLE IF NOT EXISTS answers
                (qhash TEXT PRIMARY KEY, question TEXT, payload TEXT,
                 vector TEXT, created INTEGER)""")

    def _load_vectors(self):
        try:
            with self._conn() as c:
                for h, v in c.execute("SELECT qhash, vector FROM answers"):
                    if v:
                        self._mem_q[h] = np.array(json.loads(v), dtype=np.float32)
        except Exception:
            pass

    def get_exact(self, question: str):
        h = hashlib.sha256(_norm(question).encode()).hexdigest()
        with self._conn() as c:
            row = c.execute("SELECT payload FROM answers WHERE qhash=?", (h,)).fetchone()
        return json.loads(row[0]) if row else None

    def get_semantic(self, question: str, embedder):
        if not self._mem_q:
            return None
        qv = embedder.embed_query(question)
        qv = qv / (np.linalg.norm(qv) or 1.0)
        best_h, best_s = None, -1.0
        for h, v in self._mem_q.items():
            s = float(np.dot(v, qv))
            if s > best_s:
                best_h, best_s = h, s
        if best_s >= self.threshold:
            with self._conn() as c:
                row = c.execute("SELECT payload FROM answers WHERE qhash=?",
                                (best_h,)).fetchone()
            if row:
                payload = json.loads(row[0])
                payload["cache_hit"] = "semantic"
                payload["cache_similarity"] = round(best_s, 4)
                return payload
        return None

    def put(self, question: str, payload: dict, embedder=None):
        h = hashlib.sha256(_norm(question).encode()).hexdigest()
        vec = None
        if embedder is not None:
            try:
                v = embedder.embed_query(question)
                v = (v / (np.linalg.norm(v) or 1.0)).astype(np.float32)
                vec = json.dumps(v.tolist())
                self._mem_q[h] = v
            except Exception:
                pass
        with self._lock, self._conn() as c:
            c.execute("INSERT OR REPLACE INTO answers VALUES (?,?,?,?,?)",
                      (h, question, json.dumps(payload), vec, int(time.time())))

    def stats(self):
        with self._conn() as c:
            n = c.execute("SELECT COUNT(*) FROM answers").fetchone()[0]
        return {"entries": int(n), "semantic_threshold": self.threshold}

    def clear(self):
        self._mem_q.clear()
        with self._lock, self._conn() as c:
            c.execute("DELETE FROM answers")
