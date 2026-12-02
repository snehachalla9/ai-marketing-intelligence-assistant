
import asyncio

import httpx
import pytest
import respx

from src.crawler import fetcher
from src.crawler.fetcher import FetchError, fetch_html


async def allow_public_dns(hostname):
    """Mock DNS validation so tests don't depend on real DNS."""
    return


def test_successful_html_fetch(monkeypatch):
    monkeypatch.setattr(
        fetcher, "validate_public_dns", allow_public_dns
    )

    with respx.mock:
        respx.get("https://example.com/").mock(
            return_value=httpx.Response(
                200,
                text="<html><title>Example</title></html>",
                headers={"content-type": "text/html"},
            )
        )

        result = asyncio.run(fetch_html("https://example.com"))

    assert result["status_code"] == 200
    assert "<title>Example</title>" in result["html"]
    assert result["content_type"].startswith("text/html")


def test_http_404_rejected(monkeypatch):
    monkeypatch.setattr(
        fetcher, "validate_public_dns", allow_public_dns
    )

    with respx.mock:
        respx.get("https://example.com/").mock(
            return_value=httpx.Response(404)
        )

        with pytest.raises(FetchError, match="HTTP 404"):
            asyncio.run(fetch_html("https://example.com"))


def test_non_html_response_rejected(monkeypatch):
    monkeypatch.setattr(
        fetcher, "validate_public_dns", allow_public_dns
    )

    with respx.mock:
        respx.get("https://example.com/").mock(
            return_value=httpx.Response(
                200,
                content=b"some image data",
                headers={"content-type": "image/png"},
            )
        )

        with pytest.raises(FetchError, match="HTML"):
            asyncio.run(fetch_html("https://example.com"))


def test_unsafe_redirect_rejected(monkeypatch):
    monkeypatch.setattr(
        fetcher, "validate_public_dns", allow_public_dns
    )

    with respx.mock:
        respx.get("https://example.com/").mock(
            return_value=httpx.Response(
                302,
                headers={"location": "http://127.0.0.1"},
            )
        )

        with pytest.raises(FetchError):
            asyncio.run(fetch_html("https://example.com"))


def test_oversized_response_rejected(monkeypatch):
    monkeypatch.setattr(
        fetcher, "validate_public_dns", allow_public_dns
    )

    large_content = b"a" * (2 * 1024 * 1024 + 1)

    with respx.mock:
        respx.get("https://example.com/").mock(
            return_value=httpx.Response(
                200,
                content=large_content,
                headers={"content-type": "text/html"},
            )
        )

        with pytest.raises(FetchError, match="size limit"):
            asyncio.run(fetch_html("https://example.com"))


def test_too_many_redirects_rejected(monkeypatch):
    monkeypatch.setattr(
        fetcher, "validate_public_dns", allow_public_dns
    )

    with respx.mock:
        respx.get("https://example.com/").mock(
            return_value=httpx.Response(
                302,
                headers={"location": "https://example.com/"},
            )
        )

        with pytest.raises(FetchError, match="Too many redirects"):
            asyncio.run(fetch_html("https://example.com"))


def test_invalid_url_returns_fetch_error():
    with pytest.raises(FetchError):
        asyncio.run(fetch_html("http://127.0.0.1"))
