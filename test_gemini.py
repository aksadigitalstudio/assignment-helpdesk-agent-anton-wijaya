from pathlib import Path

from dotenv import dotenv_values
from google import genai
from google.genai import types

env_path = Path(__file__).resolve().parent / ".env"
settings = dotenv_values(env_path)
api_key = (settings.get("GEMINI_API_KEY") or "").strip()

if not api_key:
    raise ValueError("GEMINI_API_KEY belum diisi.")

with genai.Client(api_key=api_key) as client:
    print("1. Menguji embedding...")

    embedding_result = client.models.embed_content(
        model="gemini-embedding-001",
        contents="Panduan mengatur ulang kata sandi VPN.",
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT",
            output_dimensionality=768,
        ),
    )

    vector = embedding_result.embeddings[0].values
    print("Dimensi embedding:", len(vector))

    print("\n2. Menguji jawaban Gemini...")

    answer_result = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Balas hanya dengan satu kata: OK",
        config=types.GenerateContentConfig(
            temperature=0,
            max_output_tokens=64,
        ),
    )

    print("Jawaban Gemini:", answer_result.text)