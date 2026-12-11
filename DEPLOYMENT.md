# Deployment Guide – Render Free Tier

## Why Render Free
- 750 hours/month free
- 512 MB RAM
- No credit card required
- Webhook support (wakes on message)
- Automatic HTTPS URL

## Steps

1. **Push code to GitHub**
   - Create a new repository.
   - Upload all files from this package (except `.env`).
   - Make sure `requirements.txt` and `bot.py` are in the root.

2. **Create Render Web Service**
   - Go to [render.com](https://render.com) → New → Web Service.
   - Connect your GitHub repo.
   - Settings:
     - **Name**: telegram-rag-agent (or any)
     - **Region**: closest to you
     - **Branch**: main
     - **Runtime**: Python 3
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `python bot.py`
     - **Instance Type**: Free

3. **Environment Variables** (in Render dashboard → Environment)
   Add all variables from your `.env`:
   - `TELEGRAM_TOKEN`
   - `AI_API_KEY`
   - `AI_BASE_URL` (optional)
   - `AI_MODEL`
   - `ALLOWED_USER_IDS`
   - `SYSTEM_PROMPT` (optional override)

4. **Switch to Webhook Mode**
   The included `bot.py` already detects Render and uses webhook when `RENDER_EXTERNAL_URL` is present.
   No code change needed.

5. **Deploy**
   - Click Deploy.
   - Wait for the build to succeed.
   - Render will give you a URL like `https://telegram-rag-agent.onrender.com`.

6. **Verify**
   - Open your bot in Telegram and send `/start`.
   - Check Render logs for any errors.
   - If webhook issues: visit  
     `https://api.telegram.org/bot<YOUR_TOKEN>/getWebhookInfo`

## Notes
- Free tier sleeps after 15 minutes of no traffic. First message wakes it (≈ 30–90 seconds).
- 750 hours is enough for one always-available personal bot.
- For zero cold starts later, upgrade to a paid instance (~$7/month) or move to a always-on VPS.

## Alternative Hosts
- **Railway**: good free trial / credits, supports always-on polling.
- **Oracle Cloud Always Free**: full VM (credit card required).
- **Cloudflare Workers**: possible with adaptation, better for simple cases.
