# Otomasi API Stripe (Test Mode)

Suite pengujian otomasi menggunakan Python, Requests, dan Pytest untuk API Stripe dalam **Test Mode**.

## Persyaratan yang Dicakup

- **Tooling:** Python + `requests` + `pytest`
- **Penanganan autentikasi:** file `.env` dimuat menggunakan `python-dotenv`, dan `.env` diabaikan oleh Git
- **Skenario positif:** API key Stripe yang valid berhasil mengakses endpoint `/v1/customers` dan mengembalikan respons daftar customer
- **Skenario negatif:** API key tidak valid dan parameter wajib yang tidak diberikan menghasilkan error yang terstruktur
- **Validasi schema:** `jsonschema` digunakan untuk memvalidasi payload sukses maupun error
- **Pengujian performa:** setiap pemanggilan API mencatat waktu eksekusi dan memastikan waktunya di bawah `PERFORMANCE_THRESHOLD_MS` (default: `1000 ms`)

## Setup

```bash
uv sync
cp .env.example .env
uv run pytest