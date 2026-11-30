from pathlib import Path

from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from database.connection import get_db
from database.models import Batch, CollectedUrl, CrawlerInstance, VerificationRecord


router = APIRouter(tags=["dashboard"])
TEMPLATE = Path(__file__).resolve().parent.parent / "static" / "index.html"


@router.get("/", response_class=HTMLResponse, include_in_schema=False)
def dashboard() -> HTMLResponse:
    return HTMLResponse(TEMPLATE.read_text(encoding="utf-8"))


@router.get("/api/v1/dashboard/stats")
def dashboard_stats(session: Session = Depends(get_db)) -> dict[str, int]:
    total = session.scalar(select(func.count()).select_from(CollectedUrl)) or 0
    pending = session.scalar(
        select(func.count()).select_from(CollectedUrl).where(CollectedUrl.status == "pending")
    ) or 0
    batches = session.scalar(select(func.count()).select_from(Batch)) or 0
    crawlers = session.scalar(select(func.count()).select_from(CrawlerInstance)) or 0

    pending_verification = session.scalar(
        select(func.count())
        .select_from(VerificationRecord)
        .where(VerificationRecord.verification_status.in_(["pending", "needs_review"]))
    ) or 0
    verified = session.scalar(
        select(func.count())
        .select_from(VerificationRecord)
        .where(VerificationRecord.verification_status == "verified")
    ) or 0
    rejected = session.scalar(
        select(func.count())
        .select_from(VerificationRecord)
        .where(VerificationRecord.verification_status == "rejected")
    ) or 0
    duplicate_attempts = session.scalar(
        select(func.coalesce(func.sum(CrawlerInstance.duplicate_count), 0))
    ) or 0
    invalid_urls = session.scalar(
        select(func.coalesce(func.sum(CrawlerInstance.invalid_url_count), 0))
    ) or 0

    return {
        "total_urls": total,
        "pending_urls": pending,
        "total_batches": batches,
        "crawler_instances": crawlers,
        "pending_verification": pending_verification,
        "verified_findings": verified,
        "rejected_findings": rejected,
        "duplicate_attempts": duplicate_attempts,
        "invalid_urls": invalid_urls,
    }
