
import ipaddress
from urllib.parse import urlsplit, urlunsplit


class URLValidationError(ValueError):
    """Raised when a website URL is invalid or unsafe."""


def normalize_url(url: str) -> str:
    """Normalize and validate a public HTTP/HTTPS website URL."""

    if not isinstance(url, str) or not url.strip():
        raise URLValidationError("Website URL cannot be empty.")

    url = url.strip()

    if any(ord(char) < 32 for char in url):
        raise URLValidationError("URL contains invalid characters.")

    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    try:
        parsed = urlsplit(url)
        hostname = parsed.hostname

        if parsed.scheme not in {"http", "https"}:
            raise URLValidationError(
                "Only HTTP and HTTPS are supported."
            )

        if not hostname:
            raise URLValidationError("URL must contain a hostname.")

        if parsed.username or parsed.password:
            raise URLValidationError(
                "URL credentials are not allowed."
            )

        hostname = (
            hostname.rstrip(".")
            .encode("idna")
            .decode("ascii")
            .lower()
        )

        if hostname in {"localhost", "localhost.localdomain"}:
            raise URLValidationError("Localhost is not allowed.")

        if hostname.endswith((".local", ".internal", ".localhost")):
            raise URLValidationError("Private hostnames are not allowed.")

        # Important: keep the IP parsing exception separate.
        try:
            ip = ipaddress.ip_address(hostname)
        except ValueError:
            ip = None

        # This exception must NOT be inside the above try block.
        if ip is not None and not ip.is_global:
            raise URLValidationError(
                "Private or non-public IP addresses are not allowed."
            )

        if ip is None and "." not in hostname:
            raise URLValidationError("Invalid website hostname.")

        port = parsed.port

        if port is not None:
            if port not in {80, 443}:
                raise URLValidationError(
                    "Only ports 80 and 443 are allowed."
                )

            if parsed.scheme == "https" and port != 443:
                raise URLValidationError("Invalid HTTPS port.")

            if parsed.scheme == "http" and port != 80:
                raise URLValidationError("Invalid HTTP port.")

        netloc = hostname

        if port is not None:
            netloc = f"{hostname}:{port}"

        return urlunsplit((
            parsed.scheme,
            netloc,
            parsed.path or "/",
            parsed.query,
            ""
        ))

    except URLValidationError:
        raise

    except (ValueError, UnicodeError):
        raise URLValidationError("Invalid website URL.")
