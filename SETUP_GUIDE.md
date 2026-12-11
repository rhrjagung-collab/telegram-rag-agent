# Setup Guide – Build Your Telegram RAG Agent

## Prerequisites
- Telegram account
- Your AI API key
- Python 3.10+ (for local testing)
- GitHub account
- Free Render account (render.com)
- Your RAG knowledge ready (documents, vector DB, or retrieval function)

## Step 1: Create the Telegram Bot
1. Open Telegram → search `@BotFather` → `/newbot`.
2. Choose name and username ending in `bot`.
3. Copy the token.
4. (Optional) `/setprivacy` → Disable if you want it in groups later.
5. Note your own user ID: message `@userinfobot`.

## Step 2: Prepare the Project
1. Extract this zip.
2. Copy `.env.example` to `.env`.
3. Fill in:
   - `TELEGRAM_TOKEN=...`
   - `AI_API_KEY=...`
   - `AI_BASE_URL=...` (if not standard OpenAI)
   - `AI_MODEL=...`
   - `ALLOWED_USER_IDS=your_telegram_id` (comma-separated if multiple)

## Step 3: Implement Your RAG
Open `rag.py` and implement `retrieve_context(query: str) -> str`.

**Example stubs are included**. Replace the placeholder with your real retrieval:
- Query your vector database
- Return the top-k relevant chunks as a single string
- Include source titles if you want citations

## Step 4: Install & Test Locally
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python bot.py
```
Message your bot. It should reply (using polling locally).

## Step 5: Deploy to Render (Free)
See `DEPLOYMENT.md` for exact steps.

After deploy:
- First message after idle may take ~1 minute (cold start).
- Subsequent messages are fast.

## Step 6: Customize
- Edit the `SYSTEM_PROMPT` in `bot.py` to match your agent’s personality and instructions.
- Adjust history length, rate limits, or add more commands.
- Update RAG knowledge anytime and redeploy (or hot-reload if you add that later).

## Troubleshooting
- Bot not responding: check Render logs and webhook status (`https://api.telegram.org/bot<TOKEN>/getWebhookInfo`).
- No RAG context: verify `retrieve_context` returns text.
- API errors: check key, base URL, and model name.
- Cold starts: normal on free tier; send a message and wait.
