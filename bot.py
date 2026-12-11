"""
Telegram RAG AI Agent
Uses TokenHarbour (OpenAI-compatible) + local RAG retrieval.
Supports local polling and Render webhook hosting.
"""

import io
import os
import logging
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Dict, List

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
from openai import OpenAI  # works with any OpenAI-compatible endpoint

import docgen
import rag
from rag import retrieve_context

load_dotenv()

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
AI_API_KEY = os.environ["AI_API_KEY"]
AI_BASE_URL = os.environ.get("AI_BASE_URL")  # e.g. https://tokenharbor.ai/v1
AI_MODEL = os.environ.get("AI_MODEL", "mimo-v2.6-flash:free")
ALLOWED_USER_IDS = [
    int(uid.strip()) for uid in os.environ.get("ALLOWED_USER_IDS", "").split(",") if uid.strip()
]
STARTED_AT = datetime.now(timezone.utc)

SYSTEM_PROMPT = os.environ.get(
    "SYSTEM_PROMPT",
    """You are a helpful personal AI assistant.
Answer the user's question using the "Context from knowledge base" section when it is relevant.
If the context does not contain the answer, say so briefly, then answer from general knowledge only if appropriate.
Cite sources from the context when you use them. Be concise and accurate.
Reply in the same language the user wrote in."""
)

MAX_HISTORY = 10  # number of previous messages to keep
DAILY_LIMIT = 100  # optional per-user daily message limit

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# AI Client
# ---------------------------------------------------------------------------
client = OpenAI(
    api_key=AI_API_KEY,
    base_url=AI_BASE_URL if AI_BASE_URL else None,
    timeout=90.0,
    max_retries=1,
)

# Build the knowledge index once at startup so the first message is fast.
try:
    _chunks_loaded = rag.reload_index()
    logger.info("RAG index ready: %d chunks from %s", _chunks_loaded, rag.DATA_DIR)
except Exception:
    logger.exception("Failed to build RAG index; bot will run without context")

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def is_allowed(user_id: int) -> bool:
    if not ALLOWED_USER_IDS:
        return True  # open to everyone if not set
    return user_id in ALLOWED_USER_IDS


def is_owner(user_id: int) -> bool:
    return not ALLOWED_USER_IDS or user_id == ALLOWED_USER_IDS[0]


def check_daily_limit(context: ContextTypes.DEFAULT_TYPE) -> bool:
    today = str(date.today())
    if context.user_data.get("day") != today:
        context.user_data["day"] = today
        context.user_data["count"] = 0
    if context.user_data["count"] >= DAILY_LIMIT:
        return False
    context.user_data["count"] += 1
    return True


def get_history(context: ContextTypes.DEFAULT_TYPE) -> List[Dict]:
    return context.user_data.get("history", [])


def add_to_history(context: ContextTypes.DEFAULT_TYPE, role: str, content: str):
    history = get_history(context)
    history.append({"role": role, "content": content})
    context.user_data["history"] = history[-MAX_HISTORY:]


def build_messages(user_text: str, rag_context: str, history: List[Dict]) -> List[Dict]:
    system_content = SYSTEM_PROMPT
    if rag_context:
        system_content += f"\n\n### Context from knowledge base:\n{rag_context}"

    messages = [{"role": "system", "content": system_content}]
    messages.extend(history)
    messages.append({"role": "user", "content": user_text})
    return messages


def call_ai(messages: List[Dict]) -> str:
    response = client.chat.completions.create(
        model=AI_MODEL,
        messages=messages,
        temperature=0.3,
        max_tokens=1800,
    )
    return response.choices[0].message.content or "No response generated."


def generate_revision(instruction: str, document_text: str) -> str:
    """Draft a revised institutional document using uploaded text + RAG evidence."""
    rag_context = retrieve_context(instruction + "\n" + document_text[:3000], top_k=6)
    messages = docgen.build_generation_messages(instruction, document_text, rag_context)
    return call_ai(messages)


def split_message(text: str, limit: int = 4096) -> List[str]:
    return [text[i : i + limit] for i in range(0, len(text), limit)]


# ---------------------------------------------------------------------------
# Handlers
# ---------------------------------------------------------------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_allowed(update.effective_user.id):
        await update.message.reply_text("You are not authorized to use this bot.")
        return
    context.user_data.clear()
    await update.message.reply_text(
        "Hello! I am your RAG-powered AI agent.\n"
        "Ask me anything about your knowledge base.\n"
        "Commands: /new (reset conversation), /status, /reload, /upload, /help"
    )


async def new_chat(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_allowed(update.effective_user.id):
        return
    context.user_data.pop("history", None)
    await update.message.reply_text("Conversation cleared. What would you like to know?")


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Commands:\n"
        "/start – welcome message\n"
        "/new – clear conversation history\n"
        "/status – model and knowledge-base status\n"
        "/reload – re-read knowledge files (owner only)\n"
        "/upload – send a file + instruction to generate a revised .docx\n"
        "/help – this message\n\n"
        "Just send any question and I will answer using your knowledge + AI."
    )


