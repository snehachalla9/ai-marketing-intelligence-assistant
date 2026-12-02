
import httpx
import pytest
import respx

from src.analyzers.broken_links import (
    check_internal_links,
    check_single_link,
)


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture(autouse=True)
def mock_dns_validation(monkeypatch):

    async def fake_validate_public_dns(hostname):
        return None

    monkeypatch.setattr(
        "src.analyzers.broken_links.validate_public_dns",
        fake_validate_public_dns,
    )


@pytest.mark.anyio
@respx.mock
async def test_working_link():

    url = "https://example.com/products"

    respx.get(url).mock(
        return_value=httpx.Response(200)
    )

    async with httpx.AsyncClient(trust_env=False) as client:
        result = await check_single_link(client, url)

    assert result["status_code"] == 200
    assert result["is_broken"] is False


@pytest.mark.anyio
@respx.mock
async def test_broken_link_404():

    url = "https://example.com/missing"

    respx.get(url).mock(
        return_value=httpx.Response(404)
    )

    async with httpx.AsyncClient(trust_env=False) as client:
        result = await check_single_link(client, url)

    assert result["status_code"] == 404
    assert result["is_broken"] is True


@pytest.mark.anyio
@respx.mock
async def test_server_error_500():

    url = "https://example.com/error"

    respx.get(url).mock(
        return_value=httpx.Response(500)
    )

    async with httpx.AsyncClient(trust_env=False) as client:
        result = await check_single_link(client, url)

    assert result["status_code"] == 500
    assert result["is_broken"] is True


@pytest.mark.anyio
@respx.mock
async def test_redirect_to_working_page():

    old_url = "https://example.com/old-page"
    new_url = "https://example.com/new-page"

    respx.get(old_url).mock(
        return_value=httpx.Response(
            301,
            headers={"Location": "/new-page"},
        )
    )

    respx.get(new_url).mock(
        return_value=httpx.Response(200)
    )

    async with httpx.AsyncClient(trust_env=False) as client:
        result = await check_single_link(client, old_url)

    assert result["status_code"] == 200
    assert result["is_broken"] is False
    assert result["final_url"] == new_url


@pytest.mark.anyio
@respx.mock
async def test_redirect_to_broken_page():

    old_url = "https://example.com/old-page"
    new_url = "https://example.com/missing"

    respx.get(old_url).mock(
        return_value=httpx.Response(
            302,
            headers={"Location": "/missing"},
        )
    )

    respx.get(new_url).mock(
        return_value=httpx.Response(404)
    )

    async with httpx.AsyncClient(trust_env=False) as client:
        result = await check_single_link(client, old_url)

    assert result["status_code"] == 404
    assert result["is_broken"] is True
    assert result["final_url"] == new_url


@pytest.mark.anyio
@respx.mock
async def test_redirect_without_location():

    url = "https://example.com/old-page"

    respx.get(url).mock(
        return_value=httpx.Response(301)
    )

    async with httpx.AsyncClient(trust_env=False) as client:
        result = await check_single_link(client, url)

    assert result["is_broken"] is True
    assert "no Location header" in result["error"]


@pytest.mark.anyio
@respx.mock
async def test_multiple_internal_links():

    links = [
        {
            "source_url": "https://example.com",
            "target_url": "https://example.com/about",
            "anchor_text": "About",
        },
        {
            "source_url": "https://example.com",
            "target_url": "https://example.com/missing",
            "anchor_text": "Missing page",
        },
    ]

    respx.get(
        "https://example.com/about"
    ).mock(
        return_value=httpx.Response(200)
    )

    respx.get(
        "https://example.com/missing"
    ).mock(
        return_value=httpx.Response(404)
    )

    results = await check_internal_links(links)

    assert len(results) == 2
    assert results[0]["is_broken"] is False
    assert results[1]["is_broken"] is True
    assert results[1]["source_url"] == "https://example.com"



@pytest.mark.anyio
@respx.mock
async def test_unsafe_redirect_is_rejected():

    url = "https://example.com/redirect"

    respx.get(url).mock(
        return_value=httpx.Response(
            302,
            headers={"Location": "http://127.0.0.1/admin"},
        )
    )

    async with httpx.AsyncClient(trust_env=False) as client:
        result = await check_single_link(client, url)

    assert result["is_broken"] is True
    assert result["status_code"] is None
    assert "Private or non-public IP addresses" in result["error"]
