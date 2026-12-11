def test_rate_limit_returns_429(client):
    from app.core.limiter import limiter
    limiter.reset()
    codes = [client.post("/api/analyze/url", json={"url": "https://example.com"}).status_code for _ in range(35)]
    assert 429 in codes
    limiter.reset()
