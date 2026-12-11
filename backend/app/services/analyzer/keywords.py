"""Keyword lists for weighted (never absolute) suspicious-content scoring."""

SUSPICIOUS_KEYWORDS = [
    "login", "verify", "account", "password", "security", "update", "banking", "payment",
    "suspended", "urgent", "confirm", "authentication", "wallet", "free", "reward", "signin",
    "secure", "billing", "invoice", "unlock", "prize", "winner",
]
URGENCY_PHRASES = [
    "act now", "immediately", "urgent", "within 24 hours", "final notice", "account will be closed",
    "account will be suspended", "verify now", "immediate action required", "unusual activity",
    "expires today", "last chance",
]
THREAT_PHRASES = [
    "legal action", "suspended", "terminated", "penalty", "fined", "your account has been locked",
    "unauthorized access detected",
]
CREDENTIAL_REQUEST_PHRASES = [
    "enter your password", "confirm your password", "verify your password", "verify your identity",
    "enter your ssn", "social security number", "confirm your card", "card number", "cvv",
    "pin number", "login credentials", "update your billing",
]
MONEY_REQUEST_PHRASES = [
    "wire transfer", "gift card", "bitcoin", "crypto payment", "send payment", "processing fee",
    "claim your refund", "lottery", "inheritance", "western union",
]
REWARD_PHRASES = [
    "you have been selected", "claim your prize", "free gift", "you won", "you have won",
    "congratulations you", "exclusive reward",
]
SUSPICIOUS_TLDS = {"xyz", "top", "gq", "tk", "ml", "ga", "cf", "work", "click", "link", "loan", "win",
                   "download", "review", "country", "kim", "party", "science"}
FREE_EMAIL_PROVIDERS = {"gmail.com", "yahoo.com", "outlook.com", "hotmail.com", "aol.com", "protonmail.com",
                        "mail.com", "gmx.com", "icloud.com", "yandex.com"}
# Used only to detect lookalike domains, never to flag a brand's real domain.
COMMONLY_IMPERSONATED_BRANDS = ["paypal", "microsoft", "apple", "amazon", "google", "netflix", "bankofamerica",
                                "wellsfargo", "chase", "facebook", "instagram", "coinbase", "dhl", "fedex"]
