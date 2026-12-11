# Deployment Guide - Vercel Free (Hobby)

## Live deployment (already done)

- App: `https://telegram-rag-agent-vercel.vercel.app/`
- Health check returns: `{"status":"ok","chunks":2,"files":2,"model":"mimo-v2.6-flash:free"}`
- Telegram webhook registered on `@ARRA_AGENT_BOT` and verified with `getWebhookInfo`.
- Vercel project: `rhrj/telegram-rag-agent-vercel` (Hobby / free, no card required).
- Vercel deploys from its own clone:
  `https://github.com/rhrjagung-collab/telegram-rag-agent-vercel` (private).
  Push knowledge changes there to update the live bot; the public repo below is
  the source template.

Source template repo:
`https://github.com/rhrjagung-collab/telegram-rag-agent` (public, no secrets in it).

`app.py` is a Flask app that Vercel runs as a serverless function. Vercel's Hobby
plan is free for personal use and does **not** require a credit card.

## 1. Import the repo into Vercel

1. Sign in at [vercel.com](https://vercel.com) (GitHub sign-in usually works).
2. **Add New → Project** → import `rhrjagung-collab/telegram-rag-agent`.
3. Framework preset: **Other** (Vercel detects `app.py` + Flask).
4. Add environment variables:
   - `TELEGRAM_TOKEN` — from `@BotFather`
   - `AI_API_KEY` — your TokenHarbour key (`thk_live_...`)
   - `AI_BASE_URL` — `https://tokenharbor.ai/v1`
   - `AI_MODEL` — `mimo-v2.6-flash:free`
   - `ALLOWED_USER_IDS` — your Telegram numeric ID (blank = anyone)
5. Click **Deploy**.

## 2. Register the Telegram webhook

After deploy, Vercel gives you a URL like `https://telegram-rag-agent.vercel.app`.
Set the webhook (the token path is the secret):

```powershell
$url = "https://<your-project>.vercel.app/<TELEGRAM_TOKEN>"
Invoke-RestMethod "https://api.telegram.org/bot<TELEGRAM_TOKEN>/setWebhook?url=$url"
```

Verify with:

```powershell
Invoke-RestMethod "https://api.telegram.org/bot<TELEGRAM_TOKEN>/getWebhookInfo"
```

## 3. Verify

- Open `https://<your-project>.vercel.app/` — should return JSON with
  `status: ok`, model and knowledge chunk count.
- Message `@ARRA_AGENT_BOT` on Telegram with `/start`, then a question.
- Check **Deployments → Functions → Logs** in Vercel for errors.

## Updating knowledge

Add/replace files in `knowledge/` and push to GitHub (or edit via GitHub UI).
Vercel auto-redeploys. You can also send `/reload` to the running local bot.

## Alternative: local polling

`bot.py` runs as a normal long-running process using polling:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python bot.py
```

It reads `.env` (which is git-ignored). No webhook or hosting needed while your
computer is on.

## Notes

- Serverless functions are stateless. Conversation memory is best-effort and
  lasts only while the function instance stays warm; RAG context is retrieved
  fresh for every message.
- `vercel.json` sets a 60-second max duration for the function.
- Never commit `.env` — it contains both secrets.
