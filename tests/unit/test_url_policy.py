import pytest

from src.crawler.url_policy import (
    URLValidationError,
    normalize_url,
)


def test_valid_https_url():
    result = normalize_url("https://example.com")

    assert result == "https://example.com/"


def test_url_without_scheme():
    result = normalize_url("example.com")

    assert result == "https://example.com/"


def test_url_with_path():
    result = normalize_url("https://example.com/products")

    assert result == "https://example.com/products"


def test_localhost_rejected():
    with pytest.raises(URLValidationError):
        normalize_url("http://localhost")


def test_private_ip_rejected():
    with pytest.raises(URLValidationError):
        normalize_url("http://192.168.1.1")


def test_invalid_scheme_rejected():
    with pytest.raises(URLValidationError):
        normalize_url("ftp://example.com")


def test_credentials_rejected():
    with pytest.raises(URLValidationError):
        normalize_url("https://user:password@example.com")


def test_invalid_port_rejected():
    with pytest.raises(URLValidationError):
        normalize_url("https://example.com:8080")


def test_empty_url_rejected():
    with pytest.raises(URLValidationError):
        normalize_url("")


def test_fragment_removed():
    result = normalize_url("https://example.com/page#section")

    assert result == "https://example.com/page"
def test_loopback_ip_rejected():
    with pytest.raises(URLValidationError):
        normalize_url("http://127.0.0.1")


def test_link_local_ip_rejected():
    with pytest.raises(URLValidationError):
        normalize_url("http://169.254.169.254")