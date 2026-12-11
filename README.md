# PhishGuard

**AI-Powered Phishing Detection Platform** — analyzes URLs and messages and explains *why* something looks suspicious.

> PhishGuard reports **risk indicators, not guarantees**. It can miss real threats and flag legitimate ones.

## Features
- **URL analysis** — structural feature extraction (length, subdomains, IP hosts, `@` tricks, encoding, TLD, keywords, lookalike brands)
- **Explainable risk scoring** — 0–100 score, SAFE / SUSPICIOUS / DANGEROUS, confidence, per-factor `+weight` breakdown, recommended action
- **Message analyzer** — urgency, threats, credential/money requests, reward bait, links, sender lookalike and free-provider checks
- **Machine learning** — scikit-learn RandomForest plugged into the same pipeline; rule score, ML prediction and combined score are shown separately
- **Scan history** — search, filter by risk level and date, detail view; message bodies are **not stored by default**
- **Threat intelligence page** and **dashboard** with Recharts (risk distribution, activity, indicators)
- **Demo mode** — one-click Safe / Suspicious / Dangerous samples using reserved example domains and TEST-NET addresses only

## Architecture
```
 React + TS + Tailwind (Vite)                 FastAPI backend
 ┌──────────────────────────┐   /api/*   ┌────────────────────────────────────────────┐
 │ Dashboard · Scanner      │──────────▶ │ api/  (validation, rate limit, errors)     │
 │ Analyzer · History · TI  │            │   │                                        │
 └──────────────────────────┘            │   ▼                                        │
                                         │ services/analyzer                          │
   URL / message                         │  features ─▶ rule engine ─▶ aggregation ─▶ result
        │                                │                 ▲              ▲           │
        └────────────────────────────────│                 │        services/ml        │
                                         │                 │   (optional model.pkl)    │
                                         │ services/threat_intelligence (local-first) │
                                         │ SQLAlchemy ─▶ SQLite (PostgreSQL-ready)    │
                                         └────────────────────────────────────────────┘
 ml/  train.py · predict.py · features.py · dataset/   (offline training pipeline)
```

## Installation
Requires Python 3.11+ and Node 20+.
```bash
# Backend
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env

# ML demo model (synthetic data)
cd ../ml && python train.py && cd ..

# Frontend
cd frontend && npm install
```

## Running locally
```bash
# Terminal 1 — API on :8000  (docs at http://localhost:8000/docs)
cd backend && source venv/bin/activate
uvicorn app.main:app --reload --port 8000

# Terminal 2 — UI on :5173 (proxies /api to :8000)
cd frontend && npm run dev
```
Open http://localhost:5173 and click a **Demo mode** chip. No API keys or login are needed.

### Docker (single container: API + UI on one port)
```bash
cp .env.example .env
docker compose up --build      # http://localhost:8080
```

## Deploying a live demo
The backend also serves the built frontend, so a deploy is one service at one URL.

**Render (free tier):** push the repo to GitHub → Render dashboard → *New → Blueprint* → select the repo. `render.yaml` configures the rest. The URL looks like `https://phishguard-xxxx.onrender.com`.

Things to know before putting it on a resume:
- Free tiers **sleep after inactivity** (first load can take ~30–60 s) — open it yourself shortly before sharing it.
- Container storage is **ephemeral**: scan history resets on redeploy/restart. Use `DATABASE_URL` with a managed PostgreSQL for persistence (needs `psycopg2-binary` added to requirements).
- History is **global and unauthenticated** — every visitor sees everyone's scans. Fine for a demo; don't invite people to paste real private data.
- Behind a platform proxy the app reads the client IP from `X-Forwarded-For` (`--proxy-headers`) for rate limiting; only deploy it behind a proxy you trust.

## Tests
```bash
cd backend && source venv/bin/activate && pytest -v     # 44 backend tests
cd frontend && npm test                                  # 6 UI flow tests (needs the backend running on :8000)
```

## Environment variables
See [`.env.example`](.env.example). Key settings: `DATABASE_URL`, `ALLOWED_ORIGINS`, `RATE_LIMIT_PER_MINUTE`, `ML_ENABLED`, `STORE_RAW_MESSAGE_CONTENT`, and optional `THREAT_INTEL_*`. Secrets are read from the environment only.

## ML training
The bundled model is trained on a **synthetic** dataset so the pipeline runs out of the box. Its near-perfect held-out score is meaningless for real-world accuracy because the synthetic classes are trivially separable. For a credible model:
```bash
cd ml
python train.py --dataset /path/to/real.csv      # columns: url,label   (1 = phishing, 0 = legitimate)
python train.py --dataset real.csv --model logistic_regression
```
Suitable sources: PhishTank, OpenPhish, UCI "Phishing Websites". Training reuses the backend's feature extractor so training and serving cannot drift. If `ml/model.pkl` is missing, the app falls back to the rule engine automatically.

## Security considerations
- **SSRF** — the server never fetches or visits submitted URLs; every feature comes from string parsing. Live fetching, if added, must live in a sandboxed service (private-IP blocking, timeouts, redirect and protocol limits).
- **XSS** — React escapes all rendered values; no `dangerouslySetInnerHTML`. API responses are JSON with `nosniff` and a restrictive CSP.
- **Injection** — all DB access goes through the SQLAlchemy ORM with bound parameters; filters are validated against allow-lists.
- **API abuse** — `POST /api/analyze/*` is rate-limited per IP (30/min); request bodies over ~25 KB are rejected (413); field lengths are capped.
- **Malicious input** — validation errors never echo raw input back; unhandled errors return a generic message and are logged server-side.
- **Privacy** — message bodies are not persisted unless `STORE_RAW_MESSAGE_CONTENT=true` *and* the request opts in; they are never returned by the API.
- **CORS** — explicit origin allow-list, GET/POST only, no credentials.

## Known limitations
- No domain-age, WHOIS, DNS, or live reputation lookups, and no redirect following. These require outbound requests to attacker-influenced hosts and were deliberately left out of the MVP.
- Threat-intelligence "known malicious domains" are demo placeholders (reserved domains); the external-feed hook is not implemented.
- Message analysis is heuristic keyword/sender matching with no ML model.
- The rate limiter is in-memory and per-process; use a shared store (e.g. Redis) when running multiple workers. Only the analyze endpoints are limited.
- Scan history is global (no authentication), so all users share one history.

## Future improvements
Browser extension · email plugin · real-time threat-intelligence feeds · advanced ML models (character-level / transformer) · QR code analysis · mobile app · enterprise dashboard with authentication
