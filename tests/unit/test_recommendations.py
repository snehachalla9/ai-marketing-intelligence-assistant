
import pytest

from src.ai import recommendations


@pytest.fixture
def sample_audit_data():
    return {
        "overall_score": 60,
        "max_score": 100,
        "metrics": {
            "metadata": {"percentage": 50},
            "broken_links": {"percentage": 100},
            "headings": {"percentage": 0},
            "images": {"percentage": 75},
            "structured_data": {"percentage": 50},
        },
    }


def test_fallback_recommendations(sample_audit_data):
    result = recommendations.build_fallback_recommendations(
        sample_audit_data["metrics"]
    )

    assert len(result) > 0
    assert any("metadata" in item.lower() or "titles" in item.lower()
               for item in result)


def test_fallback_skips_perfect_metrics():
    metrics = {
        "metadata": {"percentage": 100},
        "broken_links": {"percentage": 100},
        "headings": {"percentage": 100},
        "images": {"percentage": 100},
        "structured_data": {"percentage": 100},
    }

    result = recommendations.build_fallback_recommendations(metrics)

    assert result == []


@pytest.mark.anyio
async def test_ai_disabled_returns_fallback(
    sample_audit_data,
    monkeypatch,
):
    monkeypatch.setattr(
        recommendations,
        "AI_RECOMMENDATIONS_ENABLED",
        False,
    )

    result = await recommendations.generate_recommendations(
        sample_audit_data
    )

    assert result["status"] == "disabled"
    assert isinstance(result["recommendations"], list)


@pytest.mark.anyio
async def test_missing_api_key_returns_fallback(
    sample_audit_data,
    monkeypatch,
):
    monkeypatch.setattr(
        recommendations,
        "AI_RECOMMENDATIONS_ENABLED",
        True,
    )
    monkeypatch.setattr(recommendations, "GROQ_API_KEY", "")

    result = await recommendations.generate_recommendations(
        sample_audit_data
    )

    assert result["status"] == "unavailable"
    assert len(result["recommendations"]) > 0


@pytest.mark.anyio
async def test_groq_failure_returns_fallback(
    sample_audit_data,
    monkeypatch,
):
    class FakeGroq:
        def __init__(self, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            pass

        class chat:
            class completions:
                @staticmethod
                async def create(**kwargs):
                    raise RuntimeError("Simulated Groq failure")

    monkeypatch.setattr(
        recommendations,
        "AI_RECOMMENDATIONS_ENABLED",
        True,
    )
    monkeypatch.setattr(recommendations, "GROQ_API_KEY", "test-key")
    monkeypatch.setattr(recommendations, "AsyncGroq", FakeGroq)

    result = await recommendations.generate_recommendations(
        sample_audit_data
    )

    assert result["status"] == "fallback"
    assert len(result["recommendations"]) > 0
