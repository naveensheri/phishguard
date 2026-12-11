"""
Configurable, transparent rule-based scoring. Weights live here (not in API handlers) and every
contributing factor is returned with the score so results are always explainable.
"""
from dataclasses import dataclass
from app.services.analyzer.url_features import URLFeatures
from app.services.analyzer.message_features import MessageFeatures


@dataclass
class Factor:
    label: str
    detail: str
    weight: int
    severity: str


URL_WEIGHTS = {
    "ip_address_host": 25, "no_https": 15, "suspicious_tld": 10, "excessive_subdomains": 10,
    "very_long_url": 10, "suspicious_keywords": 10, "at_symbol": 15, "encoding_anomaly": 10,
    "excessive_subdirectories": 8, "excessive_hyphens": 8, "lookalike_brand": 20,
}
MESSAGE_WEIGHTS = {
    "urgency_language": 15, "threat_language": 15, "credential_request": 25, "money_request": 20,
    "reward_bait": 12, "suspicious_link": 15, "sender_lookalike_brand": 20,
    "sender_free_provider_org_claim": 8, "excessive_punctuation_or_caps": 5, "multiple_links": 8,
}
RISK_LEVEL_THRESHOLDS = {"SAFE": (0, 29), "SUSPICIOUS": (30, 59), "DANGEROUS": (60, 100)}


def classify_risk_level(score: int) -> str:
    if score <= RISK_LEVEL_THRESHOLDS["SAFE"][1]:
        return "SAFE"
    if score <= RISK_LEVEL_THRESHOLDS["SUSPICIOUS"][1]:
        return "SUSPICIOUS"
    return "DANGEROUS"


def _sev(w: int) -> str:
    return "high" if w >= 20 else "medium" if w >= 10 else "low"


def _builder(weights, factors):
    def add(key, detail):
        factors.append(Factor(key, detail, weights[key], _sev(weights[key])))
    return add


def score_url(f: URLFeatures) -> tuple[int, list[Factor]]:
    factors: list[Factor] = []
    add = _builder(URL_WEIGHTS, factors)
    if f.is_ip_host:
        add("ip_address_host", "The domain is a raw IP address instead of a registered name")
    if not f.uses_https and not f.parse_error:
        add("no_https", "The link does not use HTTPS encryption")
    if f.is_suspicious_tld:
        add("suspicious_tld", f"Uses a top-level domain (.{f.tld}) commonly abused for phishing")
    if f.subdomain_count >= 3:
        add("excessive_subdomains", f"Unusually high number of subdomains ({f.subdomain_count})")
    if f.url_length > 90:
        add("very_long_url", f"URL is unusually long ({f.url_length} characters)")
    if f.matched_keywords:
        add("suspicious_keywords", "Contains suspicious keyword(s): " + ", ".join(f.matched_keywords[:5]))
    if f.has_at_symbol:
        add("at_symbol", "URL contains an '@' symbol, often used to hide the real destination")
    if f.has_suspicious_encoding:
        add("encoding_anomaly", "Repeated percent-encoding, often used to obscure content")
    if f.subdirectory_count >= 5:
        add("excessive_subdirectories", f"Unusually deep path ({f.subdirectory_count} segments)")
    if f.hyphen_count >= 4:
        add("excessive_hyphens", f"Many hyphens in the URL ({f.hyphen_count})")
    if f.lookalike_brand:
        add("lookalike_brand", f"Mimics the brand '{f.lookalike_brand}' but is not its official domain")
    return min(sum(x.weight for x in factors), 100), factors


def score_message(f: MessageFeatures) -> tuple[int, list[Factor]]:
    factors: list[Factor] = []
    add = _builder(MESSAGE_WEIGHTS, factors)
    if f.urgency_hits:
        add("urgency_language", f'Urgency language detected: "{f.urgency_hits[0]}"')
    if f.threat_hits:
        add("threat_language", f'Threatening language detected: "{f.threat_hits[0]}"')
    if f.credential_request_hits:
        add("credential_request", "Requests login credentials or sensitive personal data")
    if f.money_request_hits:
        add("money_request", "Requests payment, wire transfer, or gift cards")
    if f.reward_hits:
        add("reward_bait", "Dangles an unexpected prize or reward")
    if f.url_count == 1:
        add("suspicious_link", "Contains a link to an external URL")
    elif f.url_count > 1:
        add("multiple_links", f"Contains multiple external links ({f.url_count})")
    if f.sender_lookalike_brand:
        add("sender_lookalike_brand", f"Sender domain resembles '{f.sender_lookalike_brand}' but is not its official domain")
    if f.sender_is_free_provider:
        add("sender_free_provider_org_claim", "Sender uses a free consumer email provider")
    if f.excessive_punctuation or f.all_caps_ratio > 0.15:
        add("excessive_punctuation_or_caps", "Excessive punctuation or capitalization")
    return min(sum(x.weight for x in factors), 100), factors


def recommended_action(level: str, input_type: str) -> str:
    msg = input_type == "message"
    if level == "DANGEROUS":
        return ("Do not click any links or reply with personal information. Verify the sender through an official channel."
                if msg else "Do not visit this link or enter any credentials. Report it to your security team.")
    if level == "SUSPICIOUS":
        return ("Treat this message with caution. Verify the sender independently before clicking links or replying."
                if msg else "Proceed with caution. Verify the domain independently before entering any information.")
    return "No strong indicators of phishing were found. Standard browsing precautions still apply."
