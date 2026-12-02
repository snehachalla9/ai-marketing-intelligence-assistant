
import asyncio
from urllib.parse import urljoin

import httpx

from src.crawler.fetcher import USER_AGENT, validate_public_dns
from src.crawler.url_policy import normalize_url

REQUEST_TIMEOUT = 10
MAX_REDIRECTS = 5
MAX_CONCURRENT_LINK_CHECKS = 10

REDIRECT_STATUS_CODES = {301, 302, 303, 307, 308}


async def check_single_link(
    client: httpx.AsyncClient,
    url: str,
) -> dict:
    """Check a link, validating every redirect destination."""

    current_url = url

    try:
        current_url = normalize_url(current_url)

        for redirect_count in range(MAX_REDIRECTS + 1):

            # Validate hostname before every HTTP request.
            hostname = httpx.URL(current_url).host

            if not hostname:
                raise ValueError(
                    "URL does not contain a valid hostname."
                )

            await validate_public_dns(hostname)

            response = await client.get(
                current_url,
                follow_redirects=False,
            )

            status_code = response.status_code

            # Handle redirects manually.
            if status_code in REDIRECT_STATUS_CODES:

                location = response.headers.get("Location")

                if not location:
                    return {
                        "target_url": url,
                        "final_url": current_url,
                        "status_code": status_code,
                        "is_broken": True,
                        "error": (
                            "Redirect response has no Location header."
                        ),
                    }

                if redirect_count >= MAX_REDIRECTS:
                    return {
                        "target_url": url,
                        "final_url": current_url,
                        "status_code": status_code,
                        "is_broken": True,
                        "error": "Maximum redirect limit exceeded.",
                    }

                # Resolve relative redirect URLs.
                redirect_url = urljoin(current_url, location)

                # Validate and normalize the next destination.
                current_url = normalize_url(redirect_url)

                continue

            return {
                "target_url": url,
                "final_url": current_url,
                "status_code": status_code,
                "is_broken": 400 <= status_code <= 599,
                "error": None,
            }

    except (httpx.HTTPError, ValueError, OSError) as exc:
        return {
            "target_url": url,
            "final_url": current_url,
            "status_code": None,
            "is_broken": True,
            "error": str(exc),
        }


async def check_internal_links(
    internal_links: list[dict],
) -> list[dict]:
    """
    Check internal links concurrently.

    A semaphore limits the number of simultaneous requests
    to avoid overwhelming the target website.
    """

    if not internal_links:
        return []

    timeout = httpx.Timeout(REQUEST_TIMEOUT)

    limits = httpx.Limits(
        max_connections=MAX_CONCURRENT_LINK_CHECKS,
        max_keepalive_connections=MAX_CONCURRENT_LINK_CHECKS,
    )

    semaphore = asyncio.Semaphore(
        MAX_CONCURRENT_LINK_CHECKS
    )

    async with httpx.AsyncClient(
        timeout=timeout,
        limits=limits,
        follow_redirects=False,
        trust_env=False,
        headers={"User-Agent": USER_AGENT},
    ) as client:

        async def check_one(link: dict) -> dict:
            async with semaphore:

                result = await check_single_link(
                    client,
                    link["target_url"],
                )

                result["source_url"] = link["source_url"]
                result["anchor_text"] = link["anchor_text"]

                return result

        # Run checks concurrently, while respecting the semaphore.
        results = await asyncio.gather(
            *(check_one(link) for link in internal_links)
        )

        return results
