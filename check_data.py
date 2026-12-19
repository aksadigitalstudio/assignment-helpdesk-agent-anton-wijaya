from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
knowledge_base = pd.read_csv(
    BASE_DIR / "data" / "it_helpdesk_knowledge_base.csv"
)

tickets = pd.read_csv(
    BASE_DIR / "data" / "mock_tickets.csv",
    dtype={"ticket_id": str},
)

print("=== KNOWLEDGE BASE ===")
print("Jumlah FAQ:", len(knowledge_base))
print("Kolom:", knowledge_base.columns.tolist())
print("ID FAQ duplikat:", knowledge_base["faq_id"].duplicated().sum())

for column in ["question", "answer"]:
    empty_count = (
        knowledge_base[column].fillna("").str.strip().eq("").sum()
    )
    print(f"Jumlah {column} kosong:", empty_count)

print("\nContoh FAQ pertama:")
print("Pertanyaan:", knowledge_base.iloc[0]["question"])
print("Jawaban:", knowledge_base.iloc[0]["answer"])

print("\n=== DATA TIKET ===")
print("Jumlah tiket:", len(tickets))
print("Kolom:", tickets.columns.tolist())
print("ID tiket duplikat:", tickets["ticket_id"].duplicated().sum())
print("\nData kosong per kolom:")
print(tickets.isna().sum())

print("\nContoh ID tiket:")
print(tickets["ticket_id"].head().tolist())