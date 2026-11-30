import csv
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from database.models import Batch, CollectedUrl, VerificationRecord


def export_batch_csv(session: Session, batch_id: int, output_dir: str = "results") -> Path:
    batch = session.get(Batch, batch_id)
    if batch is None:
        raise ValueError("Batch not found")
    if batch.status == "processing" and batch.export_path:
        return Path(batch.export_path)

    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    output = directory / f"batch-{batch.batch_number:06d}.csv"
    if output.exists():
        raise FileExistsError(f"Export already exists: {output}")

    urls = session.scalars(
        select(CollectedUrl).where(CollectedUrl.batch_id == batch_id).order_by(CollectedUrl.id)
    ).all()

    batch.status = "processing"
    session.flush()
    try:
        with output.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow([
                "Original URL", "Normalized URL", "Domain", "Source URL",
                "Crawler ID", "Discovery Timestamp", "Category Hint",
                "Verification Status",
            ])
            for url in urls:
                verification = session.scalar(
                    select(VerificationRecord)
                    .where(VerificationRecord.collected_url_id == url.id)
                    .order_by(VerificationRecord.reviewed_at.desc())
                )
                verification_status = verification.verification_status if verification else "pending"
                writer.writerow([
                    url.original_url, url.normalized_url, url.domain, url.source_url or "",
                    url.crawler_id, url.discovered_at.isoformat(),
                    url.category_hint, verification_status,
                ])
        batch.export_path = str(output.resolve())
        batch.status = "completed"
        session.commit()
    except Exception:
        batch.status = "failed"
        session.commit()
        raise
    return output
