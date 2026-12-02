
from src.analyzers.images import analyze_images


def test_all_images_have_alt_text():
    html = """
    <html><body>
        <img src="one.jpg" alt="Laptop">
        <img src="two.jpg" alt="Marketing chart">
    </body></html>
    """

    result = analyze_images(html)

    assert result["total_images"] == 2
    assert result["images_with_alt"] == 2
    assert result["images_with_alt_attribute"] == 2
    assert result["images_without_alt"] == 0
    assert result["coverage_percentage"] == 100.0
    assert result["status"] == "pass"


def test_image_without_alt_attribute():
    html = '<html><body><img src="one.jpg"></body></html>'

    result = analyze_images(html)

    assert result["images_without_alt"] == 1
    assert result["images_with_alt_attribute"] == 0
    assert result["coverage_percentage"] == 0.0
    assert result["passed"] is False


def test_image_with_empty_alt_text():
    html = '<html><body><img src="one.jpg" alt="  "></body></html>'

    result = analyze_images(html)

    assert result["images_with_empty_alt"] == 1
    assert result["images_without_alt"] == 0
    assert result["images_with_alt_attribute"] == 1
    assert result["coverage_percentage"] == 100.0
    assert result["status"] == "pass"


def test_mixed_image_alt_text():
    html = """
    <html><body>
        <img src="one.jpg" alt="Laptop">
        <img src="two.jpg">
        <img src="three.jpg" alt="">
        <img src="four.jpg" alt="Team meeting">
        <img src="five.jpg" alt="Office">
    </body></html>
    """

    result = analyze_images(html)

    assert result["total_images"] == 5
    assert result["images_with_alt"] == 3
    assert result["images_without_alt"] == 1
    assert result["images_with_empty_alt"] == 1
    assert result["images_with_alt_attribute"] == 4
    assert result["coverage_percentage"] == 80.0
    assert result["status"] == "needs_improvement"


def test_page_without_images():
    html = "<html><body><h1>Welcome</h1></body></html>"

    result = analyze_images(html)

    assert result["total_images"] == 0
    assert result["coverage_percentage"] == 100.0
    assert result["status"] == "no_images"
    assert result["passed"] is True
