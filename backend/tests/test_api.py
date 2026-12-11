def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"


def test_url_safe(client):
    r = client.post("/api/analyze/url", json={"url": "https://www.google.com"})
    assert r.status_code == 200 and r.json()["risk_level"] == "SAFE"


def test_url_dangerous_has_reasons(client):
    r = client.post("/api/analyze/url", json={"url": "http://realbank.com@192.168.1.55/login/verify"})
    body = r.json()
    assert body["risk_level"] == "DANGEROUS" and body["reasons"]


def test_url_empty_rejected(client):
    assert client.post("/api/analyze/url", json={"url": ""}).status_code == 422


def test_url_whitespace_only_rejected(client):
    assert client.post("/api/analyze/url", json={"url": "    "}).status_code == 422


def test_url_missing_field_rejected(client):
    assert client.post("/api/analyze/url", json={}).status_code == 422


def test_url_oversized_rejected(client):
    assert client.post("/api/analyze/url", json={"url": "http://x.com/" + "a" * 5000}).status_code in (413, 422)


def test_invalid_json_rejected(client):
    r = client.post("/api/analyze/url", content=b"not json", headers={"Content-Type": "application/json"})
    assert r.status_code == 422


def test_oversized_body_rejected_with_413(client):
    r = client.post("/api/analyze/message", json={"message": "a" * 30000})
    assert r.status_code == 413


def test_unsupported_protocol_does_not_crash(client):
    r = client.post("/api/analyze/url", json={"url": "javascript:alert(1)"})
    assert r.status_code == 200


def test_sql_injection_string_is_inert(client):
    assert client.post("/api/analyze/url", json={"url": "http://e.com/'; DROP TABLE scans;--"}).status_code == 200
    assert client.get("/api/scans").status_code == 200


def test_sql_injection_in_search_param_is_inert(client):
    client.post("/api/analyze/url", json={"url": "https://example.com"})
    r = client.get("/api/scans", params={"q": "' OR 1=1 --"})
    assert r.status_code == 200 and r.json() == []


def test_xss_payload_returned_as_data_only(client):
    r = client.post("/api/analyze/url", json={"url": "http://example.com/<script>alert(1)</script>"})
    assert r.status_code == 200 and r.headers["content-type"].startswith("application/json")
    assert r.headers["x-content-type-options"] == "nosniff"


def test_message_dangerous(client):
    r = client.post("/api/analyze/message", json={
        "message": "URGENT: verify your password immediately or your account will be suspended. http://evil.xyz/login"})
    assert r.json()["risk_level"] == "DANGEROUS"


def test_message_empty_rejected(client):
    assert client.post("/api/analyze/message", json={"message": ""}).status_code == 422


def test_raw_message_not_stored_or_exposed_by_default(client):
    sid = client.post("/api/analyze/message", json={"message": "private text", "store_raw_content": True}).json()["scan_id"]
    detail = client.get(f"/api/scans/{sid}").json()
    assert "raw_content" not in detail and "private text" not in str(detail)


def test_scan_detail_and_404(client):
    sid = client.post("/api/analyze/url", json={"url": "https://example.com"}).json()["scan_id"]
    assert client.get(f"/api/scans/{sid}").status_code == 200
    assert client.get("/api/scans/nope").status_code == 404


def test_history_filter_and_search(client):
    client.post("/api/analyze/url", json={"url": "https://www.google.com"})
    client.post("/api/analyze/url", json={"url": "http://realbank.com@192.168.1.55/login/verify"})
    safe = client.get("/api/scans", params={"risk_level": "SAFE"}).json()
    assert safe and all(s["risk_level"] == "SAFE" for s in safe)
    assert len(client.get("/api/scans", params={"q": "google"}).json()) == 1
    assert len(client.get("/api/scans", params={"days": 1}).json()) == 2


def test_history_invalid_filter_rejected(client):
    assert client.get("/api/scans", params={"risk_level": "BOGUS"}).status_code == 422


def test_dashboard_stats(client):
    client.post("/api/analyze/url", json={"url": "https://www.google.com"})
    client.post("/api/analyze/url", json={"url": "http://realbank.com@192.168.1.55/login/verify"})
    s = client.get("/api/dashboard/stats").json()
    assert s["total_scans"] == 2 and len(s["scan_activity"]) == 14 and s["top_indicators"]


def test_threat_intel_local_fallback(client):
    b = client.get("/api/threat-intelligence").json()
    assert b["source"] == "local" and isinstance(b["known_malicious_domains"], list)
