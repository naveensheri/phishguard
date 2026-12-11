"""
URL feature extraction.

SSRF safety: this module NEVER makes a network request to the submitted URL. All features come from
string parsing alone. Any future live-fetching must live in a separate sandboxed service.
"""
import re
import ipaddress
from dataclasses import dataclass, field
from urllib.parse import urlparse, parse_qs

from app.services.analyzer.keywords import SUSPICIOUS_KEYWORDS, SUSPICIOUS_TLDS, COMMONLY_IMPERSONATED_BRANDS

ENCODED_CHAR_RE = re.compile(r"%[0-9a-fA-F]{2}")


@dataclass
class URLFeatures:
    raw_url: str
    normalized_url: str
    scheme: str
    host: str
    domain: str
    tld: str
    is_ip_host: bool
    uses_https: bool
    url_length: int
    domain_length: int
    dot_count: int
    subdomain_count: int
    hyphen_count: int
    special_char_count: int
    query_param_count: int
    has_at_symbol: bool
    has_suspicious_encoding: bool
    subdirectory_count: int
    is_suspicious_tld: bool
    matched_keywords: list[str] = field(default_factory=list)
    lookalike_brand: str | None = None
    parse_error: bool = False


def _is_ip(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def _domain_parts(host: str) -> tuple[str, str, int]:
    if not host:
        return "", "", 0
    parts = host.split(".")
    if len(parts) <= 2:
        return host, (parts[-1] if len(parts) == 2 else ""), 0
    return ".".join(parts[-2:]), parts[-1], len(parts) - 2


def _lookalike(host: str, domain: str) -> str | None:
    for brand in COMMONLY_IMPERSONATED_BRANDS:
        if brand in host and not domain.startswith(brand + "."):
            return brand
    return None


def extract_url_features(raw_url: str) -> URLFeatures:
    candidate = raw_url.strip()
    if "://" not in candidate:
        candidate = "http://" + candidate
    try:
        parsed = urlparse(candidate)
        host = (parsed.hostname or "").lower()
    except ValueError:
        parsed = urlparse("")
        host = ""

    is_ip = bool(host) and _is_ip(host)
    domain, tld, subs = ("", "", 0) if is_ip else _domain_parts(host)
    path = parsed.path or ""
    try:
        params = parse_qs(parsed.query)
    except Exception:
        params = {}

    return URLFeatures(
        raw_url=raw_url, normalized_url=candidate, scheme=(parsed.scheme or "").lower(), host=host,
        domain=domain, tld=tld, is_ip_host=is_ip, uses_https=(parsed.scheme or "").lower() == "https",
        url_length=len(candidate), domain_length=len(host), dot_count=host.count("."),
        subdomain_count=subs, hyphen_count=candidate.count("-"),
        special_char_count=sum(1 for c in candidate if c in "!$%^&*()_+={}[]|\\;:\"'<>,?~`"),
        query_param_count=len(params), has_at_symbol="@" in (parsed.netloc or ""),
        has_suspicious_encoding=len(ENCODED_CHAR_RE.findall(candidate)) >= 2,
        subdirectory_count=max(path.count("/") - 1, 0), is_suspicious_tld=tld in SUSPICIOUS_TLDS,
        matched_keywords=[k for k in SUSPICIOUS_KEYWORDS if k in candidate.lower()],
        lookalike_brand=None if is_ip else _lookalike(host, domain), parse_error=not host,
    )
