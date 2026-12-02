
from src.analyzers.headings import analyze_headings


def test_page_with_one_h1():
    html = "<html><body><h1>SEO Services</h1></body></html>"

    result = analyze_headings(html)

    assert result["h1_count"] == 1
    assert result["status"] == "pass"
    assert result["passed"] is True


def test_page_without_h1():
    html = "<html><body><h2>SEO Services</h2></body></html>"

    result = analyze_headings(html)

    assert result["h1_count"] == 0
    assert result["status"] == "missing"
    assert result["passed"] is False


def test_page_with_multiple_h1():
    html = """
    <html><body>
        <h1>SEO Services</h1>
        <h1>Digital Marketing</h1>
    </body></html>
    """

    result = analyze_headings(html)

    assert result["h1_count"] == 2
    assert result["status"] == "multiple"
    assert result["passed"] is False


def test_page_with_empty_h1():
    html = "<html><body><h1>   </h1></body></html>"

    result = analyze_headings(html)

    assert result["h1_count"] == 1
    assert result["status"] == "empty"
    assert result["passed"] is False


def test_page_with_h1_containing_nested_tags():
    html = "<html><body><h1>Best <span>SEO</span> Services</h1></body></html>"

    result = analyze_headings(html)

    assert result["headings"] == ["Best SEO Services"]
    assert result["passed"] is True
