

from src.scoring.score import score_website


def make_page(
    title_status="pass",
    description_status="pass",
    heading_passed=True,
    total_images=1,
    images_with_alt=1,
    structured_passed=True,
    broken_links=None,
):
    return {
        "metadata": {
            "title_status": title_status,
            "meta_description_status": description_status,
        },
        "headings": {"passed": heading_passed},
        "images": {
            "total_images": total_images,
            "images_with_alt": images_with_alt,
        },
        "structured_data": {"passed": structured_passed},
        "broken_links": broken_links or [],
    }


def test_perfect_website_scores_100():
    result = score_website({
        "pages": [make_page()],
    })

    assert result["overall_score"] == 100
    assert result["max_score"] == 100


def test_metadata_failures_reduce_score():
    result = score_website({
        "pages": [
            make_page(title_status="missing"),
        ],
    })

    assert result["metrics"]["metadata"]["earned_points"] == 12.5
    assert result["overall_score"] < 100


def test_broken_http_link_reduces_score():
    result = score_website({
        "pages": [
            make_page(
                broken_links=[
                    {"target_url": "https://example.com/missing",
                     "status_code": 404}
                ]
            )
        ],
    })

    assert result["metrics"]["broken_links"]["earned_points"] == 0
    assert result["metrics"]["broken_links"]["details"]["broken_link_count"] == 1


def test_link_check_error_needs_review():
    result = score_website({
        "pages": [
            make_page(
                broken_links=[
                    {"target_url": "https://example.com/page",
                     "status_code": None}
                ]
            )
        ],
    })

    assert result["metrics"]["broken_links"]["status"] == "needs_review"
    assert result["metrics"]["broken_links"]["earned_points"] == 0


def test_missing_h1_reduces_score():
    result = score_website({
        "pages": [make_page(heading_passed=False)],
    })

    assert result["metrics"]["headings"]["earned_points"] == 0


def test_partial_image_alt_coverage():
    result = score_website({
        "pages": [
            make_page(total_images=4, images_with_alt=2),
        ],
    })

    assert result["metrics"]["images"]["earned_points"] == 7.5
    assert result["metrics"]["images"]["details"]["coverage_percentage"] == 50


def test_no_images_gets_full_image_points():
    result = score_website({
        "pages": [
            make_page(total_images=0, images_with_alt=0),
        ],
    })

    assert result["metrics"]["images"]["earned_points"] == 15


def test_empty_crawl_returns_zero_score():
    result = score_website({"pages": []})

    assert result["overall_score"] == 0
    assert result["pages_crawled"] == 0
    assert result["metrics"]["metadata"]["status"] == "needs_review"


def test_multiple_pages_are_aggregated():
    result = score_website({
        "pages": [
            make_page(),
            make_page(title_status="missing"),
        ],
    })

    assert result["metrics"]["metadata"]["details"]["checks_passed"] == 3
    assert result["metrics"]["metadata"]["details"]["total_checks"] == 4
    assert result["metrics"]["headings"]["earned_points"] == 15
