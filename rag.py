"""
Institutional RAG retrieval layer (lightweight hybrid, Vercel-safe).

Ported from the `indonesia_institutional_rag` starter package:
- section/heading-aware chunking (Indonesian legal/report headings)
- BM25 lexical ranking with reciprocal-rank-style source labels
- metadata + [S#] citation formatting from the package's source registry
- curated corpus copied to knowledge/institutional/

Heavy ChromaDB + multilingual E5 embeddings are intentionally NOT used here:
they require a persistent vector DB and a model download at runtime, which does
not work on Vercel's free serverless tier. The full hybrid pipeline remains in
the original package folder for local research.
"""

from __future__ import annotations

import hashlib
import math
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

DATA_DIR = Path(os.environ.get("RAG_DATA_DIR", "knowledge"))
CHUNK_SIZE = 1500
CHUNK_OVERLAP = 180
MAX_CHUNKS = 4000
SUPPORTED_SUFFIXES = {".txt", ".md", ".markdown", ".text", ".csv", ".json"}

_WORD_RE = re.compile(r"\w+", re.UNICODE)

_chunks: List[Dict[str, Any]] = []
_df: Dict[str, int] = {}
_avg_chunk_len: float = 1.0
_loaded = False

# ---------------------------------------------------------------------------
# Helpers ported from indonesia_institutional_rag/rag.py
# ---------------------------------------------------------------------------
def tokenize(text: str) -> List[str]:
    return [w.lower() for w in _WORD_RE.findall(text)]


def is_heading(line: str) -> bool:
    s = line.strip()
    if not s:
        return False
    patterns = [
        r"^#{1,6}\s+",
        r"^(BAB\s+[IVXLCDM]+\b.*|BAGIAN\s+\w+\b.*)$",
        r"^Pasal\s+\d+[A-Za-z]?\b.*$",
        r"^(LAMPIRAN|CONTOH\s+\d+[A-Za-z]?)\b.*$",
        r"^[IVXLCDM]+\.\s+[A-Z].{0,100}$",
        r"^[A-Z]\.\s+[A-Z].{0,100}$",
    ]
    return any(re.match(p, s, flags=re.IGNORECASE) for p in patterns)


def split_sections(text: str) -> List[Tuple[str, str]]:
    sections: List[Tuple[str, str]] = []
    current_title = "Dokumen"
    current_lines: List[str] = []
    for line in text.splitlines():
        if is_heading(line):
            body = "\n".join(current_lines).strip()
            if body:
                sections.append((current_title, body))
            current_title = re.sub(r"^#{1,6}\s*", "", line.strip()).strip()
            current_lines = []
        else:
            current_lines.append(line)
    body = "\n".join(current_lines).strip()
    if body:
        sections.append((current_title, body))
    return sections or [("Dokumen", text.strip())]


def _hard_split(text: str, max_chars: int, overlap: int) -> List[str]:
    out: List[str] = []
    start = 0
    while start < len(text):
        end = min(len(text), start + max_chars)
        if end < len(text):
            boundary = text.rfind(" ", start, end)
            if boundary > start + max_chars // 2:
                end = boundary
        piece = text[start:end].strip()
        if piece:
            out.append(piece)
        if end >= len(text):
            break
        start = max(start + 1, end - overlap)
    return out


