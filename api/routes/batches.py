from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from database.connection import get_db
from database.models import Batch, CrawlerInstance
from batch.manager import create_ready_batches
from batch.exporter import export_batch_csv


router = APIRouter(prefix="/api/v1", tags=["batches"])


@router.get("/batches")
def list_batches(session: Session = Depends(get_db)) -> list[dict]:
    batches = session.scalars(
        select(Batch).order_by(Batch.batch_number.desc())
    ).all()
    return [
        {
            "id": batch.id,
            "batch_number": batch.batch_number,
            "status": batch.status,
            "total_urls": batch.total_urls,
            "created_at": batch.created_at.isoformat(),
            "processing_started_at": (
                batch.processing_started_at.isoformat()
                if batch.processing_started_at
                else None
            ),
            "completed_at": batch.completed_at.isoformat() if batch.completed_at else None,
            "export_path": batch.export_path,
        }
        for batch in batches
    ]


@router.get("/crawlers")
def list_crawlers(session: Session = Depends(get_db)) -> list[dict]:
    crawlers = session.scalars(
        select(CrawlerInstance).order_by(CrawlerInstance.last_seen_at.desc())
    ).all()
    return [
        {
            "id": crawler.id,
            "crawler_name": crawler.crawler_name,
            "member_identifier": crawler.member_identifier,
            "last_seen_at": crawler.last_seen_at.isoformat(),
            "status": crawler.status,
            "duplicate_count": crawler.duplicate_count,
            "invalid_url_count": crawler.invalid_url_count,
        }
        for crawler in crawlers
    ]


@router.post("/batches/process")
def process_batches(session: Session = Depends(get_db)) -> dict:
    batches = create_ready_batches(session)
    return {"created": len(batches), "batch_numbers": [batch.batch_number for batch in batches]}


@router.post("/batches/{batch_id}/close")
def close_partial_batch(batch_id: int, session: Session = Depends(get_db)) -> dict:
    from batch.manager import close_partial_batch as close_batch

    try:
        batch = close_batch(session, batch_id)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {
        "id": batch.id,
        "batch_number": batch.batch_number,
        "status": batch.status,
        "total_urls": batch.total_urls,
    }


@router.post("/batches/{batch_id}/export")
def export_batch(batch_id: int, session: Session = Depends(get_db)) -> dict:
    try:
        path = export_batch_csv(session, batch_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except FileExistsError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"batch_id": batch_id, "export_path": str(path)}
