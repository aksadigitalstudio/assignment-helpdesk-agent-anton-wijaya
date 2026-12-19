# IT Helpdesk Assistant — Anton Wijaya

Prototipe asisten internal People & IT Operations yang menggabungkan
Retrieval-Augmented Generation (RAG), router berbasis kata kunci,
dan pencarian status tiket melalui FastAPI.

## Tujuan

Membantu pengguna mendapatkan jawaban kebijakan dan prosedur dari
knowledge base, serta mengecek status tiket berdasarkan ID.

## Intent yang Didukung

| Intent | Fungsi | Contoh |
|---|---|---|
| `faq` | Menjawab kebijakan dan prosedur menggunakan RAG | Berapa jatah cuti tahunan karyawan tetap? |
| `ticket_status` | Mencari tiket berdasarkan ID pada CSV | Apa status tiket TICKET-0001 saya? |
| `unknown` | Menangani pertanyaan yang tidak dikenali router | Bagaimana cara memperpanjang paspor? |

Pertanyaan tentang cara membuat tiket diarahkan ke FAQ.
Pertanyaan tentang status tiket diarahkan ke tool pencarian tiket.
Jika ID tiket belum diberikan, sistem meminta pengguna menyertakannya.

## Teknologi

- Python 3.12
- FastAPI dan Uvicorn
- Google GenAI SDK
- FAISS CPU
- Pandas dan NumPy
- Docker

Model yang digunakan:

- Embedding: `gemini-embedding-001`, dimensi 768.
- Generasi jawaban: `gemini-3.5-flash-lite`.

## Data

Data menggunakan berkas bawaan assignment:

| Berkas | Isi |
|---|---|
| `data/it_helpdesk_knowledge_base.csv` | 31 FAQ |
| `data/mock_tickets.csv` | 15 tiket contoh |

Validasi data menunjukkan ID FAQ dan tiket tidak duplikat.
Pertanyaan dan jawaban FAQ tidak kosong.
Data tiket tidak memiliki nilai kosong pada kolom yang diperiksa.

## Struktur Proyek

- `app/main.py`: endpoint API, validasi input, startup, dan penanganan error.
- `app/router.py`: deteksi intent dan pemilihan alur.
- `app/rag.py`: pembacaan FAQ, embedding, index FAISS, retrieval, dan generasi.
- `app/tools.py`: validasi ID dan pencarian status tiket.
- `data/`: knowledge base dan data tiket.
- `requirements.txt`: dependensi Python.
- `Dockerfile`: konfigurasi image aplikasi.
- `.dockerignore`: pengecualian berkas dari konteks build.
- `.env.example`: contoh konfigurasi API key.

## Alur Aplikasi

```mermaid
flowchart TD
    A["POST /ask"] --> B["Validasi query"]
    B --> C["Router berbasis kata kunci"]
    C -->|faq| D["Retrieval FAISS"]
    D --> E["Prompt dan jawaban Gemini"]
    C -->|ticket_status| F["Ekstraksi dan validasi ID"]
    F --> G["Pencarian tiket pada CSV"]
    C -->|unknown| H["Pesan permintaan tidak dipahami"]
    E --> I["Respons status, intent, data"]
    G --> I
    H --> I
```

### Alur RAG

1. Gabungkan pertanyaan dan jawaban setiap FAQ menjadi dokumen.
2. Buat embedding dokumen dengan task `RETRIEVAL_DOCUMENT`.
3. Normalisasi vektor dan masukkan ke FAISS `IndexFlatL2`.
4. Buat embedding pertanyaan dengan task `RETRIEVAL_QUERY`.
5. Ambil tiga FAQ terdekat.
6. Susun prompt dan minta Gemini menjawab berdasarkan FAQ tersebut.
7. Cantumkan ID FAQ yang mendukung jawaban.

Nilai distance merupakan squared L2 distance.
Nilai lebih kecil berarti lebih dekat, bukan persentase keyakinan.

Index disimpan di memori dan digunakan kembali dalam proses yang sama.
Index dibuat ulang ketika aplikasi dimulai kembali.

### Alur Tool Tiket

ID divalidasi menggunakan format `TICKET-XXXX`, dengan empat digit angka.
Pencarian menggunakan kecocokan ID pada CSV, bukan semantic search.
Tool hanya membaca data dan tidak mengubah status tiket.

## Menjalankan Secara Lokal

Jalankan dari folder utama proyek:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Jika `.env` belum ada, salin `.env.example` menjadi `.env`.
Isi menggunakan API key milik sendiri:

```dotenv
GEMINI_API_KEY=isi_api_key_anda
```

Jangan memasukkan `.env` ke Git atau membagikan API key.

Jalankan aplikasi:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Alamat layanan:

- Health: http://127.0.0.1:8000/health
- Swagger: http://127.0.0.1:8000/docs

