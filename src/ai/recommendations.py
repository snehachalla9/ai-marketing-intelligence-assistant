
import json
import logging

from groq import AsyncGroq

from src.config import (
    AI_RECOMMENDATIONS_ENABLED,
    GROQ_API_KEY,
    GROQ_MODEL,
)

logger = logging.getLogger(__name__)


def build_fallback_recommendations(metrics: dict) -> list[str]:
    """
    Generate basic recommendations using measured SEO metrics.
    """

    recommendations = []

    suggestions = {
        "metadata": (
            "Review page titles and meta descriptions. "
            "Keep titles between 30 and 60 characters and "
            "descriptions between 70 and 160 characters."
        ),
        "broken_links": (
            "Fix broken internal links and update links pointing "
            "to pages that return HTTP 4xx or 5xx responses."
        ),
        "headings": (
            "Review heading structure and ensure each page has "
            "one meaningful H1 heading."
        ),
        "images": (
            "Review images and add meaningful alt text where "
            "appropriate. Decorative images may use empty alt text."
        ),
        "structured_data": (
            "Consider adding valid Schema.org JSON-LD structured "
            "data relevant to your website."
        ),
    }

    for metric_name, suggestion in suggestions.items():
        metric = metrics.get(metric_name, {})

        if metric and metric.get("percentage", 100) < 100:
            recommendations.append(suggestion)

    return recommendations[:5]


async def generate_recommendations(audit_data: dict) -> dict:
    """
    Generate prioritized SEO recommendations using Groq.

    The crawler and Python scoring engine calculate all SEO metrics.
    The LLM only generates recommendations based on those findings.
    """

    metrics = audit_data.get("metrics", {})

    # Step 1: Do not generate recommendations without crawl evidence.
    pages_crawled = audit_data.get("pages_crawled")

    if pages_crawled == 0:
        return {
            "status": "needs_review",
            "recommendations": [
                (
                    "No pages were successfully crawled. "
                    "Try a publicly accessible website that does not "
                    "require authentication."
                )
            ],
            "message": (
                "SEO recommendations require at least one "
                "successfully crawled page."
            ),
        }

    # Step 2: Prepare fallback recommendations.
    fallback = build_fallback_recommendations(metrics)

    # Step 3: Check whether AI is enabled.
    if not AI_RECOMMENDATIONS_ENABLED:
        return {
            "status": "disabled",
            "recommendations": fallback,
            "message": "AI recommendations are disabled.",
        }

    # Step 4: Check API key.
    if not GROQ_API_KEY:
        return {
            "status": "unavailable",
            "recommendations": fallback,
            "message": "Groq API key is not configured.",
        }

    # Step 5: Prepare audit information for the LLM.
    # Never send raw HTML or private page content.
    audit_summary = {
        "overall_score": audit_data.get("overall_score"),
        "max_score": audit_data.get("max_score"),
        "pages_crawled": pages_crawled,
        "metrics": metrics,
    }

    prompt = f"""
You are an experienced technical SEO audit assistant.

Analyze the following website audit results:

{json.dumps(audit_summary, indent=2)}

Instructions:
1. Provide 3 to 5 practical SEO recommendations.
2. Prioritize the most important problems first.
3. Explain what action the website owner should take.
4. Use only the supplied audit findings.
5. Never invent measurements or change SEO scores.
6. Do not claim that improvements guarantee higher rankings.
7. Do not recommend fixing a metric that already passed.
8. Keep recommendations concise and understandable.

Return valid JSON in exactly this format:

{{
    "recommendations": [
        "First recommendation",
        "Second recommendation",
        "Third recommendation"
    ]
}}
"""

    # Step 6: Call Groq.
    try:
        client = AsyncGroq(
            api_key=GROQ_API_KEY,
            timeout=30.0,
            max_retries=1,
        )

        async with client:
            completion = await client.chat.completions.create(
                model=GROQ_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a concise, evidence-based "
                            "technical SEO recommendation assistant. "
                            "Return only valid JSON."
                        ),
                    },
                    {
                        "role": "user",
                        "content": prompt,
                    },
                ],
                temperature=0.2,
                response_format={"type": "json_object"},
            )

        # Step 7: Validate the AI response.
        content = completion.choices[0].message.content

        if not content:
            raise ValueError("Groq returned an empty response.")

        result = json.loads(content)

        recommendations = result.get("recommendations")

        if not isinstance(recommendations, list):
            raise TypeError(
                "Groq response does not contain a recommendations list."
                )

        recommendations = [
            item.strip()
            for item in recommendations
            if isinstance(item, str) and item.strip()
        ]

        if not recommendations:
            raise ValueError(
                "Groq returned no valid recommendations."
            )

        return {
            "status": "generated",
            "recommendations": recommendations[:5],
            "message": "Recommendations generated successfully.",
        }

    except Exception as exc:
        logger.exception(
            "Groq recommendation generation failed: %s",
            type(exc).__name__,
        )

        return {
            "status": "fallback",
            "recommendations": fallback,
            "message": (
                "AI recommendations could not be generated. "
                "Basic recommendations are shown instead."
            ),
        }
