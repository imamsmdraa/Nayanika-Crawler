import pytest

from verification.normalizer import URLValidationError, normalize_url


@pytest.mark.parametrize(
    ("url", "normalized"),
    [
        ("HTTPS://Example.COM:443/", "https://example.com"),
        ("http://example.com:80/a//", "http://example.com/a"),
        ("https://example.com/path?q=1#section", "https://example.com/path?q=1"),
    ],
)
def test_normalize_url(url: str, normalized: str) -> None:
    result, domain = normalize_url(url)
    assert result == normalized
    assert domain == "example.com"


@pytest.mark.parametrize(
    "url",
    [
        "file:///tmp/report",
        "http://127.0.0.1/page",
        "http://localhost/page",
        "https://user:password@example.com",
        "not-a-url",
    ],
)
def test_reject_invalid_url(url: str) -> None:
    with pytest.raises(URLValidationError):
        normalize_url(url)