Aplikasi membutuhkan koneksi internet dan akses model Gemini.
Startup menunggu pembuatan index FAISS selesai.

## Menjalankan dengan Docker

Pastikan Docker Desktop berjalan dan `.env` sudah tersedia.

Build image:

```powershell
docker build -t helpdesk-agent:latest .
```

Jalankan container:

```powershell
docker run --rm --name helpdesk-agent --env-file .env -p 127.0.0.1:8001:8000 helpdesk-agent:latest
```

Alamat layanan Docker:

- Health: http://127.0.0.1:8001/health
- Swagger: http://127.0.0.1:8001/docs

Port 8001 pada komputer dipetakan ke port 8000 dalam container.
API key diberikan saat container dijalankan dan tidak disalin ke image.

Tekan Ctrl+C pada terminal container untuk menghentikan aplikasi.
Opsi `--rm` menghapus container setelah berhenti; image tetap tersedia.

## Endpoint API

### GET /health

Respons:

```json
{
  "status": "ok"
}
```

### POST /ask

Contoh request:

```json
{
  "query": "Apa status tiket TICKET-0001 saya?"
}
```

Contoh respons hasil pengujian:

```json
{
  "status": "success",
  "intent": "ticket_status",
  "data": "ID tiket: TICKET-0001\nSubjek: Laptop tidak bisa menyala\nStatus: Selesai\nPembaruan terakhir: 2026-08-20"
}
```

### Penanganan Respons

- Query wajib berupa teks sepanjang 1–2000 karakter dan tidak hanya spasi.
- Input tidak valid menghasilkan HTTP 422.
- Tiket tidak ditemukan menghasilkan pesan informatif dengan
  `status: "success"` karena proses pencarian selesai dijalankan.
- Intent `unknown` menghasilkan `status: "error"`.
- Tiket tidak ditemukan dan intent `unknown` tetap menggunakan HTTP 200
  pada implementasi ini.
- Kegagalan pemanggilan Gemini ditangani dengan HTTP 503.
- Kesalahan internal lainnya ditangani dengan HTTP 500.

Penanganan HTTP 422, 500, dan 503 dijelaskan berdasarkan kode;
skenario tersebut belum menjadi bagian dari lima pengujian berikut.

## Hasil Pengujian

Lima skenario diuji secara manual melalui Swagger pada aplikasi lokal
port 8000 dan aplikasi Docker port 8001.

| No. | Query | Intent aktual | Hasil yang diamati | Lokal | Docker |
|---|---|---|---|---|---|
| 1 | Berapa jatah cuti tahunan karyawan tetap? | `faq` | 12 hari cuti, dapat diambil setelah masa kerja minimal 3 bulan, sumber FAQ 1 | Lulus | Lulus |
| 2 | Bagaimana cara reset password VPN? | `faq` | Melalui portal self-service IT atau menghubungi IT Support jika akun terkunci, sumber FAQ 8 | Lulus | Lulus |
| 3 | Apa status tiket TICKET-0001 saya? | `ticket_status` | Laptop tidak bisa menyala; status Selesai; pembaruan 2026-08-20 | Lulus | Lulus |
| 4 | Cek status tiket TICKET-9999. | `ticket_status` | Tiket TICKET-9999 tidak ditemukan dalam data. Silakan periksa kembali ID tiket Anda. | Lulus | Lulus |
| 5 | Bagaimana cara memperpanjang paspor? | `unknown` | Maaf, saya tidak memahami permintaan Anda. | Lulus | Lulus |

Jawaban Gemini dapat berbeda susunan kalimatnya.
Penilaian memperhatikan ketepatan informasi, syarat kebijakan,
sumber FAQ, dan pemilihan intent.

Hasil ini berlaku untuk lima skenario yang diuji dan belum mengukur
akurasi umum, performa beban tinggi, atau ketahanan terhadap serangan.

## Asumsi dan Keterbatasan

- Sistem merupakan prototipe pembelajaran.
- Router menggunakan kata kunci dan dapat salah mengklasifikasikan
  pertanyaan dengan susunan atau konteks berbeda.
- Data tiket adalah data contoh, bukan integrasi helpdesk langsung.
- Belum tersedia autentikasi dan pemeriksaan kepemilikan tiket.
- Sistem tidak mengetahui sisa cuti atau kondisi pribadi pengguna.
- Retrieval belum menggunakan ambang relevansi yang dikalibrasi.
- Prompt mengarahkan model untuk menjawab berdasarkan konteks,
  tetapi kesalahan atau halusinasi masih mungkin terjadi.
- Index belum disimpan ke disk sehingga startup membuat embedding ulang.
- Ketersediaan layanan bergantung pada koneksi, kuota, dan model Gemini.
- Belum dilakukan pengujian beban, keamanan, dan deployment cloud.