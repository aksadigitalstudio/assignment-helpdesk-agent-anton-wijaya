import asyncio

from app.router import detect_intent, extract_ticket_id

queries = [
    "Berapa jatah cuti tahunana karyawan tetap?",
    "Bagaimana cara reset password VPN?",
    "Apa status tiket TICKET-0001 saya?",
    "Cek tiket TICKET-9999.",
    "Apa status tiket saya?",
    "Bagaimana cara membuat tiket IT?",
    "Bagaimana cara memperpanjang paspor?",
]

for query in queries:
    intent = asyncio.run(detect_intent(query))
    ticket_id = extract_ticket_id(query)

    print(f"{intent} | ID: {ticket_id or '-'} |{query}")

