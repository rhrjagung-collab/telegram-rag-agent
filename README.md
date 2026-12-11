# Telegram RAG AI Agent (institutional writing)

Personal AI agent on Telegram, powered by TokenHarbour's free
`mimo-v2.6-flash:free` model. It answers from an Indonesian institutional
knowledge base and can turn an uploaded document into a revised `.docx`.

## What changed

The RAG layer is now based on `indonesia_institutional_rag`:

- section/heading-aware chunking (BAB, Pasal, "#", roman headings)
- BM25 ranking with `[S#]` source labels, institution/status/URL metadata
- curated corpus + style guide + templates copied to `knowledge/institutional/`
- formal Indonesian drafting prompt (EYD V, attribution, no invented facts)

Heavy ChromaDB + E5 embeddings are **not** used on Vercel (they need a runtime
model download and persistent DB). The full hybrid pipeline stays in the
original package folder for local research.

## Commands

| Command | What it does |
|---|---|
| `/start` | Welcome + reset conversation |
| `/new` | Clear conversation history |
| `/status` | Model and knowledge-base status |
| `/reload` | Re-read knowledge files (owner only) |
| `/upload` | Instructions for uploading a file |
| `/help` | List commands |

## Upload → generate a revised file

1. Send `/upload`.
2. Send a **document** (PDF, DOCX, TXT, MD, HTML) with a caption describing the
   requested output, for example:
   - `Perbaiki menjadi notulen rapat formal (MoM)`
   - `Buat kesimpulan rapat yang netral dan berbasis bukti`
   - `Tulis ulang sebagai executive summary`
3. The bot extracts the text, retrieves institutional style/authority evidence,
   drafts the revision, sends the text preview and a `.docx` file.

Without a caption it produces a formal meeting summary. The output is a draft:
verify names, dates, legal bases, deadlines and authority before official use.

Files are processed in memory only; nothing is stored on the server.

## Live deployment

- App: `https://telegram-rag-agent-vercel.vercel.app/`
- Bot: `@ARRA_AGENT_BOT` (webhook registered)
- Source template: `https://github.com/rhrjagung-collab/telegram-rag-agent`
- Vercel deploys from: `https://github.com/rhrjagung-collab/telegram-rag-agent-vercel`

## Knowledge base

Add `.txt`, `.md`, `.markdown`, `.text`, `.csv`, `.json` files to `knowledge/`.
Leading `**Key:** value` lines are read as metadata (e.g. `**URL:**`,
`**Status:**`, `**Lembaga:**`). Then `/reload` locally or redeploy on Vercel.

For PDFs/DOCX as *knowledge*, convert to UTF-8 text/MD first. Uploaded PDFs/DOCX
are supported directly by the document-generation flow.

## Local use and tests

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python test_agent.py          # RAG + API smoke test
python bot.py                 # local polling bot (uses .env)
```

## Privacy

`ALLOWED_USER_IDS` empty = anyone can use the bot. Set your Telegram ID from
`@userinfobot` in Vercel env vars (or `.env`) to restrict access.
