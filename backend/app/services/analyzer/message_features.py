"""Message / email lexical and sender feature extraction."""
import re
from dataclasses import dataclass, field
from app.services.analyzer.keywords import (
    URGENCY_PHRASES, THREAT_PHRASES, CREDENTIAL_REQUEST_PHRASES, MONEY_REQUEST_PHRASES,
    REWARD_PHRASES, FREE_EMAIL_PROVIDERS, COMMONLY_IMPERSONATED_BRANDS,
)

URL_RE = re.compile(r"https?://[^\s<>\"']+|www\.[^\s<>\"']+", re.IGNORECASE)
EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})")


@dataclass
class MessageFeatures:
    length: int
    urls_found: list[str]
    url_count: int
    sender_domain: str | None
    sender_is_free_provider: bool
    sender_lookalike_brand: str | None
    urgency_hits: list[str] = field(default_factory=list)
    threat_hits: list[str] = field(default_factory=list)
    credential_request_hits: list[str] = field(default_factory=list)
    money_request_hits: list[str] = field(default_factory=list)
    reward_hits: list[str] = field(default_factory=list)
    excessive_punctuation: bool = False
    all_caps_ratio: float = 0.0


def _hits(text: str, phrases: list[str]) -> list[str]:
    return [p for p in phrases if p in text]


def extract_message_features(message: str, sender: str | None = None) -> MessageFeatures:
    low = message.lower()
    urls = URL_RE.findall(message)
    m = EMAIL_RE.search(sender) if sender else None
    sdom = m.group(1).lower() if m else None
    words = message.split()
    caps = [w for w in words if len(w) > 2 and w.isupper()]
    brand = next((b for b in COMMONLY_IMPERSONATED_BRANDS if sdom and b in sdom and not sdom.startswith(b + ".")), None)
    return MessageFeatures(
        length=len(message), urls_found=urls, url_count=len(urls), sender_domain=sdom,
        sender_is_free_provider=bool(sdom and sdom in FREE_EMAIL_PROVIDERS), sender_lookalike_brand=brand,
        urgency_hits=_hits(low, URGENCY_PHRASES), threat_hits=_hits(low, THREAT_PHRASES),
        credential_request_hits=_hits(low, CREDENTIAL_REQUEST_PHRASES),
        money_request_hits=_hits(low, MONEY_REQUEST_PHRASES), reward_hits=_hits(low, REWARD_PHRASES),
        excessive_punctuation=bool(re.search(r"[!?]{3,}", message)),
        all_caps_ratio=(len(caps) / len(words)) if words else 0.0,
    )
