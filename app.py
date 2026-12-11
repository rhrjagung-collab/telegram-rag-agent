"""
Vercel serverless version of the Telegram RAG agent.

Deploy on Vercel's free Hobby tier. Set the webhook to:
    https://<your-project>.vercel.app/<TELEGRAM_TOKEN>

The Telegram token in the URL doubles as the webhook secret.
Reuses the same local RAG layer (rag.py + knowledge/) as the polling bot.
"""

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from datetime import date

from dotenv import load_dotenv
from flask import Flask, jsonify, request

import rag
from rag import retrieve_context

load_dotenv()

app = Flask(__name__)

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
AI_API_KEY = os.environ.get("AI_API_KEY", "")
AI_BASE_URL = os.environ.get("AI_BASE_URL", "https://tokenharbor.ai/v1").rstrip("/")
AI_MODEL = os.environ.get("AI_MODEL", "mimo-v2.6-flash:free")
ALLOWED_USER_IDS = [
    int(uid.strip()) for uid in os.environ.get("ALLOWED_USER_IDS", "").split(",") if uid.strip()
]
DAILY_LIMIT = 100
MAX_HISTORY = 10

SYSTEM_PROMPT = os.environ.get(
    "SYSTEM_PROMPT",
    """You are a helpful personal AI assistant.
Answer the user's question using the "Context from knowledge base" section when it is relevant.
If the context does not contain the answer, say so briefly, then answer from general knowledge only if appropriate.
Cite sources from the context when you use them. Be concise and accurate.
Reply in the same language the user wrote in.""",
)

# Best-effort conversation memory: survives while the serverless instance stays warm.
# It is intentionally not persistent; RAG context keeps answers grounded.
_HISTORY: dict[int, list[dict]] = {}
_COUNTS: dict[tuple[int, str], int] = {}

try:
    rag.reload_index()
except Exception:
    pass


# ---------------------------------------------------------------------------
# HTTP helpers (standard library only)
# ---------------------------------------------------------------------------
def _post_json(url: str, payload: dict, headers: dict | None = None, timeout: int = 50) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json", **(headers or {})},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def send_message(chat_id: int, text: str) -> None:
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    for chunk in [text[i : i + 4000] for i in range(0, len(text), 4000)]:
        _post_json(url, {"chat_id": chat_id, "text": chunk})


def call_ai(messages: list[dict]) -> str:
    result = _post_json(
        f"{AI_BASE_URL}/chat/completions",
        {
            "model": AI_MODEL,
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": 1800,
        },
        headers={"Authorization": f"Bearer {AI_API_KEY}"},
    )
    return result["choices"][0]["message"].get("content") or "No response generated."


def is_allowed(user_id: int) -> bool:
    return not ALLOWED_USER_IDS or user_id in ALLOWED_USER_IDS


def is_owner(user_id: int) -> bool:
    return not ALLOWED_USER_IDS or user_id == ALLOWED_USER_IDS[0]


def check_limit(user_id: int) -> bool:
    key = (user_id, str(date.today()))
    count = _COUNTS.get(key, 0)
    if count >= DAILY_LIMIT:
        return False
    _COUNTS[key] = count + 1
    return True


def answer(chat_id: int, text: str) -> str:
    context = retrieve_context(text)
    system = SYSTEM_PROMPT
    if context:
        system += f"\n\n### Context from knowledge base:\n{context}"
    history = _HISTORY.get(chat_id, [])
    messages = [{"role": "system", "content": system}] + history + [{"role": "user", "content": text}]
    reply = call_ai(messages)
    history.extend([{"role": "user", "content": text}, {"role": "assistant", "content": reply}])
    _HISTORY[chat_id] = history[-MAX_HISTORY:]
    return reply


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.get("/")
def health():
    info = rag.stats()
    return jsonify(
        {"status": "ok", "model": AI_MODEL, "files": info["files"], "chunks": info["chunks"]}
    )


@app.post("/<path:secret>")
def webhook(secret: str):
    if not TELEGRAM_TOKEN or secret != TELEGRAM_TOKEN:
        return jsonify({"ok": False, "error": "unauthorized"}), 403

    update = request.get_json(silent=True) or {}
    message = update.get("message") or update.get("edited_message")
    if not message:
        return jsonify({"ok": True})

    chat_id = message["chat"]["id"]
    user_id = message.get("from", {}).get("id", chat_id)
    text = (message.get("text") or "").strip()

    if not is_allowed(user_id):
        send_message(chat_id, "You are not authorized to use this bot.")
        return jsonify({"ok": True})

    if not text:
        return jsonify({"ok": True})

    if text.startswith("/"):
        cmd = text.split()[0].split("@")[0].lower()
        if cmd == "/start":
            _HISTORY.pop(chat_id, None)
            send_message(
                chat_id,
                "Hello! I am your RAG-powered AI agent.\n"
                "Ask me anything about your knowledge base.\n"
                "Commands: /new, /status, /reload, /help",
            )
        elif cmd == "/new":
            _HISTORY.pop(chat_id, None)
            send_message(chat_id, "Conversation cleared. What would you like to know?")
        elif cmd == "/help":
            send_message(
                chat_id,
                "Commands:\n"
                "/start - welcome message\n"
                "/new - clear conversation history\n"
                "/status - model and knowledge status\n"
                "/reload - re-read knowledge files (owner only)\n"
                "/help - this message\n\n"
                "Just send any question and I will answer using your knowledge + AI.",
            )
        elif cmd == "/status":
            info = rag.stats()
            send_message(
                chat_id,
                f"Model: {AI_MODEL}\nProvider: {AI_BASE_URL}\n"
                f"Knowledge files: {info['files']}\nKnowledge chunks: {info['chunks']}",
            )
        elif cmd == "/reload":
            if is_owner(user_id):
                count = rag.reload_index()
                send_message(chat_id, f"Knowledge base reloaded: {count} chunks.")
            else:
                send_message(chat_id, "Only the owner can reload the knowledge base.")
        else:
            send_message(chat_id, "Unknown command. Send /help for the list.")
        return jsonify({"ok": True})

    if not check_limit(user_id):
        send_message(chat_id, "Daily limit reached. Try again tomorrow.")
        return jsonify({"ok": True})

    try:
        reply = answer(chat_id, text)
        send_message(chat_id, reply)
    except Exception:
        send_message(chat_id, "Sorry, something went wrong. Please try again in a moment.")

    return jsonify({"ok": True})
