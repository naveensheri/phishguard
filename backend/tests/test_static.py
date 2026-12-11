from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.static import mount_frontend


def _client(tmp_path):
    (tmp_path / "assets").mkdir()
    (tmp_path / "index.html").write_text("<html>SPA</html>")
    (tmp_path / "assets" / "app.js").write_text("console.log(1)")
    (tmp_path.parent / "secret.txt").write_text("top secret")
    app = FastAPI()

    @app.get("/api/ping")
    def ping():
        return {"ok": True}

    assert mount_frontend(app, tmp_path.resolve())
    return TestClient(app)


def test_index_and_spa_fallback(tmp_path):
    c = _client(tmp_path)
    assert "SPA" in c.get("/").text
    assert "SPA" in c.get("/history").text  # client-side route


def test_static_asset_served(tmp_path):
    assert _client(tmp_path).get("/assets/app.js").text == "console.log(1)"


def test_api_routes_not_swallowed(tmp_path):
    c = _client(tmp_path)
    assert c.get("/api/ping").json() == {"ok": True}
    assert c.get("/api/does-not-exist").status_code == 404


def test_path_traversal_blocked(tmp_path):
    c = _client(tmp_path)
    for p in ("/../secret.txt", "/%2e%2e/secret.txt", "/assets/../../secret.txt"):
        assert "top secret" not in c.get(p).text


def test_no_dist_means_no_mount(tmp_path):
    assert mount_frontend(FastAPI(), None) is False
