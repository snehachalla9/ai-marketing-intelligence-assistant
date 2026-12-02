from src.analyzers.links import extract_internal_links


def test_extract_internal_links():
    html = """
    <html>
        <body>
            <a href="/about">About</a>
            <a href="/contact">Contact</a>
            <a href="https://google.com">Google</a>
        </body>
    </html>
    """

    result = extract_internal_links(
        html,
        "https://example.com",
    )

    assert len(result) == 2
    assert result[0]["target_url"] == "https://example.com/about"
    assert result[1]["target_url"] == "https://example.com/contact"


def test_duplicate_links_removed():
    html = """
    <a href="/about">About</a>
    <a href="/about">About us</a>
    """

    result = extract_internal_links(
        html,
        "https://example.com",
    )

    assert len(result) == 1


def test_non_web_links_ignored():
    html = """
    <a href="mailto:test@example.com">Email</a>
    <a href="tel:123456789">Call</a>
    <a href="javascript:void(0)">Click</a>
    """

    result = extract_internal_links(
        html,
        "https://example.com",
    )

    assert result == []


def test_relative_links_resolved():
    html = """
    <a href="products/item">Product</a>
    """

    result = extract_internal_links(
        html,
        "https://example.com/shop/",
    )

    assert result[0]["target_url"] == (
        "https://example.com/shop/products/item"
    )


def test_links_without_anchor_text():
    html = """
    <a href="/about"></a>
    """

    result = extract_internal_links(
        html,
        "https://example.com",
    )

    assert result[0]["anchor_text"] == ""