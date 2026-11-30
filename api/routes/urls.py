from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import select
from sqlalchemy.orm import Session

from database.connection import get_db
from database.models import CollectedUrl
from api.schemas.url import URLSubmission
from config import get_settings
from database.repositories import (
    insert_discovered_url,
    register_crawler,
    update_crawler_submission_counts,
)
from verification.normalizer import normalize_url, URLValidationError


router = APIRouter(prefix="/api/v1/urls", tags=["urls"])


def require_crawler_key(x_api_key: str | None = Header(default=None)) -> None:
    expected = get_settings().crawler_api_key
    if not expected or x_api_key != expected:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")


@router.post("", status_code=201, dependencies=[Depends(require_crawler_key)])
def submit_urls(payload: URLSubmission, session: Session = Depends(get_db)) -> dict:
    register_crawler(session, payload.crawler_id)
    created_count = 0
    duplicate_count = 0
    invalid_count = 0
    items = []

    try:
        for item in payload.urls:
            try:
                normalized, domain = normalize_url(item.url)
            except URLValidationError:
                invalid_count += 1
                continue

            try:
                url_id, created = insert_discovered_url(
                    session,
                    original_url=item.url,
                    normalized_url=normalized,
                    domain=domain,
                    source_url=item.source_url,
                    crawler_id=payload.crawler_id,
                    category_hint=item.category_hint,
                )
            except SQLAlchemyError:
                session.rollback()
                raise

            if created:
                created_count += 1
            else:
                duplicate_count += 1
            items.append({
                "id": url_id,
                "original_url": item.url,
                "normalized_url": normalized,
                "created": created,
            })
        update_crawler_submission_counts(
            session,
            payload.crawler_id,
            duplicate_count,
            invalid_count,
        )
        session.commit()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Database operation failed") from exc

    return {
        "crawler_id": payload.crawler_id,
        "received": len(payload.urls),
        "created": created_count,
        "duplicates": duplicate_count,
        "invalid": invalid_count,
        "items": items,
    }


@router.get("")
def list_urls(
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=200),
    search: str | None = None,
    crawler_id: str | None = None,
    status: str | None = None,
    category_hint: str | None = None,
    session: Session = Depends(get_db),
) -> dict:
    statement = select(CollectedUrl)
    if search:
        statement = statement.where(
            CollectedUrl.original_url.ilike(f"%{search}%")
            | CollectedUrl.normalized_url.ilike(f"%{search}%")
        )
    if crawler_id:
        statement = statement.where(CollectedUrl.crawler_id == crawler_id)
    if status:
        statement = statement.where(CollectedUrl.status == status)
    if category_hint:
        statement = statement.where(CollectedUrl.category_hint == category_hint)

    statement = statement.order_by(CollectedUrl.discovered_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size)
    records = session.scalars(statement).all()

    return {
        "page": page,
        "page_size": page_size,
        "items": [
            {
                "id": item.id,
                "original_url": item.original_url,
                "normalized_url": item.normalized_url,
                "domain": item.domain,
                "source_url": item.source_url,
                "crawler_id": item.crawler_id,
                "discovered_at": item.discovered_at.isoformat(),
                "category_hint": item.category_hint,
                "status": item.status,
                "batch_id": item.batch_id,
            }
            for item in records
        ],
    }
