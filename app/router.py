"""
Router — menentukan apakah query user butuh RAG (informasi/kebijakan)
atau tool call (aksi spesifik, misal cek status tiket).

Pola ini mengikuti workflow router yang sudah dipelajari di Sesi 12.4:
  user input -> intent detection -> jika butuh data -> retrieval (RAG)
                                  -> jika butuh aksi -> tool call
"""
import re

from app.rag import answer_from_knowledge_base
from app.tools import get_ticket_status

# 🔧 TODO: import LLM client di sini (Gemini AI API) untuk melakukan intent detection


async def detect_intent(query: str) -> str:
    """Tentukan jalur FAQ, pengecekan tiket, atau di luar cakupan."""
    text = query.strip().lower()

    if not text:
        return "unknown"

    if extract_ticket_id(query):
        return "ticket_status"

    has_ticket = re.search(r"\b(tiket|ticket)\b", text)

    if has_ticket:
        has_procedure = re.search(
            r"\b(cara|prosedure|panduan|langkah)\b",
            text,
        )

        if has_procedure:
            return "faq"

        has_status_request = re.search(
            r"\b(status|cek|periksa|progres|progress|perkembangan|"
            r"lacak|selesai|ditangani)\b",
            text,
        )

        if has_status_request:
            return "ticket_status"

    faq_pattern = (
        r"\b(cuti|absen|absensi|izin|lembur|wfh|kerja|"
        r"vpn|password|kata sandi|akun|email|"
        r"laptop|komputer|wifi|internet|software|aplikasi|"
        r"akses|tiket|ticket|hr|it|hris|"
        r"gaji|benefit|bpjs|reimburse|karyawan|kebijakan)\b"
    ) 

    if re.search(faq_pattern, text):
        return "faq"

    return "unknown" 


async def handle_query(query: str) -> dict:
    """
    Fungsi utama yang dipanggil oleh endpoint /ask.
    Menjalankan intent detection, lalu merutekan ke RAG atau tool call yang sesuai.
    """
    intent = await detect_intent(query)

    if intent == "ticket_status":
        # 🔧 TODO: ekstrak ticket_id dari query (misal menggunakan regex
        # atau meminta LLM mengekstrak entitas ticket_id dari kalimat user)
        ticket_id = extract_ticket_id(query)
        data = get_ticket_status(ticket_id)
        return {"status": "success", "intent": "ticket_status", "data": data}

    elif intent == "faq":
        data = await answer_from_knowledge_base(query)
        return {"status": "success", "intent": "faq", "data": data}

    else:
        return {"status": "error", "intent": "unknown", "data": "Maaf, saya tidak memahami permintaan Anda."}


def extract_ticket_id(query: str) -> str:
    """Ambil ID berformat TICKET-XXXX dati pertanyaan pengguna."""
    match = re.search(
        r"\bTicket-[0-9]{4}\b",
        query,
        flags=re.IGNORECASE,
    )

    return match.group(0).upper() if match else ""