async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_allowed(update.effective_user.id):
        return
    info = rag.stats()
    uptime = datetime.now(timezone.utc) - STARTED_AT
    await update.message.reply_text(
        f"Model: {AI_MODEL}\n"
        f"Provider: {AI_BASE_URL or 'OpenAI default'}\n"
        f"Knowledge files: {info['files']}\n"
        f"Knowledge chunks: {info['chunks']}\n"
        f"Uptime: {uptime}"
    )


async def reload_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_owner(update.effective_user.id):
        await update.message.reply_text("Only the owner can reload the knowledge base.")
        return
    count = rag.reload_index()
    await update.message.reply_text(f"Knowledge base reloaded: {count} chunks.")


async def upload_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_allowed(update.effective_user.id):
        return
    await update.message.reply_text(
        "Kirim dokumen (PDF, DOCX, TXT, atau MD) dengan caption berisi permintaan, misalnya:\n"
        "• 'Perbaiki menjadi notulen rapat formal (MoM)'\n"
        "• 'Buat kesimpulan rapat yang netral dan berbasis bukti'\n"
        "• 'Tulis ulang sebagai executive summary'\n\n"
        "Tanpa caption, saya akan memperbaiki dokumen menjadi ringkasan rapat formal."
    )


async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if not is_allowed(user.id):
        await update.message.reply_text("Unauthorized.")
        return
    if not check_daily_limit(context):
        await update.message.reply_text("Daily limit reached. Try again tomorrow.")
        return

    doc = update.message.document
    filename = doc.file_name or "dokumen"
    suffix = Path(filename).suffix.lower()
    if suffix not in docgen.SUPPORTED_UPLOADS:
        await update.message.reply_text(
            "Format tidak didukung. Kirim PDF, DOCX, TXT, MD, atau HTML."
        )
        return

    await update.effective_chat.send_action("typing")
    try:
        file = await doc.get_file()
        data = bytes(await file.download_as_bytearray())
        document_text = docgen.extract_text(filename, data)
        if not document_text.strip():
            await update.message.reply_text(
                "Teks tidak dapat diekstrak (mungkin PDF scan). Kirim versi OCR atau .txt/.docx."
            )
            return

        instruction = (update.message.caption or "").strip() or docgen.DEFAULT_INSTRUCTION
        revised = generate_revision(instruction, document_text)
        docx_bytes = docgen.build_docx("Dokumen Hasil Revisi", revised)
        out_name = docgen.safe_filename(instruction)

        for chunk in split_message(revised, 3500):
            await update.message.reply_text(chunk)
        await update.message.reply_document(
            document=io.BytesIO(docx_bytes),
            filename=out_name,
            caption="Dokumen hasil revisi (docx). Periksa kembali sebelum dipakai resmi.",
        )
    except Exception:
        logger.exception("Error handling uploaded document from user %s", user.id)
        await update.message.reply_text(
            "Gagal memproses dokumen. Pastikan format didukung dan coba lagi."
        )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if not is_allowed(user.id):
        await update.message.reply_text("Unauthorized.")
        return

    if not check_daily_limit(context):
        await update.message.reply_text("Daily limit reached. Try again tomorrow.")
        return

    user_text = update.message.text or ""
    if not user_text.strip():
        return

    await update.effective_chat.send_action("typing")

    try:
        # 1. Retrieve RAG context
        rag_context = retrieve_context(user_text)

        # 2. Build prompt with history
        history = get_history(context)
        messages = build_messages(user_text, rag_context, history)

        # 3. Call AI
        reply = call_ai(messages)

        # 4. Update history
        add_to_history(context, "user", user_text)
        add_to_history(context, "assistant", reply)

        # 5. Send reply
        for chunk in split_message(reply):
            await update.message.reply_text(chunk)

    except Exception as e:
        logger.exception("Error handling message from user %s", user.id)
        await update.message.reply_text(
            "Sorry, something went wrong. Please try again in a moment."
        )


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.error("Update %s caused error %s", update, context.error)


def main() -> None:
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("new", new_chat))
    application.add_handler(CommandHandler("help", help_cmd))
    application.add_handler(CommandHandler("status", status_cmd))
    application.add_handler(CommandHandler("reload", reload_cmd))
    application.add_handler(CommandHandler("upload", upload_cmd))
    application.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.add_error_handler(error_handler)

    # Detect Render or any platform that sets PORT + public URL
    if os.environ.get("RENDER_EXTERNAL_URL"):
        port = int(os.environ.get("PORT", 8443))
        webhook_url = f"{os.environ['RENDER_EXTERNAL_URL']}/{TELEGRAM_TOKEN}"
        logger.info("Starting webhook on port %d", port)
        application.run_webhook(
            listen="0.0.0.0",
            port=port,
            url_path=TELEGRAM_TOKEN,
            webhook_url=webhook_url,
            drop_pending_updates=True,
        )
    else:
        logger.info("Starting polling (local mode)")
        application.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
