# Menjalankan IndoWeb Hunter

## Persyaratan

- Linux
- Python 3.11 atau lebih baru
- PostgreSQL 18
- Git

## 1. Masuk ke Direktori Project

```bash
cd /mnt/newvolume/kali/projects/hackathon
```

## 2. Buat dan Aktifkan Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
```

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## 4. Konfigurasi Environment

Salin konfigurasi contoh:

```bash
cp .env.example .env
```

Atur paling sedikit variabel berikut:

```env
DATABASE_URL=postgresql+psycopg://indoweb:change-me@127.0.0.1:5432/indoweb_hunter
CRAWLER_API_KEY=change-me
ADMIN_API_KEY=change-me
BATCH_SIZE=1000
```

Jangan commit `.env`. Jangan gunakan password development pada deployment publik.

## 5. Jalankan PostgreSQL

Untuk cluster PostgreSQL lokal:

```bash
sudo -A pg_ctlcluster 18 main start
pg_isready
```

Pastikan database development sudah tersedia:

```bash
sudo -A runuser -u postgres -- psql -c '\l'
```

## 6. Jalankan Migration

```bash
alembic upgrade head
```

Periksa status migration:

```bash
alembic current
```

## 7. Jalankan API dan Dashboard

Jalankan untuk penggunaan lokal:

```bash
uvicorn api.main:app --reload --host 127.0.0.1 --port 8000
```

Jalankan agar dapat diakses dari jaringan:

```bash
uvicorn api.main:app --host 0.0.0.0 --port 8000
```

Pastikan firewall dan keamanan jaringan dikonfigurasi sebelum membagikan port ke jaringan
luar.

## 8. Buka Tools

- Dashboard: `http://127.0.0.1:8000/`
- Health check: `http://127.0.0.1:8000/health`
- Swagger/OpenAPI: `http://127.0.0.1:8000/docs`
- URL API: `http://127.0.0.1:8000/api/v1/urls`
- Batch API: `http://127.0.0.1:8000/api/v1/batches`

## 9. Jalankan Test

```bash
pytest -q
```

## 10. Penggunaan di Dua Komputer

1. Jalankan satu PostgreSQL dan satu instance FastAPI pada jaringan internal aman.
2. Set setiap crawler menggunakan URL API yang sama.
3. Berikan `CRAWLER_API_KEY` melalui environment, bukan hardcode.
4. Jangan mengekspose PostgreSQL secara langsung ke internet.
5. Semua crawler mengirim URL ke central collector.

## Troubleshooting

### Port 8000 Sudah Digunakan

```bash
uvicorn api.main:app --host 127.0.0.1 --port 8001
```

### PostgreSQL Tidak Terhubung

```bash
pg_lsclusters
sudo -A pg_ctlcluster 18 main start
```

Periksa `DATABASE_URL` pada `.env`.

### Migration Gagal

Periksa identitas database:

```bash
PGPASSWORD='password-anda' psql "$DATABASE_URL" -c 'SELECT current_database(), current_user;'
```
