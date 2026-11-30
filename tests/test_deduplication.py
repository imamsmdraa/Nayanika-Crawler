from sqlalchemy import text

from database.connection import engine


def test_normalized_url_unique_constraint_exists() -> None:
    with engine.connect() as connection:
        result = connection.execute(text(
            "SELECT 1 FROM pg_constraint "
            "WHERE conname = 'uq_collected_urls_normalized_url'"
        ))
        assert result.scalar_one_or_none() == 1
