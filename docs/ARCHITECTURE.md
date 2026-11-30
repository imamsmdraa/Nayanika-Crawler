# IndoWeb Hunter - Architecture

```text
Crawler Member 1 ─┐
                  ├── Central URL Collector (FastAPI)
Crawler Member 2 ─┘          |
                             v
                    Normalization + Validation
                             |
                             v
                    PostgreSQL Unique Constraint
                             |
                             v
                    Batch Manager
                             |
                    1000 unique URLs
                             |
               ┌─────────────┴─────────────┐
               v                           v
          CSV Export                  Dashboard / API
               |                           |
               └─────────────┬─────────────┘
                             v
                      Human Verification
                             |
                             v
                        Submission Queue
                             |
                             v
                       Manual Submission
```

## Batas Tanggung Jawab

- Crawler hanya mengumpulkan URL dari public resources dan metadata publik.
- Central API menerima payload crawler, melakukan normalization, dan menyimpan hasil.
- PostgreSQL adalah source of truth.
- Unique constraint pada `normalized_url` mencegah duplicate antar crawler.
- Batch manager mengunci dan menetapkan URL pending secara atomik.
- CSV export tidak melakukan submission otomatis.
- Human reviewer melakukan verifikasi final.
- Submission hanya dibuat sebagai antrian manual.
