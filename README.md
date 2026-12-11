# Telegram RAG AI Agent

A personal AI agent you talk to from Telegram. Powered by TokenHarbour's free
`mimo-v2.6-flash:free` model and a local, dependency-free RAG knowledge base.
No vector database, no paid hosting, no extra apps.

## How it works

```
Telegram → bot.py → rag.py (local BM25 search over knowledge/) → TokenHarbour → Telegram
```

- `bot.py` — Telegram handlers, conversation memory, commands, webhook/polling.
- `rag.py` — loads `.txt` / `.md` / `.csv` / `.json` files from `knowledge/`,
  chunks them and scores them with BM25. No external service required.
- `knowledge/` — your documents. Drop files in, restart or send `/reload`.
- `.env` — your secrets (already filled in, git-ignored).

## Quick start (local)

```powershell
cd "C:\Users\user\Documents\AI AGENT TELEGRAM\telegram-rag-agent"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python bot.py
```

Then message `@ARRA_AGENT_BOT` on Telegram. In local mode the bot uses polling,
so it works without a public URL or hosting.

## Commands

| Command | What it does |
|---|---|
| `/start` | Welcome + reset conversation |
| `/new` | Clear conversation history |
| `/status` | Show model, provider, knowledge file/chunk counts, uptime |
| `/reload` | Re-read the knowledge folder (owner only) |
| `/help` | List commands |

## Privacy

`ALLOWED_USER_IDS` is currently empty, so **anyone who finds the bot can use it**.
Message `@userinfobot` on Telegram to get your numeric ID, then set it in `.env`:

```
ALLOWED_USER_IDS=123456789
```

Restart the bot after changing it. The first ID in the list is the owner and may
use `/reload`.

## Your knowledge base

1. Delete `knowledge/example-notes.md`.
2. Copy your own `.txt`, `.md`, `.markdown`, `.text`, `.csv` or `.json` files into
   `knowledge/` (subfolders are fine).
3. Restart the bot or send `/reload`.

For PDFs, copy the text into a `.txt`/`.md` file first, or add `pypdf` and extend
`rag.py` if you want direct PDF reading.

## Free hosting (Render)

See `DEPLOYMENT.md`. Summary: push this folder to GitHub (`.env` is ignored),
create a free Render Web Service, add the same environment variables in Render's
dashboard, and Render's `RENDER_EXTERNAL_URL` automatically switches the bot to
webhook mode. The free tier sleeps after ~15 min idle, so the first message after
a pause can take 30–90 seconds.

## Verify your API key

```powershell
python test_agent.py
```

This checks the TokenHarbour key, the model, and a RAG retrieval without sending
anything to Telegram.
