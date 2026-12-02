
from bs4 import BeautifulSoup


def analyze_headings(html: str) -> dict:
    """
    Analyze the H1 heading structure of an HTML page.

    A page passes when it contains exactly one non-empty H1.
    """

    soup = BeautifulSoup(html, "html.parser")

    h1_tags = soup.find_all("h1")

    headings = [
        heading.get_text(" ", strip=True)
        for heading in h1_tags
    ]

    non_empty_headings = [
        heading for heading in headings if heading
    ]

    h1_count = len(h1_tags)

    if h1_count == 0:
        status = "missing"
        issues = ["Page does not contain an H1 heading."]

    elif h1_count > 1:
        status = "multiple"
        issues = ["Page contains multiple H1 headings."]

    elif len(non_empty_headings) == 0:
        status = "empty"
        issues = ["H1 heading is empty."]

    else:
        status = "pass"
        issues = []

    return {
        "h1_count": h1_count,
        "headings": headings,
        "status": status,
        "passed": status == "pass",
        "issues": issues,
    }
