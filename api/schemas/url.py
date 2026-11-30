from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DiscoveredURL(BaseModel):
    model_config = ConfigDict(extra="forbid")

    url: str = Field(min_length=1, max_length=3000)
    source_url: str | None = Field(default=None, max_length=3000)
    category_hint: str = Field(default="unknown", max_length=100)


class URLSubmission(BaseModel):
    model_config = ConfigDict(extra="forbid")

    crawler_id: str = Field(min_length=1, max_length=100)
    urls: list[DiscoveredURL] = Field(min_length=1, max_length=500)


class SubmittedURL(BaseModel):
    id: int
    original_url: str
    normalized_url: str
    created: bool
