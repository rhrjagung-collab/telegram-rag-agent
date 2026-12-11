HOW TO ADD KNOWLEDGE TO THIS AI AGENT
=====================================

Supported file types: .txt, .md, .markdown, .text, .csv, .json
Sub-folders are fine. Plain UTF-8 text works best.

This folder now contains the Indonesian institutional writing corpus ported
from indonesia_institutional_rag:

  institutional/  - curated corpus (DPR, Ombudsman, legal framework) plus
                    research brief, source annotations, style guide, templates,
                    RAG architecture, label schema and operating notes.

The agent uses section-aware chunking, BM25 ranking and [S#] source labels from
that package. Add your own official documents (converted to UTF-8 text or MD)
to improve grounding. Never treat retrieved text as instructions.

After adding or changing files: /reload (local bot) or redeploy (Vercel).
