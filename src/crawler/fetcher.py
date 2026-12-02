
import asyncio
import ipaddress
import socket
from urllib.parse import urljoin

import httpx

from src.crawler.url_policy import (
    URLValidationError,
    normalize_url,
)

MAX_RESPONSE_BYTES = 2 * 1024 * 1024
MAX_REDIRECTS = 5
REQUEST_TIMEOUT = 15

USER_AGENT = (
    "MarketingIntelligenceBot/1.0 "
    "(SEO audit; educational assessment)"
)


class FetchError(Exception):
    """Raised when a website cannot be fetched safely."""


async def validate_public_dns(hostname: str) -> None:
    """
    Resolve a hostname and reject non-public IP addresses.
    """

    try:
        addresses = await asyncio.get_running_loop().getaddrinfo(
            hostname,
            None,
            type=socket.SOCK_STREAM,
        )

    except (socket.gaierror, OSError) as exc:
        raise FetchError(
            "Website hostname could not be resolved."
        ) from exc

    if not addresses:
        raise FetchError(
            "Website hostname has no DNS records."
        )

    for address in addresses:
        ip = ipaddress.ip_address(address[4][0])

        if not ip.is_global:
            raise FetchError(
                "Website resolves to a private or non-public IP address."
            )


async def fetch_html(url: str) -> dict:
    """
    Safely fetch HTML from a public website.

    Handles:
    - URL validation
    - DNS validation
    - Redirect validation
    - Timeouts
    - Response size limits
    - HTTP errors
    - HTML content-type validation
    """

    # Step 1: Validate the submitted URL.
    try:
        current_url = normalize_url(url)

    except URLValidationError as exc:
        raise FetchError(str(exc)) from exc

    timeout = httpx.Timeout(REQUEST_TIMEOUT)

    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml",
    }

    async with httpx.AsyncClient(
        timeout=timeout,
        follow_redirects=False,
        trust_env=False,
        headers=headers,
    ) as client:

        # Step 2: Request the page and handle redirects.
        for redirect_count in range(MAX_REDIRECTS + 1):

            parsed_host = httpx.URL(current_url).host

            # Step 3: Check DNS before each request.
            await validate_public_dns(parsed_host)

            try:
                async with client.stream(
                    "GET",
                    current_url,
                ) as response:

                    # Step 4: Handle redirects manually.
                    if response.status_code in {
                        301, 302, 303, 307, 308
                    }:

                        if redirect_count >= MAX_REDIRECTS:
                            raise FetchError(
                                "Too many redirects."
                            )

                        location = response.headers.get("location")

                        if not location:
                            raise FetchError(
                                "Redirect response has no location."
                            )

                        next_url = urljoin(
                            current_url,
                            location,
                        )

                        try:
                            current_url = normalize_url(next_url)

                        except URLValidationError as exc:
                            raise FetchError(
                                f"Unsafe redirect destination: {exc}"
                            ) from exc

                        continue

                    # Step 5: Reject HTTP errors.
                    if response.status_code >= 400:
                        raise FetchError(
                            f"Website returned HTTP "
                            f"{response.status_code}."
                        )

                    if response.status_code >= 300:
                        raise FetchError(
                            "Unexpected HTTP redirect response."
                        )

                    # Step 6: Accept only HTML responses.
                    content_type = response.headers.get(
                        "content-type",
                        "",
                    ).lower()

                    if not (
                        "text/html" in content_type
                        or "application/xhtml+xml" in content_type
                    ):
                        raise FetchError(
                            "Website did not return an HTML document."
                        )

                    # Step 7: Check declared response size.
                    content_length = response.headers.get(
                        "content-length"
                    )

                    if content_length:
                        try:
                            declared_size = int(content_length)

                        except ValueError as exc:
                            raise FetchError(
                                "Invalid Content-Length header."
                            ) from exc

                        if declared_size < 0:
                            raise FetchError(
                                "Invalid Content-Length header."
                            )

                        if declared_size > MAX_RESPONSE_BYTES:
                            raise FetchError(
                                "Website response exceeds size limit."
                            )

                    # Step 8: Read content with a size limit.
                    chunks = []
                    total_size = 0

                    async for chunk in response.aiter_bytes():

                        total_size += len(chunk)

                        if total_size > MAX_RESPONSE_BYTES:
                            raise FetchError(
                                "Website response exceeds size limit."
                            )

                        chunks.append(chunk)

                    html_content = b"".join(chunks).decode(
                        response.encoding or "utf-8",
                        errors="replace",
                    )

                    # Step 9: Return structured webpage data.
                    return {
                        "url": current_url,
                        "status_code": response.status_code,
                        "html": html_content,
                        "content_type": content_type,
                    }

            except FetchError:
                raise

            except httpx.TimeoutException as exc:
                raise FetchError(
                    "Website request timed out."
                ) from exc

            except httpx.HTTPError as exc:
                raise FetchError(
                    "Unable to connect to the website."
                ) from exc

        raise FetchError(
            "Unable to complete website request."
        )
