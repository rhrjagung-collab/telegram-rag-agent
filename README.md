# Telegram RAG AI Agent

A personal AI agent you talk to from Telegram. Powered by TokenHarbour's free
`mimo-v2.6-flash:free` model and a local, dependency-free RAG knowledge base.
Free to host on Vercel's Hobby tier (no credit card required).

## Deployed setup (Vercel - recommended)

`app.py` is a Flask webhook app for Vercel. The bot token in the webhook URL acts
as the secret:

```
https://<your-project>.vercel.app/<TELEGRAM_TOKEN>
```

Set these Vercel environment variables (see `DEPLOYMENT.md`):

- `TELEGRAM_TOKEN`
- `AI_API_KEY` (TokenHarbour `thk_live_...`)
- `AI_BASE_URL` = `https://tokenharbor.ai/v1`
- `AI_MODEL` = `mimo-v2.6-flash:free`
- `ALLOWED_USER_IDS` (optional; your Telegram numeric ID)

Then register the webhook once:

```powershell
Invoke-RestMethod "https://api.telegram.org/bot<TOKEN>/setWebhook?url=https://<your-project>.vercel.app/<TOKEN>"
```

## How it works

```
Telegram -> Vercel webhook (app.py) -> rag.py (local BM25 over knowledge/) -> TokenHarbour -> Telegram
```

- `app.py` — serverless webhook, commands, best-effort short memory.
- `bot.py` — alternative long-running polling bot for local use / Render.
- `rag.py` — loads `.txt`, `.md`, `.markdown`, `.text`, `.csv`, `.json` from
  `knowledge/`, chunks them and uses local BM25. No vector DB or embedding API.
- `knowledge/` — your documents.

## Commands

| Command | What it does |
|---|---|
| `/start` | Welcome + reset conversation |
| `/new` | Clear conversation history |
| `/status` | Model and knowledge-base status |
| `/reload` | Re-read knowledge files (owner only) |
| `/help` | List commands |

## Privacy

If `ALLOWED_USER_IDS` is empty, anyone who finds the bot can use it. Get your ID
from `@userinfobot` on Telegram and set `ALLOWED_USER_IDS=123456789` in Vercel
(or in `.env` for local use). The first ID is the owner and may use `/reload`.

## Your knowledge base

1. Delete `knowledge/example-notes.md`.
2. Put your own `.txt`, `.md`, `.markdown`, `.text`, `.csv` or `.json` files in
   `knowledge/` (subfolders are fine, UTF-8 text works best).
3. Redeploy (Vercel) or send `/reload` (local bot).

For PDFs, copy the text into a `.txt`/`.md` file first.

## Local testing

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python test_agent.py        # RAG + API smoke test, no Telegram traffic
python bot.py               # local polling bot (uses .env)
```

## Notes

- Vercel Hobby functions have a max duration; `vercel.json` sets 60s.
- Serverless memory is best-effort (survives while the instance is warm).
  Answers are still grounded in RAG context on every message.
- `.env` is git-ignored and never deployed; set secrets in Vercel's dashboard.
