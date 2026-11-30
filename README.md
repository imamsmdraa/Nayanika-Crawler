# Nayanika-Crawler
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
