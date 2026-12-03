
WEIGHTS = {
    "metadata": 25,
    "broken_links": 25,
    "headings": 15,
    "images": 15,
    "structured_data": 20,
}


def _make_metric(earned_points, possible_points, status, details):
    percentage = (
        round((earned_points / possible_points) * 100, 2)
        if possible_points
        else 0
    )

    return {
        "earned_points": round(earned_points, 2),
        "possible_points": possible_points,
        "percentage": percentage,
        "status": status,
        "details": details,
    }


def _metadata_status(metadata, field):
    """Read metadata status from the analyzer result."""
    value = metadata.get(field)

    if isinstance(value, dict):
        return value.get("status")

    status_key = f"{field}_status"

    if status_key in metadata:
        return metadata[status_key]

    if field == "meta_description":
        return metadata.get("description_status")

    return None


def score_website(crawl_result: dict) -> dict:
    """
    Calculate a deterministic SEO score out of 100.

    All metric values are calculated using Python, not the LLM.
    """
    pages = crawl_result.get("pages", [])
    page_count = len(pages)

    metrics = {}

    # 1. Metadata: 25 points
    metadata_checks = 0
    metadata_passes = 0

    for page in pages:
        metadata = page.get("metadata", {})

        for field in ("title", "meta_description"):
            metadata_checks += 1

            if _metadata_status(metadata, field) == "pass":
                metadata_passes += 1

    metadata_points = (
        WEIGHTS["metadata"] * metadata_passes / metadata_checks
        if metadata_checks
        else 0
    )

    metadata_status = (
        "pass"
        if metadata_checks and metadata_passes == metadata_checks
        else "fail"
        if metadata_checks
        else "needs_review"
    )

    metrics["metadata"] = _make_metric(
        metadata_points,
        WEIGHTS["metadata"],
        metadata_status,
        {
            "checks_passed": metadata_passes,
            "total_checks": metadata_checks,
            "pages_checked": page_count,
        },
    )

    # 2. Broken internal links: 25 points
    confirmed_broken = []
    link_check_errors = []

    for page in pages:
        for link in page.get("broken_links", []):
            status_code = link.get("status_code")

            # Network/DNS and other unresolved checking errors
            if status_code is None:
                link_check_errors.append(link)

            # Confirmed HTTP errors and explicitly failed redirects
            elif (
                isinstance(status_code, int)
                and (
                    400 <= status_code <= 599
                    or (
                        300 <= status_code <= 399
                        and link.get("is_broken") is True
                    )
                )
            ):
                confirmed_broken.append(link)

    if page_count == 0:
        link_points = 0
        link_status = "needs_review"
    elif confirmed_broken:
        link_points = 0
        link_status = "fail"
    elif link_check_errors:
        link_points = 0
        link_status = "needs_review"
    else:
        link_points = WEIGHTS["broken_links"]
        link_status = "pass"

    metrics["broken_links"] = _make_metric(
        link_points,
        WEIGHTS["broken_links"],
        link_status,
        {
            "broken_link_count": len(confirmed_broken),
            "link_check_error_count": len(link_check_errors),
            "description": (
                "Confirmed broken links include HTTP 4xx/5xx responses "
                "and redirects explicitly marked as failed. "
                "Network and link-check errors are reported separately."
            ),
        },
    )

    # 3. H1 heading structure: 15 points
    heading_passes = sum(
        1
        for page in pages
        if page.get("headings", {}).get("passed") is True
    )

    heading_points = (
        WEIGHTS["headings"] * heading_passes / page_count
        if page_count
        else 0
    )

    heading_status = (
        "pass"
        if page_count and heading_passes == page_count
        else "fail"
        if page_count
        else "needs_review"
    )

    metrics["headings"] = _make_metric(
        heading_points,
        WEIGHTS["headings"],
        heading_status,
        {
            "pages_with_valid_h1": heading_passes,
            "total_pages": page_count,
        },
    )

    # 4. Image alt-attribute coverage: 15 points
    total_images = sum(
        page.get("images", {}).get("total_images", 0)
        for page in pages
    )

    images_with_alt = sum(
        page.get("images", {}).get("images_with_alt", 0)
        for page in pages
    )

    images_with_alt_attribute = sum(
        page.get("images", {}).get(
            "images_with_alt_attribute",
            page.get("images", {}).get("images_with_alt", 0),
        )
        for page in pages
    )

    images_without_alt = sum(
        page.get("images", {}).get("images_without_alt", 0)
        for page in pages
    )

    images_with_empty_alt = sum(
        page.get("images", {}).get("images_with_empty_alt", 0)
        for page in pages
    )

    if total_images == 0:
        image_coverage = 100.0
        image_points = WEIGHTS["images"] if page_count else 0
        image_status = "pass" if page_count else "needs_review"

    else:
        image_coverage = (
            images_with_alt_attribute / total_images
        ) * 100

        image_points = (
            WEIGHTS["images"]
            * images_with_alt_attribute
            / total_images
        )

        image_status = (
            "pass"
            if images_without_alt == 0
            else "fail"
        )

    metrics["images"] = _make_metric(
        image_points,
        WEIGHTS["images"],
        image_status,
        {
            "total_images": total_images,
            "images_with_descriptive_alt": images_with_alt,
            "images_with_alt_attribute": images_with_alt_attribute,
            "images_without_alt_attribute": images_without_alt,
            "images_with_empty_alt": images_with_empty_alt,
            "coverage_percentage": round(image_coverage, 2),
        },
    )

    # 5. Structured data: 20 points
    structured_passes = sum(
        1
        for page in pages
        if page.get("structured_data", {}).get("passed") is True
    )

    structured_points = (
        WEIGHTS["structured_data"] * structured_passes / page_count
        if page_count
        else 0
    )

    structured_status = (
        "pass"
        if page_count and structured_passes == page_count
        else "fail"
        if page_count
        else "needs_review"
    )

    metrics["structured_data"] = _make_metric(
        structured_points,
        WEIGHTS["structured_data"],
        structured_status,
        {
            "pages_with_valid_json_ld": structured_passes,
            "total_pages": page_count,
        },
    )

    # Calculate the final score.
    overall_score = round(
        sum(
            metric["earned_points"]
            for metric in metrics.values()
        )
    )

    return {
        "overall_score": overall_score,
        "max_score": 100,
        "pages_crawled": page_count,
        "metrics": metrics,
    }
