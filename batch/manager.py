from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from config import get_settings
from database.models import Batch, CollectedUrl


def create_ready_batches(session: Session) -> list[Batch]:
    batch_size = get_settings().batch_size
    created_batches: list[Batch] = []

    while True:
        pending_count = session.scalar(
            select(func.count())
            .select_from(CollectedUrl)
            .where(CollectedUrl.batch_id.is_(None), CollectedUrl.status == "pending")
        ) or 0
        if pending_count < batch_size:
            break

        next_number = (session.scalar(select(func.max(Batch.batch_number))) or 0) + 1
        batch = Batch(
            batch_number=next_number,
            status="ready",
            total_urls=0,
        )
        session.add(batch)
        session.flush()

        urls = session.scalars(
            select(CollectedUrl)
            .where(CollectedUrl.batch_id.is_(None), CollectedUrl.status == "pending")
            .order_by(CollectedUrl.discovered_at, CollectedUrl.id)
            .limit(batch_size)
            .with_for_update(skip_locked=True)
        ).all()
        if len(urls) < batch_size:
            session.rollback()
            break

        for url in urls:
            url.batch_id = batch.id
            url.status = "assigned"
        batch.total_urls = len(urls)
        created_batches.append(batch)
        session.commit()

    return created_batches


def close_partial_batch(session: Session, batch_id: int) -> Batch:
    batch = session.get(Batch, batch_id)
    if batch is None:
        raise ValueError("Batch not found")
    if batch.status not in {"collecting", "ready"}:
        raise ValueError("Batch cannot be closed in its current status")
    batch.status = "ready"
    batch.total_urls = session.scalar(
        select(func.count()).select_from(CollectedUrl).where(CollectedUrl.batch_id == batch.id)
    ) or 0
    session.commit()
    return batch
