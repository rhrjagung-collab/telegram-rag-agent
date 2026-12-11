HOW TO ADD KNOWLEDGE TO THIS AI AGENT
=====================================

Put your own documents in this folder. Supported file types:
  .txt, .md, .markdown, .text, .csv, .json

Sub-folders are fine. Plain UTF-8 text works best. For PDF files, copy the text
into a .txt or .md file first (or add pypdf and extend rag.py if you want PDFs).

The bot reads these files at startup and retrieves the most relevant chunks for
every question using local BM25 search. Nothing is uploaded anywhere, and no
paid vector database or embedding API is needed.

After adding or changing files, restart the bot or send /reload in Telegram.

The file "example-notes.md" is a sample so retrieval works out of the box.
Delete it once you have added your own knowledge.
