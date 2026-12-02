
from fastapi import APIRouter, HTTPException

from src.ai.recommendations import generate_recommendations
from src.crawler.engine import crawl_website
from src.crawler.url_policy import URLValidationError
from src.models.schemas import AuditRequest, AuditResponse
from src.scoring.score import score_website

router = APIRouter(prefix="/api", tags=["SEO Audit"])


@router.post("/audit", response_model=AuditResponse)
async def audit_website(request: AuditRequest):
    """
    Crawl a website, calculate SEO metrics, and generate
    AI-powered recommendations.
    """

    try:
        # Step 1: Crawl the submitted website.
        crawl_result = await crawl_website(str(request.url))

        # Step 2: Calculate SEO score using Python.
        score_result = score_website(crawl_result)

        # Step 3: Generate recommendations using Groq.
        # AI failure must not prevent the SEO audit.
        ai_recommendations = await generate_recommendations(
            {
                **crawl_result,
                **score_result,
            }
        )

        # Step 4: Remove raw HTML from the public API response.
        sanitized_pages = []

        for page in crawl_result.get("pages", []):
            page_summary = {
                key: value
                for key, value in page.items()
                if key != "html"
            }
            sanitized_pages.append(page_summary)

        # Step 5: Combine all results.
        response = {
            **crawl_result,
            **score_result,
            "pages": sanitized_pages,
            "ai_recommendations": ai_recommendations,
        }

        return response

    except URLValidationError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while auditing the website.",
        ) from exc
