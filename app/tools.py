"""
Modul Tools — fungsi-fungsi "aksi" yang dipanggil router ketika intent
BUKAN pertanyaan informasi/kebijakan, melainkan permintaan spesifik
yang butuh pengecekan data langsung (bukan retrieval semantik).

Pola ini mengikuti konsep Tool Integration di Sesi 12.3.
"""
import re
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
MOCK_TICKETS_PATH = BASE_DIR / "data" / "mock_tickets.csv"


def get_ticket_status(ticket_id: str | None) -> str:
    """Cari status tiket berdasarkan ID pada data mock."""
    if not ticket_id or not ticket_id.strip():
        return (
            "Mohon sertakan ID tiket dengan format TICKET-XXXX, "
            "misalnya TICKET-0001."
        )

    ticket_id = ticket_id.strip().upper()

    if not re.fullmatch(r"TICKET-[0-9]{4}", ticket_id):
        return (
            "Format ID tiket valid. "
            "Gunakan format TICKET-XXXX, misalnya TICKET-0001."
        )

    tickets = pd.read_csv(
        MOCK_TICKETS_PATH,
        dtype={"ticket_id": str},
    )

    matches = tickets.loc[
        tickets["ticket_id"].str.strip().str.upper() == ticket_id
    ]

    if matches.empty:
        return (
            f"Tiket {ticket_id} tidak ditemukan dalam data. "
            "Silakan periksa kembali ID tiket Anda."
        )

    ticket = matches.iloc[0]

    return (
        f"ID tiket: {ticket['ticket_id']}\n"
        f"Subjek: {ticket['subject']}\n"
        f"Status: {ticket['status']}\n"
        f"Pembaruan terakhir: {ticket['last_update']}"
    )
