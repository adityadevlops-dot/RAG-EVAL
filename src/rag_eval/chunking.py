"""Document chunking: heading-aware splitting with overlap.

Chunks remember their source document and heading path so every answer
can carry precise citations back to the original text.
"""
from __future__ import annotations

import re
import hashlib
from dataclasses import dataclass, field


@dataclass
class Chunk:
    chunk_id: str
    text: str
    doc_id: str
    heading: str = ""
    chunk_index: int = 0
    metadata: dict = field(default_factory=dict)

    def citation(self) -> str:
        head = f" § {self.heading}" if self.heading else ""
        return f"{self.doc_id}#{self.chunk_index}{head}"


def _split_paragraphs(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


def _wrap_words(text: str, size: int, overlap: int) -> list[str]:
    words = text.split()
    if not words:
        return []
    step = max(1, size - overlap)
    out = []
    for i in range(0, len(words), step):
        out.append(" ".join(words[i:i + size]))
        if i + size >= len(words):
            break
    return out


def chunk_document(text: str, doc_id: str, chunk_size: int = 220,
                   overlap: int = 40) -> list[Chunk]:
    """Split markdown/text into chunks, tracking the current heading."""
    chunks: list[Chunk] = []
    heading = ""
    for line in text.splitlines():
        m = re.match(r"^#{1,6}\s+(.*)$", line)
        if m:
            heading = m.group(1).strip()
    sections: list[tuple[str, str]] = []
    current_head, buf = "", []
    for para in _split_paragraphs(text):
        m = re.match(r"^#{1,6}\s+(.*)$", para)
        if m and len(para) < 120:
            if buf:
                sections.append((current_head, "\n\n".join(buf)))
                buf = []
            current_head = m.group(1).strip()
        else:
            buf.append(para)
    if buf:
        sections.append((current_head, "\n\n".join(buf)))
    if not sections and text.strip():
        sections = [("", text)]

    idx = 0
    for head, body in sections:
        for piece in _wrap_words(body, chunk_size, overlap):
            piece = piece.strip()
            if len(piece) < 20:
                continue
            cid = hashlib.md5(f"{doc_id}:{idx}:{piece[:64]}".encode()).hexdigest()[:12]
            chunks.append(Chunk(cid, piece, doc_id, head, idx))
            idx += 1
    return chunks


def chunk_corpus(docs: dict[str, str], chunk_size: int = 220,
                 overlap: int = 40) -> list[Chunk]:
    out: list[Chunk] = []
    for doc_id, text in docs.items():
        out.extend(chunk_document(text, doc_id, chunk_size, overlap))
    return out