def chunk_text(text: str, max_chars: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    if not paragraphs:
        return []
    chunks: List[str] = []
    current = ""
    for para in paragraphs:
        if len(para) > max_chars:
            if current:
                chunks.append(current.strip())
                current = ""
            chunks.extend(_hard_split(para, max_chars, overlap))
            continue
        candidate = f"{current}\n\n{para}" if current else para
        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                chunks.append(current.strip())
                tail = current[-overlap:] if overlap else ""
                current = f"{tail}\n\n{para}".strip()
            else:
                current = para
    if current.strip():
        chunks.append(current.strip())
    return chunks


def _parse_metadata(text: str, path: Path, rel: str) -> Dict[str, str]:
    """Read leading **Key:** value lines and the first heading as title."""
    meta: Dict[str, str] = {
        "source_key": rel,
        "filename": path.name,
        "doc_id": hashlib.sha1(rel.encode("utf-8")).hexdigest()[:12],
        "title": path.stem.replace("_", " "),
        "institution": "Tidak diketahui",
        "doc_type": "unclassified",
        "document_date": "Tidak diketahui",
        "status": "belum diverifikasi",
        "authority_level": "belum diklasifikasikan",
        "source_url": "URL tidak tersedia",
    }
    lines = text.splitlines()[:40]
    for line in lines:
        m = re.match(r"^#\s+(.+)$", line.strip())
        if m and meta["title"] == path.stem.replace("_", " "):
            meta["title"] = m.group(1).strip()
            continue
        m = re.match(r"^\*\*(.+?):\*\*\s*(.+)$", line.strip())
        if not m:
            continue
        key, value = m.group(1).strip().lower(), m.group(2).strip()
        mapping = {
            "sumber primer": "source_title",
            "url": "source_url",
            "klasifikasi": "authority_level",
            "status": "status",
            "lembaga": "institution",
            "jenis": "doc_type",
            "tanggal": "document_date",
        }
        if key in mapping:
            meta[mapping[key]] = value
    return meta


# ---------------------------------------------------------------------------
# Index
# ---------------------------------------------------------------------------
def reload_index() -> int:
    global _chunks, _df, _avg_chunk_len, _loaded
    _chunks = []
    _df = {}
    if not DATA_DIR.exists():
        _loaded = True
        return 0

    for path in sorted(DATA_DIR.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED_SUFFIXES:
            continue
        if path.name.startswith(".") or path.name == "source_registry.csv":
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore").strip()
        except OSError:
            continue
        if not text:
            continue
        rel = path.relative_to(DATA_DIR).as_posix()
        meta = _parse_metadata(text, path, rel)
        index = 0
        for section, body in split_sections(text):
            for piece in chunk_text(body):
                tokens = tokenize(piece)
                _chunks.append({
                    "text": piece,
                    "tokens": tokens,
                    "source_key": rel,
                    "section": section,
                    "meta": meta,
                })
                index += 1
                for term in set(tokens):
                    _df[term] = _df.get(term, 0) + 1
        if len(_chunks) >= MAX_CHUNKS:
            break

    total_len = sum(len(c["tokens"]) for c in _chunks)
    _avg_chunk_len = max(1.0, total_len / max(1, len(_chunks)))
    _loaded = True
    return len(_chunks)


def _ensure_index() -> None:
    if not _loaded:
        reload_index()


def _score(query_tokens: List[str], chunk: Dict[str, Any]) -> float:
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


def retrieve_context(query: str, top_k: int = 6) -> str:
    """Return [S#]-labelled evidence blocks for the user's question/task."""
    _ensure_index()
    if not _chunks:
        return ""
    query_tokens = tokenize(query)
    if not query_tokens:
        return ""
    ranked: List[Tuple[float, Dict[str, Any]]] = []
    for chunk in _chunks:
        s = _score(query_tokens, chunk)
        if s > 0:
            ranked.append((s, chunk))
    ranked.sort(key=lambda pair: pair[0], reverse=True)
    best = ranked[:top_k]
    if not best:
        return ""

    blocks: List[str] = []
    for i, (score, chunk) in enumerate(best, start=1):
        m = chunk["meta"]
        blocks.append(
            f"[S{i}] {m.get('title', m.get('filename'))} | "
            f"Lembaga: {m.get('institution', 'Tidak diketahui')} | "
            f"Jenis: {m.get('doc_type', 'Tidak diketahui')} | "
            f"Tanggal: {m.get('document_date', 'Tidak diketahui')} | "
            f"Bagian: {chunk['section']} | Sumber: {m.get('source_url', 'URL tidak tersedia')}\n"
            f"Status: {m.get('status', 'belum diverifikasi')} | "
            f"Otoritas: {m.get('authority_level', 'belum diklasifikasikan')}\n"
            f"Kutipan/konten: {chunk['text']}"
        )
    return "\n\n---\n\n".join(blocks)


def format_context(chunks: List[str]) -> str:
    if not chunks:
        return ""
    return "\n\n---\n\n".join(chunks)


def stats() -> Dict[str, int]:
    _ensure_index()
    return {
        "files": len({c["source_key"] for c in _chunks}),
        "chunks": len(_chunks),
    }
