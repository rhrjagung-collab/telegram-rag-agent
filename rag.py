"""
Local, dependency-free RAG retrieval layer.

Add your knowledge files (plain text, Markdown, CSV, JSON) to the folder set by
RAG_DATA_DIR (default: ./knowledge). Files are loaded once, split into chunks,
and scored with BM25 against each incoming question. No paid vector database or
embedding API is required, so this stays $0 on free infrastructure.

To use a different retrieval system (FAISS, Chroma, Pinecone, an API, ...),
replace `retrieve_context` only. The rest of the bot does not need to change.
"""

from __future__ import annotations

import json
import math
import os
import re
from pathlib import Path
from typing import Dict, List, Tuple

DATA_DIR = Path(os.environ.get("RAG_DATA_DIR", "knowledge"))
CHUNK_SIZE = 900          # characters per chunk
CHUNK_OVERLAP = 150       # characters of overlap between chunks
MAX_CHUNKS = 5000         # safety cap
SUPPORTED_SUFFIXES = {".txt", ".md", ".markdown", ".text", ".csv", ".json"}

_WORD_RE = re.compile(r"\w+", re.UNICODE)

# Index state (built once, refreshed via reload_index())
_chunks: List[Dict] = []
_df: Dict[str, int] = {}
_avg_chunk_len: float = 1.0
_loaded = False


def _tokenize(text: str) -> List[str]:
    return [w.lower() for w in _WORD_RE.findall(text)]


def _read_documents() -> List[Tuple[str, str]]:
    """Return (relative_path, text) for every supported file in DATA_DIR."""
    docs: List[Tuple[str, str]] = []
    if not DATA_DIR.exists():
        return docs
    for path in sorted(DATA_DIR.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED_SUFFIXES:
            continue
        if path.name.startswith("."):
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore").strip()
        except OSError:
            continue
        if text:
            docs.append((str(path.relative_to(DATA_DIR)), text))
    return docs


def _chunk_text(text: str, source: str) -> List[Dict]:
    """Split one document into overlapping chunks with source labels."""
    chunks: List[Dict] = []
    start = 0
    step = max(1, CHUNK_SIZE - CHUNK_OVERLAP)
    while start < len(text):
        piece = text[start : start + CHUNK_SIZE].strip()
        if piece:
            chunks.append(
                {
                    "text": piece,
                    "source": source,
                    "index": len(chunks) + 1,
                    "tokens": _tokenize(piece),
                }
            )
        if start + CHUNK_SIZE >= len(text):
            break
        start += step
    return chunks


def reload_index() -> int:
    """(Re)build the in-memory index. Returns the number of chunks loaded."""
    global _chunks, _df, _avg_chunk_len, _loaded
    _chunks = []
    _df = {}
    for source, text in _read_documents():
        _chunks.extend(_chunk_text(text, source))
        if len(_chunks) >= MAX_CHUNKS:
            break

    total_len = 0
    for chunk in _chunks:
        tokens = chunk["tokens"]
        total_len += len(tokens)
        for term in set(tokens):
            _df[term] = _df.get(term, 0) + 1

    _avg_chunk_len = max(1.0, total_len / max(1, len(_chunks)))
    _loaded = True
    return len(_chunks)


def _ensure_index() -> None:
    if not _loaded:
        reload_index()


def _score(query_tokens: List[str], chunk: Dict) -> float:
    """Okapi BM25 score for one chunk."""
    k1, b = 1.5, 0.75
    n = max(1, len(_chunks))
    dl = max(1, len(chunk["tokens"]))
    counts: Dict[str, int] = {}
    for term in chunk["tokens"]:
        counts[term] = counts.get(term, 0) + 1
    score = 0.0
    for term in query_tokens:
        tf = counts.get(term, 0)
        if not tf:
            continue
        df = _df.get(term, 0)
        idf = math.log(1.0 + (n - df + 0.5) / (df + 0.5))
        denom = tf + k1 * (1 - b + b * dl / _avg_chunk_len)
        score += idf * (tf * (k1 + 1)) / denom
    return score


def retrieve_context(query: str, top_k: int = 4) -> str:
    """
    Retrieve the most relevant knowledge-base chunks for `query`.

    Returns a formatted string with source labels, or "" when the knowledge
    base is empty / nothing relevant was found.
    """
    _ensure_index()
    if not _chunks:
        return ""

    query_tokens = _tokenize(query)
    if not query_tokens:
        return ""

    ranked: List[Tuple[float, Dict]] = []
    for chunk in _chunks:
        s = _score(query_tokens, chunk)
        if s > 0:
            ranked.append((s, chunk))
    ranked.sort(key=lambda pair: pair[0], reverse=True)

    best = ranked[:top_k]
    if not best:
        return ""

    parts = []
    for rank, (score, chunk) in enumerate(best, 1):
        parts.append(
            f"[{rank}] Source: {chunk['source']} (relevance {score:.2f})\n{chunk['text']}"
        )
    return "\n\n---\n\n".join(parts)


def format_context(chunks: List[str]) -> str:
    """Helper to turn a list of chunks into a single context string."""
    if not chunks:
        return ""
    return "\n\n---\n\n".join(chunks)


def stats() -> Dict[str, int]:
    """Small status helper used by the bot's /status command."""
    _ensure_index()
    return {"files": len({c["source"] for c in _chunks}), "chunks": len(_chunks)}
