import hashlib
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


TRACKING_PARAMS = {
    "fbclid",
    "gclid",
    "igshid",
    "ref",
    "source",
}


def normalize_url(url: str) -> str:
    parts = urlsplit(url.strip())

    if parts.scheme.lower() not in {"http", "https"} or not parts.netloc:
        raise ValueError("A valid HTTP or HTTPS job URL is required")

    hostname = (parts.hostname or "").lower()
    if hostname.startswith("www."):
        hostname = hostname[4:]

    port = parts.port
    netloc = hostname if port is None else f"{hostname}:{port}"

    query_params = []
    for key, value in parse_qsl(parts.query, keep_blank_values=True):
        key_lower = key.lower()
        if key_lower.startswith("utm_") or key_lower in TRACKING_PARAMS:
            continue
        query_params.append((key, value))

    clean_query = urlencode(sorted(query_params))
    clean_path = parts.path.rstrip("/") or "/"

    return urlunsplit((
        parts.scheme.lower(),
        netloc,
        clean_path,
        clean_query,
        "",  # Drop URL fragment
    ))


def create_url_hash(url: str) -> str:
    normalized = normalize_url(url)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()