from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, HttpUrl, field_validator, model_validator


class SourceIngestRequest(BaseModel):
    provider_slug: str = Field(min_length=2, max_length=80, pattern=r"^[a-z0-9-]+$")
    source_url: HttpUrl
    source_title: str = Field(min_length=3, max_length=300)
    content_type: Literal["text/plain", "text/html"] = "text/plain"
    content: str = Field(min_length=1, max_length=2_000_000)
    retrieved_at: datetime | None = None

    @model_validator(mode="after")
    def require_https_source(self):
        if self.source_url.scheme != "https":
            raise ValueError("Source URL must use HTTPS")
        return self

    @field_validator("content")
    @classmethod
    def reject_blank_content(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Source content cannot be blank")
        return value


class ProviderResponse(BaseModel):
    slug: str
    name: str
    website_url: str
    ingestion_mode: str
    automated_crawling_enabled: bool


class IngestResponse(BaseModel):
    document_id: str
    provider_slug: str
    source_url: str
    content_sha256: str
    version_number: int
    is_current: bool
    character_count: int
    candidate_count: int
    verification_status: str
    retrieved_at: datetime
