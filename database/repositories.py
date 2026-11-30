from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from database.models import CollectedUrl, CrawlerInstance


def register_crawler(session: Session, crawler_id: str) -> None:
    statement = insert(CrawlerInstance).values(
        crawler_name=crawler_id,
        member_identifier=crawler_id,
        status="active",
    )
    statement = statement.on_conflict_do_update(
        index_elements=["crawler_name"],
        set_={"last_seen_at": __import__("sqlalchemy").func.now(), "status": "active"},
    )
    session.execute(statement)


def insert_discovered_url(
    session: Session,
    *,
    original_url: str,
    normalized_url: str,
    domain: str,
    source_url: str | None,
    crawler_id: str,
    category_hint: str,
) -> tuple[int, bool]:
    values = {
        "original_url": original_url,
        "normalized_url": normalized_url,
        "domain": domain,
        "source_url": source_url,
        "crawler_id": crawler_id,
        "category_hint": category_hint,
        "status": "pending",
    }
    statement = insert(CollectedUrl).values(**values)
    statement = statement.on_conflict_do_nothing(index_elements=["normalized_url"]).returning(
        CollectedUrl.id
    )
    inserted_id = session.execute(statement).scalar_one_or_none()
    if inserted_id is not None:
        return inserted_id, True

    existing_id = session.scalar(
        select(CollectedUrl.id).where(CollectedUrl.normalized_url == normalized_url)
    )
    if existing_id is None:
        raise RuntimeError("Duplicate insertion did not return an existing URL")
    return existing_id, False


def update_crawler_submission_counts(
    session: Session,
    crawler_id: str,
    duplicate_count: int,
    invalid_count: int,
) -> None:
    crawler = session.scalar(
        select(CrawlerInstance).where(CrawlerInstance.crawler_name == crawler_id)
    )
    if crawler is not None:
        crawler.duplicate_count = crawler.duplicate_count + duplicate_count
        crawler.invalid_url_count = crawler.invalid_url_count + invalid_count
