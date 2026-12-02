
from src.crawler.robots import (
    allow_all,
    disallow_all,
    is_allowed,
    make_parser,
)


def test_allowed_page():
    parser = make_parser(
        "https://example.com/robots.txt",
        [
            "User-agent: *",
            "Allow: /",
        ],
    )

    assert is_allowed(
        parser,
        "https://example.com/about",
    )


def test_disallowed_page():
    parser = make_parser(
        "https://example.com/robots.txt",
        [
            "User-agent: *",
            "Disallow: /admin/",
        ],
    )

    assert not is_allowed(
        parser,
        "https://example.com/admin/dashboard",
    )


def test_allowed_page_outside_disallowed_path():
    parser = make_parser(
        "https://example.com/robots.txt",
        [
            "User-agent: *",
            "Disallow: /admin/",
        ],
    )

    assert is_allowed(
        parser,
        "https://example.com/products",
    )


def test_allow_all_parser():
    parser = allow_all(
        "https://example.com/robots.txt"
    )

    assert is_allowed(
        parser,
        "https://example.com/about",
    )


def test_disallow_all_parser():
    parser = disallow_all(
        "https://example.com/robots.txt"
    )

    assert not is_allowed(
        parser,
        "https://example.com/about",
    )