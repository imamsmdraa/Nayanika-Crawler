from datetime import datetime
from typing import Optional

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class CollectedUrl(Base):
    __tablename__ = "collected_urls"
    __table_args__ = (
        UniqueConstraint("normalized_url", name="uq_collected_urls_normalized_url"),
        CheckConstraint("length(normalized_url) > 0", name="ck_collected_urls_normalized_url"),
        Index("ix_collected_urls_status_batch", "status", "batch_id"),
        Index("ix_collected_urls_domain", "domain"),
        Index("ix_collected_urls_crawler_id", "crawler_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    original_url: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_url: Mapped[str] = mapped_column(Text, nullable=False)
    domain: Mapped[str] = mapped_column(String(253), nullable=False)
    source_url: Mapped[Optional[str]] = mapped_column(Text)
    crawler_id: Mapped[str] = mapped_column(String(100), nullable=False)
    discovered_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    category_hint: Mapped[str] = mapped_column(String(100), nullable=False, default="unknown")
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="pending")
    batch_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("batches.id", ondelete="SET NULL"), index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    batch: Mapped[Optional["Batch"]] = relationship(back_populates="urls")
    verification_records: Mapped[list["VerificationRecord"]] = relationship(
        back_populates="collected_url", cascade="all, delete-orphan"
    )
    submissions: Mapped[list["Submission"]] = relationship(
        back_populates="collected_url", cascade="all, delete-orphan"
    )


class Batch(Base):
    __tablename__ = "batches"
    __table_args__ = (
        UniqueConstraint("batch_number", name="uq_batches_batch_number"),
        CheckConstraint("total_urls >= 0", name="ck_batches_total_urls"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    batch_number: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="collecting")
    total_urls: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    processing_started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    export_path: Mapped[Optional[str]] = mapped_column(Text)

    urls: Mapped[list[CollectedUrl]] = relationship(back_populates="batch")


class CrawlerInstance(Base):
    __tablename__ = "crawler_instances"
    __table_args__ = (
        UniqueConstraint("crawler_name", name="uq_crawler_instances_crawler_name"),
        Index("ix_crawler_instances_member_identifier", "member_identifier"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    crawler_name: Mapped[str] = mapped_column(String(100), nullable=False)
    member_identifier: Mapped[str] = mapped_column(String(100), nullable=False)
    last_seen_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="active")
    duplicate_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    invalid_url_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)


class VerificationRecord(Base):
    __tablename__ = "verification_records"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    collected_url_id: Mapped[int] = mapped_column(
        ForeignKey("collected_urls.id", ondelete="CASCADE"), nullable=False, index=True
    )
    verification_status: Mapped[str] = mapped_column(String(50), nullable=False, default="pending")
    category: Mapped[Optional[str]] = mapped_column(String(100))
    evidence_summary: Mapped[Optional[str]] = mapped_column(Text)
    reviewer: Mapped[Optional[str]] = mapped_column(String(100))
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    notes: Mapped[Optional[str]] = mapped_column(Text)

    collected_url: Mapped[CollectedUrl] = relationship(back_populates="verification_records")


class Submission(Base):
    __tablename__ = "submissions"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    collected_url_id: Mapped[int] = mapped_column(
        ForeignKey("collected_urls.id", ondelete="CASCADE"), nullable=False, index=True
    )
    submission_status: Mapped[str] = mapped_column(
        String(50), nullable=False, default="queued"
    )
    submitted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    result: Mapped[Optional[str]] = mapped_column(Text)
    notes: Mapped[Optional[str]] = mapped_column(Text)

    collected_url: Mapped[CollectedUrl] = relationship(back_populates="submissions")
