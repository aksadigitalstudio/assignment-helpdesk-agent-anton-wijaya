from pathlib import Path

from dotenv import dotenv_values
from google import genai

# Baca konfigurasi dari folder proyek
env_path = Path(__file__).resolve().parent / ".env"
config = dotenv_values(env_path)
api_key = (config.get("GEMINI_API_KEY") or "").strip()

if not api_key:
    raise ValueError("GEMINI_API_KEY belum diisi dalam .env.")

# Ambil daftar model dari Gemini API
with genai.Client(api_key=api_key) as client:
    models = list(client.models.list())

print("\nModel embedding:")
for model in models:
    if "embedContent" in (model.supported_actions or []):
        print(model.name)

print("\nModel generasi:")
for model in models:
    if "generateContent" in (model.supported_actions or []):
        print(model.name)