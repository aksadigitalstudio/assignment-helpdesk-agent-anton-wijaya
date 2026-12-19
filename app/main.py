"""
Entry point aplikasi FastAPI — IT Helpdesk Assistant.

Alur endpoint utama:
  1. Menerima pertanyaan/permintaan dari user
  2. Meneruskan ke router (router.py) untuk menentukan intent
  3. Router memanggil RAG (rag.py) atau tool (tools.py) sesuai intent
  4. Mengembalikan response terstruktur ke client
"""
import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from google.genai import errors
from pydantic import BaseModel, Field, field_validator

from app.rag import build_index
from app.router import handle_query

logger = logging.getLogger(__name__)

app = FastAPI(title="IT Helpdesk Assistant API")

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Siapkan index sebelium aplikasi menerima request."""
    print("Menyiapkan index FAISS...")

    index = await asyncio.to_thread(build_index)

    print(f"Index siap: {index.ntotal} vektor, {index.d} dimensi.")

    yield

app = FastAPI(
    title="IT Helpdesk Assistant API",
    lifespan=lifespan,
)

class AskRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)

    @field_validator("query")
    @classmethod
    def validate_query(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Pertanyaan tidak boleh hanya berisi spasi.")

        return value

class AskResponse(BaseModel):
    status: str
    intent: str
    data: str

def error_response(status_code: int, message: str) -> JSONResponse:
    """Kembalikan pesan error dengan struktur yang konsisten."""
    return JSONResponse(
        status_code=status_code,
        content={
            "status":  "error",
            "intent": "unknown",
            "data": message,
        },
    )

@app.get("/health")
async def health():
    """Periksa apakah layanan sudah berjalan."""
    return {"status": "ok"}

@app.post(
    "/ask",
    response_model=AskResponse,
    responses={
        500: {"model": AskResponse},
        503: {"model": AskResponse},
    },
)

async def ask(request: AskRequest):
    """Proses pertanyaan melalui router."""
    try:
        result = await handle_query(request.query)
        return AskResponse(**result)

    except errors.APIError:
        logger.exception("Pemanggilan Gemini API gagal.")

        return error_response(
            503,
            "Layanan AI sedang tidak dapat meproses permintaan. "
            "Silakan coba kembali.",
        )

    except Exception:
        logger.exception("Terjadi kesalah saat memproses pertanyaan.")

        return error_response(
            500,
            "Terjadi kesalahan internal saat memproses permintaan.",
        )