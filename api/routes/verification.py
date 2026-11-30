from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from database.connection import get_db
from database.models import CollectedUrl, VerificationRecord


router = APIRouter(prefix="/api/v1", tags=["verification"])


class VerificationUpdate(BaseModel):
    verification_status: str = Field(pattern="^(pending|verified|rejected|needs_review)$")
    category: str | None = Field(default=None, max_length=100)
    evidence_summary: str | None = None
    reviewer: str | None = Field(default=None, max_length=100)
    notes: str | None = None


class SubmissionCreate(BaseModel):
    collected_url_id: int
    notes: str | None = None


@router.post("/urls/{url_id}/verification")
def update_verification(
    url_id: int,
    payload: VerificationUpdate,
    session: Session = Depends(get_db),
) -> dict:
    url = session.get(CollectedUrl, url_id)
    if url is None:
        raise HTTPException(status_code=404, detail="Collected URL not found")
    record = VerificationRecord(
        collected_url_id=url_id,
        verification_status=payload.verification_status,
        category=payload.category,
        evidence_summary=payload.evidence_summary,
        reviewer=payload.reviewer,
        reviewed_at=datetime.now(timezone.utc),
        notes=payload.notes,
    )
    session.add(record)
    session.commit()
    session.refresh(record)
    return {
        "id": record.id,
        "collected_url_id": record.collected_url_id,
        "verification_status": record.verification_status,
        "category": record.category,
        "reviewer": record.reviewer,
    }


@router.get("/verification")
def list_verification(session: Session = Depends(get_db)) -> list[dict]:
    records = session.scalars(
        select(VerificationRecord)
        .order_by(VerificationRecord.reviewed_at.desc().nulls_last())
    ).all()
    return [
        {
            "id": record.id,
            "collected_url_id": record.collected_url_id,
            "verification_status": record.verification_status,
            "category": record.category,
            "evidence_summary": record.evidence_summary,
            "reviewer": record.reviewer,
            "reviewed_at": (
                record.reviewed_at.isoformat() if record.reviewed_at else None
            ),
            "notes": record.notes,
        }
        for record in records
    ]


@router.post("/submissions")
def queue_submission(
    payload: SubmissionCreate,
    session: Session = Depends(get_db),
) -> dict:
    from database.models import Submission

    url = session.get(CollectedUrl, payload.collected_url_id)
    if url is None:
        raise HTTPException(status_code=404, detail="Collected URL not found")
    submission = Submission(
        collected_url_id=url.id,
        submission_status="queued",
        notes=payload.notes,
    )
    session.add(submission)
    session.commit()
    session.refresh(submission)
    return {
        "id": submission.id,
        "collected_url_id": submission.collected_url_id,
        "submission_status": submission.submission_status,
    }
