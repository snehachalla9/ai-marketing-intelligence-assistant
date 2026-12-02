
from bs4 import BeautifulSoup


def analyze_images(html: str) -> dict:
    """
    Analyze image alt-text coverage on an HTML page.

    Coverage is the percentage of images with non-empty alt text.
    """

    soup = BeautifulSoup(html, "html.parser")

    images = soup.find_all("img")

    total_images = len(images)
    images_with_alt = 0
    images_without_alt = 0
    images_with_empty_alt = 0

    for img in images:
        if not img.has_attr("alt"):
            images_without_alt += 1

        elif not img.get("alt", "").strip():
            images_with_empty_alt += 1

        else:
            images_with_alt += 1

    if total_images == 0:
        coverage = 100.0
        status = "no_images"
        issues = []

    else:
        coverage = round(
            (images_with_alt / total_images) * 100,
            2,
        )

        if coverage == 100:
            status = "pass"
            issues = []

        else:
            status = "needs_improvement"
            issues = [
                "Some images have missing or empty alt text."
            ]

    return {
        "total_images": total_images,
        "images_with_alt": images_with_alt,
        "images_without_alt": images_without_alt,
        "images_with_empty_alt": images_with_empty_alt,
        "coverage_percentage": coverage,
        "status": status,
        "passed": status in ("pass", "no_images"),
        "issues": issues,
    }
