"""Local smoke test: RAG retrieval + TokenHarbour chat. No Telegram traffic."""

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

import rag

KEY = os.environ["AI_API_KEY"]
BASE = os.environ.get("AI_BASE_URL")
MODEL = os.environ.get("AI_MODEL", "mimo-v2.6-flash:free")

print(f"1) Loading knowledge from: {rag.DATA_DIR.resolve()}")
count = rag.reload_index()
print(f"   Loaded {count} chunks")

query = "What commands can I use?"
context = rag.retrieve_context(query)
print("\n2) RAG retrieval for:", query)
print(context[:800] if context else "   (no context found)")

print("\n3) Calling TokenHarbour with model:", MODEL)
client = OpenAI(api_key=KEY, base_url=BASE, timeout=60.0)
response = client.chat.completions.create(
    model=MODEL,
    messages=[
        {
            "role": "system",
            "content": "Answer briefly using the context. If empty, say you have no documents.",
        },
        {"role": "user", "content": context + "\n\nQuestion: " + query if context else query},
    ],
    max_tokens=200,
)
print("   Reply:", response.choices[0].message.content)
print("\nAll checks passed.")
