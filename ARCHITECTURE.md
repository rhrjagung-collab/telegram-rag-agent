# Architecture

## High-Level Flow
```
User (Telegram) 
    → Telegram Bot API (webhook)
    → Python bot (Render free web service)
    → RAG retrieval layer (your knowledge)
    → Prompt assembly (system + RAG context + history + question)
    → Your AI API (generation)
    → Reply back to Telegram
```

## Components

### 1. Telegram Layer (`bot.py`)
- Uses `python-telegram-bot` library.
- Webhook mode for free hosting (wakes on message).
- Handlers: `/start`, `/new`, text messages.
- Stores short conversation history in `context.user_data`.
- Calls RAG + LLM for every message.

### 2. RAG Layer (`rag.py`)
- Modular function `retrieve_context(query: str) -> str`.
- **You implement this** with your existing RAG system.
- Examples of what you can plug in:
  - FAISS / Chroma / Pinecone / Weaviate query
  - LlamaIndex or LangChain retriever
  - Simple keyword search over your documents
  - Pre-loaded embeddings + cosine similarity
  - Call to a separate RAG API you already have
- Returns a string of relevant context chunks (or empty if none).

### 3. LLM Layer
- Uses your AI API key via the OpenAI SDK (or any compatible client).
- Supports custom base URL (for Grok, OpenRouter, Azure, local, etc.).
- System prompt instructs the model to answer primarily from the provided RAG context.

### 4. Hosting
- Render free Web Service.
- Environment variables for secrets.
- Webhook URL automatically registered using Render’s public URL.

### 5. Security
- Bot token and AI key only in env vars.
- Optional allowlist of Telegram user IDs.
- Private chats only by default.

## Data Flow (per message)
1. Receive update from Telegram.
2. Check allowlist / rate limit.
3. Call `retrieve_context(user_message)`.
4. Build messages list: system prompt (with RAG context) + recent history + new user message.
5. Call AI API.
6. Send reply (split if > 4096 chars).
7. Append to conversation history.

## Extensibility Points
- Replace `rag.py` retrieval with any implementation.
- Change model / base URL via env vars.
- Add tools by expanding the LLM call to support function calling.
- Add persistent storage (Redis, SQLite) later for longer memory.
