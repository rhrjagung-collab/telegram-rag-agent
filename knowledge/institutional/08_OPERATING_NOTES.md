# Operating notes and limitations

- The script is a starter implementation. It is designed for a local small-to-medium corpus, not a high-concurrency multi-tenant service.
- The first embedding model download may be large and requires internet access.
- PDF extraction uses PyMuPDF text extraction; scanned PDFs need OCR.
- Chroma's persistent local store is not a substitute for encrypted storage, backups, retention controls, or access control.
- The default retrieval pipeline performs vector search plus BM25 and reciprocal-rank fusion. It does not yet include a neural reranker.
- Citation markers are generated from retrieved chunk metadata. They are not legal citations unless the underlying document, page and legal article are checked.
- Before production, add role-based access control, source hashes, document-level audit logs, version-aware filtering, and a reviewer approval step.
