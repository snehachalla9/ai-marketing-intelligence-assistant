
from bs4 import BeautifulSoup

# Recommended SEO length ranges
TITLE_MIN_LENGTH = 30
TITLE_MAX_LENGTH = 60

DESCRIPTION_MIN_LENGTH = 70
DESCRIPTION_MAX_LENGTH = 160


def get_length_status(
    value: str | None,
    minimum: int,
    maximum: int
) -> str:
    """Check whether a text value meets the recommended length."""

    if not value:
        return "missing"

    length = len(value)

    if length < minimum:
        return "too_short"

    if length > maximum:
        return "too_long"

    return "pass"


def analyze_metadata(html: str) -> dict:
    """Analyze the title tag and meta description of an HTML page."""

    soup = BeautifulSoup(html, "html.parser")

    # Extract page title
    title_tag = soup.find("title")
    title = title_tag.get_text(" ", strip=True) if title_tag else ""

    # Extract meta description
    description_tag = soup.find(
        "meta",
        attrs={
            "name": lambda value: (
                isinstance(value, str)
                and value.lower() == "description"
            )
        },
    )

    description = ""

    if description_tag:
        description = (
            description_tag.get("content") or ""
        ).strip()

    # Check title and description lengths
    title_status = get_length_status(
        title,
        TITLE_MIN_LENGTH,
        TITLE_MAX_LENGTH,
    )

    description_status = get_length_status(
        description,
        DESCRIPTION_MIN_LENGTH,
        DESCRIPTION_MAX_LENGTH,
    )

    # Collect SEO issues
    issues = []

    if title_status == "missing":
        issues.append("Page title is missing.")
    elif title_status == "too_short":
        issues.append("Page title is shorter than 30 characters.")
    elif title_status == "too_long":
        issues.append("Page title is longer than 60 characters.")

    if description_status == "missing":
        issues.append("Meta description is missing.")
    elif description_status == "too_short":
        issues.append("Meta description is shorter than 70 characters.")
    elif description_status == "too_long":
        issues.append("Meta description is longer than 160 characters.")

    return {
        "title": {
            "value": title,
            "length": len(title),
            "status": title_status,
        },
        "meta_description": {
            "value": description,
            "length": len(description),
            "status": description_status,
        },
        "passed": (
            title_status == "pass"
            and description_status == "pass"
        ),
        "issues": issues,
    }
