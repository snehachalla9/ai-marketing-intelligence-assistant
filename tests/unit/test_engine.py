
import pytest

from src.crawler.engine import crawl_website


@pytest.fixture(autouse=True)
def mock_broken_link_checker(monkeypatch):
    async def fake_check_internal_links(internal_links):
        return []

    monkeypatch.setattr(
        "src.crawler.engine.check_internal_links",
        fake_check_internal_links,
    )


@pytest.mark.anyio
async def test_crawl_respects_page_limit(monkeypatch):
    async def fake_robots(url):
        return None

    def fake_is_allowed(parser, url):
        return True

    async def fake_fetch(url):
        return {
            "url": url,
            "status_code": 200,
            "content_type": "text/html",
            "html": """
                <html>
                    <head><title>Test Page</title></head>
                    <body>
                        <a href="/page2">Page 2</a>
                        <a href="/page3">Page 3</a>
                    </body>
                </html>
            """,
        }

    monkeypatch.setattr("src.crawler.engine.get_robots_parser", fake_robots)
    monkeypatch.setattr("src.crawler.engine.is_allowed", fake_is_allowed)
    monkeypatch.setattr("src.crawler.engine.fetch_html", fake_fetch)

    result = await crawl_website("https://example.com", max_pages=2)

    assert result["pages_crawled"] == 2
    assert result["max_pages"] == 2


@pytest.mark.anyio
async def test_crawl_avoids_duplicate_pages(monkeypatch):
    fetched_urls = []

    async def fake_robots(url):
        return None

    def fake_is_allowed(parser, url):
        return True

    async def fake_fetch(url):
        fetched_urls.append(url)

        return {
            "url": url,
            "status_code": 200,
            "content_type": "text/html",
            "html": """
                <html>
                    <body>
                        <a href="/page2">Page 2</a>
                        <a href="/page2">Page 2 again</a>
                    </body>
                </html>
            """,
        }

    monkeypatch.setattr("src.crawler.engine.get_robots_parser", fake_robots)
    monkeypatch.setattr("src.crawler.engine.is_allowed", fake_is_allowed)
    monkeypatch.setattr("src.crawler.engine.fetch_html", fake_fetch)

    result = await crawl_website("https://example.com", max_pages=5)

    assert result["pages_crawled"] == 2
    assert len(fetched_urls) == 2
    assert len(set(fetched_urls)) == 2


@pytest.mark.anyio
async def test_crawl_disallowed_page_is_not_fetched(monkeypatch):
    fetched_urls = []

    async def fake_robots(url):
        return None

    def fake_is_allowed(parser, url):
        return url == "https://example.com/"

    async def fake_fetch(url):
        fetched_urls.append(url)

        return {
            "url": url,
            "status_code": 200,
            "content_type": "text/html",
            "html": """
                <html>
                    <body>
                        <a href="/blocked">Blocked page</a>
                    </body>
                </html>
            """,
        }

    monkeypatch.setattr("src.crawler.engine.get_robots_parser", fake_robots)
    monkeypatch.setattr("src.crawler.engine.is_allowed", fake_is_allowed)
    monkeypatch.setattr("src.crawler.engine.fetch_html", fake_fetch)

    result = await crawl_website("https://example.com", max_pages=5)

    assert fetched_urls == ["https://example.com/"]
    assert result["pages_crawled"] == 1
    assert len(result["errors"]) == 1
    assert "robots.txt" in result["errors"][0]["error"]


@pytest.mark.anyio
async def test_crawl_records_fetch_errors(monkeypatch):
    from src.crawler.fetcher import FetchError

    async def fake_robots(url):
        return None

    def fake_is_allowed(parser, url):
        return True

    async def fake_fetch(url):
        raise FetchError("Page could not be fetched")

    monkeypatch.setattr("src.crawler.engine.get_robots_parser", fake_robots)
    monkeypatch.setattr("src.crawler.engine.is_allowed", fake_is_allowed)
    monkeypatch.setattr("src.crawler.engine.fetch_html", fake_fetch)

    result = await crawl_website("https://example.com", max_pages=5)

    assert result["pages_crawled"] == 0
    assert len(result["errors"]) == 1
    assert "could not be fetched" in result["errors"][0]["error"]


@pytest.mark.anyio
async def test_crawl_returns_metadata(monkeypatch):
    async def fake_robots(url):
        return None

    def fake_is_allowed(parser, url):
        return True

    async def fake_fetch(url):
        return {
            "url": url,
            "status_code": 200,
            "content_type": "text/html",
            "html": """
                <html>
                    <head>
                        <title>This is a sample SEO title for testing</title>
                        <meta name="description"
                              content="This is a sample description that is long enough for testing metadata analysis.">
                    </head>
                    <body></body>
                </html>
            """,
        }

    monkeypatch.setattr("src.crawler.engine.get_robots_parser", fake_robots)
    monkeypatch.setattr("src.crawler.engine.is_allowed", fake_is_allowed)
    monkeypatch.setattr("src.crawler.engine.fetch_html", fake_fetch)

    result = await crawl_website("https://example.com", max_pages=1)

    assert result["pages_crawled"] == 1
    assert "metadata" in result["pages"][0]
    assert result["pages"][0]["metadata"]["title"]["value"] == (
        "This is a sample SEO title for testing"
    )

@pytest.mark.anyio
async def test_crawl_does_not_fetch_redirected_page_twice(monkeypatch):
    fetched_urls = []

    async def fake_robots(url):
        return None

    def fake_is_allowed(parser, url):
        return True

    async def fake_fetch(url):
        fetched_urls.append(url)

        return {
            "url": "https://example.com/in",
            "status_code": 200,
            "content_type": "text/html",
            "html": """
                <html>
                    <head>
                        <title>Example website SEO title</title>
                        <meta name="description"
                              content="A sufficiently long example description for testing.">
                    </head>
                    <body>
                        <a href="https://example.com/in">Home</a>
                    </body>
                </html>
            """,
        }

    monkeypatch.setattr(
        "src.crawler.engine.get_robots_parser", fake_robots
    )
    monkeypatch.setattr(
        "src.crawler.engine.is_allowed", fake_is_allowed
    )
    monkeypatch.setattr(
        "src.crawler.engine.fetch_html", fake_fetch
    )

    result = await crawl_website(
        "https://example.com/",
        max_pages=5,
    )

    assert fetched_urls == ["https://example.com/"]
    assert result["pages_crawled"] == 1
    assert result["pages"][0]["url"] == "https://example.com/in"

