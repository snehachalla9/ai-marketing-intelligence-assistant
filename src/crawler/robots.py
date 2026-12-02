from urllib.parse import urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser

import httpx

from src.crawler.fetcher import (
    USER_AGENT,
    validate_public_dns,
)

ROBOTS_TIMEOUT = 10
MAX_ROBOTS_BYTES = 512 * 1024


def make_parser(robots_url: str, lines: list[str]) -> RobotFileParser:
    """Create a robots.txt parser from text lines."""
    parser = RobotFileParser()
    parser.set_url(robots_url)
    parser.parse(lines)
    return parser


def disallow_all(robots_url: str) -> RobotFileParser:
    """Create rules that prevent the crawler from visiting pages."""
    return make_parser(
        robots_url,
        [
            "User-agent: *",
            "Disallow: /",
        ],
    )


def allow_all(robots_url: str) -> RobotFileParser:
    """Create rules that allow the crawler to visit pages."""
    return make_parser(
        robots_url,
        [
            "User-agent: *",
            "Allow: /",
        ],
    )


async def get_robots_parser(base_url: str) -> RobotFileParser:
    """
    Download and parse robots.txt for a website.

    A missing robots.txt file means crawling is allowed.
    Server errors and inaccessible robots.txt files are treated
    conservatively: crawling is disallowed.
    """
    parts = urlsplit(base_url)

    robots_url = urlunsplit(
        (
            parts.scheme,
            parts.netloc,
            "/robots.txt",
            "",
            "",
        )
    )

    hostname = parts.hostname

    if not hostname:
        return disallow_all(robots_url)

    try:
        await validate_public_dns(hostname)

        timeout = httpx.Timeout(ROBOTS_TIMEOUT)

        async with httpx.AsyncClient(
            timeout=timeout,
            follow_redirects=False,
            trust_env=False,
            headers={"User-Agent": USER_AGENT},
        ) as client, client.stream("GET", robots_url) as response:

            # No robots.txt file: crawling is allowed.
            if response.status_code == 404:
                return allow_all(robots_url)

            # Access forbidden or server error: do not crawl.
            if response.status_code in {401, 403}:
                return disallow_all(robots_url)

            if response.status_code >= 500:
                return disallow_all(robots_url)

            # Do not follow redirects to an unverified destination.
            if response.status_code >= 300:
                return disallow_all(robots_url)

            chunks = []
            total_size = 0

            async for chunk in response.aiter_bytes():
                total_size += len(chunk)

                if total_size > MAX_ROBOTS_BYTES:
                    return disallow_all(robots_url)

                chunks.append(chunk)

            content = b"".join(chunks).decode(
                response.encoding or "utf-8",
                errors="replace",
            )

            return make_parser(
                robots_url,
                content.splitlines(),
            )

    except (httpx.HTTPError, OSError, ValueError):
        return disallow_all(robots_url)


def is_allowed(
    parser: RobotFileParser,
    url: str,
) -> bool:
    """Check whether our crawler may visit a URL."""
    return parser.can_fetch(USER_AGENT, url)
