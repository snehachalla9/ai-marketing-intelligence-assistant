
from src.analyzers.structured_data import analyze_structured_data


def test_valid_product_structured_data():
    html = """
    <html><body>
        <script type="application/ld+json">
        {
            "@context": "https://schema.org",
            "@type": "Product",
            "name": "Wireless Headphones"
        }
        </script>
    </body></html>
    """

    result = analyze_structured_data(html)

    assert result["total_scripts"] == 1
    assert result["valid_blocks"] == 1
    assert result["invalid_blocks"] == 0
    assert "Product" in result["schema_types"]
    assert result["status"] == "pass"


def test_missing_structured_data():
    html = "<html><body><h1>Welcome</h1></body></html>"

    result = analyze_structured_data(html)

    assert result["total_scripts"] == 0
    assert result["status"] == "missing"
    assert result["passed"] is False


def test_invalid_json_ld():
    html = """
    <html><body>
        <script type="application/ld+json">
        { "name": "Product", invalid }
        </script>
    </body></html>
    """

    result = analyze_structured_data(html)

    assert result["total_scripts"] == 1
    assert result["valid_blocks"] == 0
    assert result["invalid_blocks"] == 1
    assert result["status"] == "invalid"


def test_multiple_structured_data_blocks():
    html = """
    <html><body>
        <script type="application/ld+json">
        {
            "@type": "Organization",
            "name": "Example Company"
        }
        </script>

        <script type="application/ld+json">
        {
            "@type": "Product",
            "name": "Laptop"
        }
        </script>
    </body></html>
    """

    result = analyze_structured_data(html)

    assert result["total_scripts"] == 2
    assert result["valid_blocks"] == 2
    assert result["schema_types"] == ["Organization", "Product"]


def test_empty_json_ld_script():
    html = """
    <html><body>
        <script type="application/ld+json"></script>
    </body></html>
    """

    result = analyze_structured_data(html)

    assert result["total_scripts"] == 1
    assert result["invalid_blocks"] == 1
    assert result["status"] == "invalid"


def test_json_ld_with_graph():
    html = """
    <html><body>
        <script type="application/ld+json">
        {
            "@context": "https://schema.org",
            "@graph": [
                {"@type": "Organization"},
                {"@type": "WebSite"}
            ]
        }
        </script>
    </body></html>
    """

    result = analyze_structured_data(html)

    assert result["schema_types"] == ["Organization", "WebSite"]
    assert result["passed"] is True
