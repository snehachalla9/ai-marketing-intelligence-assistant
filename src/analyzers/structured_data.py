
import json

from bs4 import BeautifulSoup


def extract_schema_types(data) -> list[str]:
    """Extract Schema.org @type values from JSON-LD data."""

    schema_types = []

    if isinstance(data, dict):
        schema_type = data.get("@type")

        if isinstance(schema_type, str):
            schema_types.append(schema_type)

        elif isinstance(schema_type, list):
            schema_types.extend(
                item for item in schema_type
                if isinstance(item, str)
            )

        for value in data.values():
            if isinstance(value, (dict, list)):
                schema_types.extend(extract_schema_types(value))

    elif isinstance(data, list):
        for item in data:
            schema_types.extend(extract_schema_types(item))

    return schema_types


def analyze_structured_data(html: str) -> dict:
    """
    Analyze JSON-LD structured data on an HTML page.

    Checks whether JSON-LD scripts contain valid JSON.
    This does not perform full Schema.org validation.
    """

    soup = BeautifulSoup(html, "html.parser")

    scripts = soup.find_all(
        "script",
        attrs={"type": "application/ld+json"},
    )

    total_scripts = len(scripts)
    valid_blocks = 0
    invalid_blocks = 0
    schema_types = []

    for script in scripts:
        content = script.string or script.get_text(strip=True)

        if not content.strip():
            invalid_blocks += 1
            continue

        try:
            data = json.loads(content)

        except (json.JSONDecodeError, TypeError):
            invalid_blocks += 1
            continue

        if not isinstance(data, (dict, list)):
            invalid_blocks += 1
            continue

        valid_blocks += 1
        schema_types.extend(extract_schema_types(data))

    schema_types = sorted(set(schema_types))

    if valid_blocks > 0:
        status = "pass"
        issues = []

    elif total_scripts > 0:
        status = "invalid"
        issues = [
            "JSON-LD scripts were found, but none contained valid JSON objects or arrays."
        ]

    else:
        status = "missing"
        issues = [
            "No JSON-LD structured data was found."
        ]

    return {
        "total_scripts": total_scripts,
        "valid_blocks": valid_blocks,
        "invalid_blocks": invalid_blocks,
        "schema_types": schema_types,
        "status": status,
        "passed": status == "pass",
        "issues": issues,
    }
