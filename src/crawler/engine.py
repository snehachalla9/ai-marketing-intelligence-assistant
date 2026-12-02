
from collections import deque
from urllib.parse import urlsplit

from src.analyzers.broken_links import check_internal_links
from src.analyzers.headings import analyze_headings
from src.analyzers.images import analyze_images
from src.analyzers.links import extract_internal_links
from src.analyzers.metadata import analyze_metadata
from src.analyzers.structured_data import analyze_structured_data
from src.crawler.fetcher import FetchError, fetch_html
from src.crawler.robots import get_robots_parser, is_allowed
from src.crawler.url_policy import normalize_url

DEFAULT_MAX_PAGES = 10


async def crawl_website(
    start_url: str,
    max_pages: int = DEFAULT_MAX_PAGES,
) -> dict:

    # Validate maximum number of pages
    if not isinstance(max_pages, int) or isinstance(max_pages, bool):
        raise TypeError("max_pages must be an integer.")

    if max_pages < 1:
        raise TypeError("max_pages must be an integer greater than zero.")

    # Normalize starting URL
    normalized_start = normalize_url(start_url)

    start_domain = urlsplit(normalized_start).netloc.lower()

    # Fetch robots.txt rules
    robots_parser = await get_robots_parser(normalized_start)

    # Initialize BFS crawler
    queue = deque([normalized_start])
    discovered = {normalized_start}

    # Track final URLs after redirects to prevent duplicate pages
    crawled_urls = set()

    pages = []
    errors = []

    # Crawl pages until queue is empty or page limit is reached
    while queue and len(pages) < max_pages:

        current_url = queue.popleft()

        # Respect robots.txt rules
        if not is_allowed(robots_parser, current_url):
            errors.append({
                "url": current_url,
                "error": "Page disallowed by robots.txt.",
            })
            continue

        # Fetch page HTML
        try:
            page_data = await fetch_html(current_url)

        except FetchError as exc:
            errors.append({
                "url": current_url,
                "error": str(exc),
            })
            continue

        # Normalize the final URL after redirects
        final_url = normalize_url(page_data["url"])

        # Skip pages that have already been crawled through another URL
        if final_url in crawled_urls:
            continue

        crawled_urls.add(final_url)
        discovered.add(final_url)

        html = page_data["html"]

        # Extract internal links
        internal_links = extract_internal_links(
            html,
            final_url,
        )

        # Check internal links for broken responses
        link_results = await check_internal_links(internal_links)

        broken_links = [
            link for link in link_results
            if link["is_broken"]
        ]

        # Analyze title and meta description
        metadata = analyze_metadata(html)

        # Analyze H1 heading structure
        headings = analyze_headings(html)

        # Analyze image alt-text coverage
        images = analyze_images(html)

        # Analyze JSON-LD structured data
        structured_data = analyze_structured_data(html)

        # Store page analysis results
        pages.append({
            "url": final_url,
            "status_code": page_data["status_code"],
            "content_type": page_data["content_type"],
            "html": html,
            "internal_links": internal_links,
            "metadata": metadata,
            "headings": headings,
            "images": images,
            "structured_data": structured_data,
            "broken_links": broken_links,
            "broken_link_count": len(broken_links),
        })

        # Discover new internal pages
        for link in internal_links:

            target_url = normalize_url(link["target_url"])

            target_domain = urlsplit(target_url).netloc.lower()

            if target_domain != start_domain:
                continue

            if target_url in discovered:
                continue

            discovered.add(target_url)
            queue.append(target_url)

    # Calculate crawl-level statistics
    total_internal_links = sum(
        len(page["internal_links"])
        for page in pages
    )

    total_broken_links = sum(
        page["broken_link_count"]
        for page in pages
    )

    return {
        "start_url": normalized_start,
        "pages_crawled": len(pages),
        "max_pages": max_pages,
        "total_internal_links": total_internal_links,
        "total_broken_links": total_broken_links,
        "pages": pages,
        "errors": errors,
    }
