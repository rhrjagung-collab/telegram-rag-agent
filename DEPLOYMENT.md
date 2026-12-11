# Deployment Guide – Render Free Tier

The code is already on GitHub at:
`https://github.com/raharjoo91/telegram-rag-agent` (private repo).

Render is used because the free web service supports webhooks, so the bot wakes
up when a message arrives. No credit card is required for the free plan.

## Option A: One-click Blueprint (recommended)

1. Sign in to [Render](https://dashboard.render.com) with GitHub.
2. Open **New → Blueprint** and select the `raharjoo91/telegram-rag-agent` repo.
3. Render reads `render.yaml` and creates the service automatically.
4. Fill in the secret values when prompted:
   - `TELEGRAM_TOKEN` — from `@BotFather`
   - `AI_API_KEY` — your TokenHarbour key (`thk_live_...`)
   - `ALLOWED_USER_IDS` — your Telegram numeric ID (or leave blank for everyone)
5. Click **Apply**.

## Option B: Manual Web Service

1. Render → **New → Web Service** → connect `raharjoo91/telegram-rag-agent`.
2. Settings:
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python bot.py`
   - **Instance Type**: Free
   - **Region**: Singapore (closest to Indonesia)
3. Environment variables:
   - `TELEGRAM_TOKEN` — your bot token
   - `AI_API_KEY` — your TokenHarbour key
   - `AI_BASE_URL` — `https://tokenharbor.ai/v1`
   - `AI_MODEL` — `mimo-v2.6-flash:free`
   - `ALLOWED_USER_IDS` — your Telegram ID (blank = public)
   - `RAG_DATA_DIR` — `knowledge`

## Webhook

No code change is needed. `bot.py` detects Render's `RENDER_EXTERNAL_URL` and
registers the webhook automatically using the bot token as the URL path.

## Verify

- Send `/start` to `@ARRA_AGENT_BOT` in Telegram.
- Check `https://api.telegram.org/bot<TOKEN>/getWebhookInfo` for webhook status.
- Check Render logs for errors.

## Notes

- Free instances sleep after ~15 minutes idle; the first message after sleep can
  take 30–90 seconds to wake the service.
- `/status` shows the active model, knowledge file count and chunk count.
- `/reload` re-reads the knowledge folder (owner only when an allowlist is set).
- Never put `.env` in the repo: it is git-ignored and contains both secrets.
