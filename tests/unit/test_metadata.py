
from src.analyzers.metadata import analyze_metadata


def test_valid_metadata():
    html = """
    <html>
        <head>
            <title>Best Online Shopping Store For Everyone</title>
            <meta
                name="description"
                content="Discover quality products at affordable prices.
                Shop online today and enjoy convenient delivery options."
            >
        </head>
    </html>
    """

    result = analyze_metadata(html)

    assert result["title"]["status"] == "pass"
    assert result["meta_description"]["status"] == "pass"
    assert result["passed"] is True
    assert result["issues"] == []


def test_missing_title():
    html = """
    <html>
        <head>
            <meta name="description"
                  content="This is a sufficiently long description for testing purposes.">
        </head>
    </html>
    """

    result = analyze_metadata(html)

    assert result["title"]["status"] == "missing"
    assert result["passed"] is False
    assert "Page title is missing." in result["issues"]


def test_missing_description():
    html = """
    <html>
        <head>
            <title>This Is A Valid Length Website Title</title>
        </head>
    </html>
    """

    result = analyze_metadata(html)

    assert result["meta_description"]["status"] == "missing"
    assert result["passed"] is False
    assert "Meta description is missing." in result["issues"]


def test_short_title():
    html = """
    <html>
        <head>
            <title>Short</title>
            <meta name="description"
                  content="This is a sufficiently long description for testing purposes.">
        </head>
    </html>
    """

    result = analyze_metadata(html)

    assert result["title"]["status"] == "too_short"
    assert result["passed"] is False


def test_long_description():
    long_description = "A" * 170

    html = f"""
    <html>
        <head>
            <title>Best Online Shopping Store For Everyone</title>
            <meta name="description" content="{long_description}">
        </head>
    </html>
    """

    result = analyze_metadata(html)

    assert result["meta_description"]["status"] == "too_long"
    assert result["passed"] is False
