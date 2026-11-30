# IndoWeb Hunter

IndoWeb Hunter adalah platform intelligence untuk mengumpulkan, mengelompokkan,
dan mempersiapkan laporan terhadap situs publik yang berpotensi berbahaya.
Semua hasil tetap memerlukan verifikasi manusia.

## Phase 1 setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

For local PostgreSQL:

```bash
sudo -A pg_ctlcluster 18 main start
```

Run migrations and start the API:

```bash
alembic upgrade head
uvicorn api.main:app --reload
```

Health check:

```bash
curl http://127.0.0.1:8000/health
```

Run tests:

```bash
pytest -q
```

## Menjalankan Website Dashboard

Dashboard dapat diakses melalui browser setelah API FastAPI berjalan.

1. Buka terminal di direktori project.
2. Aktifkan virtual environment:

   ```bash
   source .venv/bin/activate
   ```

3. Pastikan PostgreSQL aktif:

   ```bash
   sudo -A pg_ctlcluster 18 main start
   pg_isready
   ```

4. Jalankan migration:

   ```bash
   alembic upgrade head
   ```

5. Jalankan server agar dapat diakses dari browser atau komputer lain:

   ```bash
   uvicorn api.main:app --host 0.0.0.0 --port 8000
   ```

6. Buka alamat berikut:

   ```text
   http://127.0.0.1:8000/
   ```

7. Dokumentasi API tersedia di:

   ```text
   http://127.0.0.1:8000/docs
   ```

### Halaman Dashboard

- **Overview:** jumlah URL, batch, crawler, dan status verifikasi.
- **URL Explorer:** pencarian URL, filter crawler, dan filter status.
- **Batch Management:** daftar batch beserta status dan jumlah URL.
- **Crawler Monitoring:** daftar crawler beserta aktivitas terakhir.

Dashboard membaca data langsung dari PostgreSQL melalui API FastAPI. Tidak ada data
store terpisah.
