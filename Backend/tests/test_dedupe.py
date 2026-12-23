import pytest

from app.services.dedupe_service import create_url_hash, normalize_url


def test_normalize_url_removes_tracking_parameters():
    url = "https://www.example.com/jobs/123?utm_source=email&fbclid=abc"
    assert normalize_url(url) == "https://example.com/jobs/123"


def test_urls_with_tracking_parameters_have_same_hash():
    first = "https://example.com/jobs/123?utm_campaign=spring"
    second = "https://www.example.com/jobs/123"

    assert create_url_hash(first) == create_url_hash(second)


def test_normalize_url_keeps_real_query_parameters():
    url = "https://example.com/jobs?id=42&utm_source=email"

    assert normalize_url(url) == "https://example.com/jobs?id=42"


@pytest.mark.parametrize("url", ["", "not-a-url", "ftp://example.com/job"])
def test_normalize_url_rejects_invalid_urls(url):
    with pytest.raises(ValueError):
        normalize_url(url)