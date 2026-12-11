from app.services.analyzer.url_features import extract_url_features
from app.services.analyzer.message_features import extract_message_features
from app.services.analyzer.scoring import score_url, score_message, classify_risk_level


def test_ip_host_detected():
    assert extract_url_features("http://192.168.1.1/login").is_ip_host is True


def test_https_detected():
    assert extract_url_features("https://example.com").uses_https is True


def test_at_symbol_obfuscation_detected():
    assert extract_url_features("http://real-bank.com@evil.tld/login").has_at_symbol is True


def test_subdomain_count():
    assert extract_url_features("https://a.b.c.example.com").subdomain_count == 3


def test_suspicious_tld_detected():
    assert extract_url_features("http://free-prize.xyz").is_suspicious_tld is True


def test_bare_domain_is_parsed():
    assert extract_url_features("example.com/path").host == "example.com"


def test_malformed_url_flagged_not_crashing():
    assert extract_url_features("http://").parse_error is True


def test_safe_url_scores_low():
    score, _ = score_url(extract_url_features("https://www.google.com"))
    assert classify_risk_level(score) == "SAFE"


def test_multi_factor_url_is_dangerous():
    score, factors = score_url(extract_url_features("http://realbank.com@192.168.1.55/login/verify-account"))
    assert classify_risk_level(score) == "DANGEROUS"
    assert {"ip_address_host", "no_https"} <= {f.label for f in factors}


def test_single_keyword_is_not_dangerous():
    score, _ = score_url(extract_url_features("https://www.example.com/account"))
    assert classify_risk_level(score) != "DANGEROUS"


def test_score_is_capped_at_100():
    url = "http://a@1.2.3.4/" + "x/" * 10 + "login-verify-account-secure-update-" + "%41%42" * 3
    score, _ = score_url(extract_url_features(url))
    assert score <= 100


def test_risk_level_boundaries():
    assert [classify_risk_level(s) for s in (0, 29, 30, 59, 60, 100)] == \
        ["SAFE", "SAFE", "SUSPICIOUS", "SUSPICIOUS", "DANGEROUS", "DANGEROUS"]


def test_message_urgency_and_credentials():
    f = extract_message_features("Act now! Please confirm your password.")
    assert f.urgency_hits and f.credential_request_hits


def test_message_sender_lookalike():
    assert extract_message_features("hi", sender="support@paypal-alerts.xyz").sender_lookalike_brand == "paypal"


def test_real_brand_domain_not_flagged_as_lookalike():
    assert extract_message_features("hi", sender="no-reply@paypal.com").sender_lookalike_brand is None


def test_benign_message_is_safe():
    score, _ = score_message(extract_message_features("Hi, lunch tomorrow?"))
    assert classify_risk_level(score) == "SAFE"


def test_phishing_message_is_dangerous():
    text = "URGENT: Your account has been suspended! Verify your password now: http://secure-verify.xyz/login"
    score, _ = score_message(extract_message_features(text, sender="alerts@paypal-secure.xyz"))
    assert classify_risk_level(score) == "DANGEROUS"
