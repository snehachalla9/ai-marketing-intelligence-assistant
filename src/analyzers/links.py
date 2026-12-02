from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup


def extract_internal_links(
    html: str,
    page_url: str,
) -> list[dict]:
    """
    Extract internal links from an HTML page.

    Returns each internal link with its source URL,
    target URL and anchor text.
    """

    soup = BeautifulSoup(html, "html.parser")

    base_domain = urlsplit(page_url).netloc.lower()

    internal_links = []
    visited = set()

    for tag in soup.find_all("a", href=True):

        href = tag.get("href", "").strip()

        if not href:
            continue

        # Ignore non-web links.
        if href.startswith((
            "#",
            "mailto:",
            "tel:",
            "javascript:",
            "data:",
        )):
            continue

        absolute_url = urljoin(page_url, href)

        parsed_url = urlsplit(absolute_url)

        # Only accept HTTP and HTTPS links.
        if parsed_url.scheme not in {"http", "https"}:
            continue

        # Check whether the link belongs to the same domain.
        if parsed_url.netloc.lower() != base_domain:
            continue

        # Remove fragments.
        clean_url = parsed_url._replace(
            fragment=""
        ).geturl()

        if clean_url in visited:
            continue

        visited.add(clean_url)

        internal_links.append({
            "source_url": page_url,
            "target_url": clean_url,
            "anchor_text": tag.get_text(
                " ",
                strip=True,
            ),
        })

    return internal_links