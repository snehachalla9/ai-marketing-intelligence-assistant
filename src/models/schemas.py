
from pydantic import BaseModel, Field, HttpUrl


class AuditRequest(BaseModel):
    url: HttpUrl = Field(
        ...,
        description="Website URL to audit",
        examples=["https://example.com"],
    )


class AuditResponse(BaseModel):
    start_url: str
    pages_crawled: int
    max_pages: int
    total_internal_links: int
    total_broken_links: int
    overall_score: int
    max_score: int
    metrics: dict
    pages: list[dict]
    errors: list[dict]
    ai_recommendations: dict
