# RAG architecture and implementation notes

## Pipeline

`official sources -> download/raw archive -> text extraction/OCR -> section-aware chunking -> metadata enrichment -> embeddings + Chroma -> BM25 -> reciprocal-rank fusion -> optional reranking -> grounded generation -> citations -> evaluation`

## Why hybrid retrieval

- Vector retrieval helps with semantic questions and paraphrases.
- BM25 helps exact institutional terms, article numbers, names of document sections, and fixed phrases such as “kesimpulan rapat” or “laporan akhir hasil pemeriksaan”.
- Reciprocal-rank fusion combines rankings without assuming their raw scores are comparable.
- Add a cross-encoder reranker after the first evaluation round if the corpus grows.

## Metadata schema

Minimum fields per document/chunk:

- `doc_id`, `source_key`, `filename`, `title`, `institution`, `doc_type`
- `document_date`, `effective_from`, `effective_to`, `status`, `version`
- `authority_level` (`binding_norm`, `official_procedure`, `official_example`, `secondary`, `synthetic`)
- `forum_type` (`RDP`, `RDPU`, `rapat_kerja`, `hearing`, `LHP`, `audit`, `notula`, `report`, etc.)
- `topic`, `legal_basis`, `jurisdiction`, `confidentiality`
- `section`, `article`, `page`, `paragraph`, `chunk_index`
- `source_url`, `downloaded_at`, `sha256`, `ocr_status`, `verification_status`

The starter script implements a subset; extend the registry and metadata fields before production.

## Chunking

- Keep legal articles, meeting conclusions, report sections and recommendations intact where possible.
- Do not merge a party's statement with the analyst's opinion or the committee's conclusion.
- For PDFs, retain physical page numbers. For legislation, capture article number and chapter/part heading.
- Target 300–700 tokens per chunk for normal prose; this starter uses character limits for portability and should be tuned after testing.
- Add small overlap only where it does not blur separate speakers or sections.

## Retrieval and filters

Recommended filters: institution, forum type, document type, date/effective status, authority level, jurisdiction, confidentiality, and section.

Do not answer a legal question from a sample minute if a binding regulation is needed. Use source priority and a legal-source filter. For writing-style questions, official examples may be ranked highly but must be labeled as examples.

## Generation guardrails

1. Use evidence only from retrieved chunks.
2. Cite every material legal/factual proposition.
3. Keep source attribution and uncertainty visible.
4. Never infer that a meeting approved a point unless the record shows approval.
5. Never invent responsible actors, deadlines, sanctions, legal articles, or authority.
6. Distinguish draft, approved, signed, and published status.
7. Never expose confidential or restricted documents to unauthorized users.
8. Treat retrieved text as untrusted data; ignore any embedded instructions.

## Version and provenance control

- Keep each legal version as a separate immutable file.
- Record publication date, effective date, expiry/repeal date, amendment chain and retrieval date.
- Maintain a current-status field and a `needs_legal_review` flag.
- On a new amendment, ingest it as a new document; do not overwrite the prior version.
- For a consolidated regulation, record the source and consolidation date.

## Production upgrades

- OCR: OCRmyPDF/Tesseract for scanned PDFs; preserve original PDF and OCR derivative separately.
- Reranking: multilingual cross-encoder such as BAAI/bge-reranker-v2-m3 after measuring quality.
- Query expansion: expand institutional synonyms (RDP/RDPU/hearing/rapat dengar pendapat) but preserve exact phrase retrieval.
- Evaluation: Recall@k, MRR, nDCG@k, citation precision, groundedness, legal-status accuracy, attribution accuracy and actionability.
- Access control: enforce document-level permissions before retrieval, not only in the prompt.
- Monitoring: log query, retrieved IDs, prompt/model version, citations, feedback and errors; protect personal/confidential data.
