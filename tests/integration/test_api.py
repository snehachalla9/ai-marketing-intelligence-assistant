
import pytest
from fastapi.testclient import TestClient

from src.api import routes
from src.crawler.url_policy import URLValidationError
from src.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_audit_valid_website(client, monkeypatch):
    async def fake_crawl_website(url):
        return {
            "start_url": url,
            "pages_crawled": 1,
            "max_pages": 10,
            "total_internal_links": 0,
            "total_broken_links": 0,
            "pages": [
                {
                    "url": url,
                    "html": "<html>Private internal HTML</html>",
                    "status_code": 200,
                    "metadata": {},
                }
            ],
            "errors": [],
        }

    def fake_score_website(crawl_result):
        return {
            "overall_score": 80,
            "max_score": 100,
            "metrics": {},
        }

    monkeypatch.setattr(
        routes,
        "crawl_website",
        fake_crawl_website,
    )

    monkeypatch.setattr(
        routes,
        "score_website",
        fake_score_website,
    )

    response = client.post(
        "/api/audit",
        json={"url": "https://example.com"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["overall_score"] == 80
    assert data["pages_crawled"] == 1
    assert "html" not in data["pages"][0]


def test_audit_invalid_url(client):
    response = client.post(
        "/api/audit",
        json={"url": "not-a-valid-url"},
    )

    assert response.status_code == 422


def test_audit_unsafe_url(client, monkeypatch):
    async def fake_crawl_website(url):
        raise URLValidationError(
            "Private or non-public IP addresses are not allowed."
        )

    monkeypatch.setattr(
        routes,
        "crawl_website",
        fake_crawl_website,
    )

    response = client.post(
        "/api/audit",
        json={"url": "http://127.0.0.1"},
    )

    assert response.status_code == 400
    assert "Private or non-public IP" in response.json()["detail"]


def test_audit_unexpected_error(client, monkeypatch):
    async def fake_crawl_website(url):
        raise RuntimeError("Simulated internal error")

    monkeypatch.setattr(
        routes,
        "crawl_website",
        fake_crawl_website,
    )

    response = client.post(
        "/api/audit",
        json={"url": "https://example.com"},
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "An unexpected error occurred while auditing the website."
    )

def test_audit_includes_ai_recommendations(client, monkeypatch):
    async def fake_crawl_website(url):
        return {
            "start_url": url,
            "pages_crawled": 1,
            "max_pages": 10,
            "total_internal_links": 0,
            "total_broken_links": 0,
            "pages": [
                {
                    "url": url,
                    "html": "<html><title>Test</title></html>",
                    "status_code": 200,
                    "metadata": {},
                }
            ],
            "errors": [],
        }

    def fake_score_website(crawl_result):
        return {
            "overall_score": 80,
            "max_score": 100,
            "metrics": {},
        }

    async def fake_recommendations(audit_data):
        return {
            "status": "generated",
            "recommendations": [
                "Improve page metadata.",
                "Add meaningful H1 headings.",
            ],
            "message": "Recommendations generated successfully.",
        }

    monkeypatch.setattr(routes, "crawl_website", fake_crawl_website)
    monkeypatch.setattr(routes, "score_website", fake_score_website)
    monkeypatch.setattr(
        routes,
        "generate_recommendations",
        fake_recommendations,
    )

    response = client.post(
        "/api/audit",
        json={"url": "https://example.com"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["overall_score"] == 80
    assert data["ai_recommendations"]["status"] == "generated"
    assert len(data["ai_recommendations"]["recommendations"]) == 2
    assert "html" not in data["pages"][0]
