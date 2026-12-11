import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi.errors import RateLimitExceeded

from app.api import analyze, scans, dashboard, threat_intel, health
from app.core.config import get_settings
from app.core.database import init_db
from app.core.limiter import limiter
from app.core.logging_config import configure_logging
from app.core.static import find_dist, mount_frontend

settings = get_settings()
configure_logging("DEBUG" if settings.DEBUG else "INFO")
logger = logging.getLogger(__name__)
MAX_BODY_BYTES = 25_000


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    logger.info("%s API started (environment=%s)", settings.APP_NAME, settings.ENVIRONMENT)
    yield


app = FastAPI(title=settings.APP_NAME, version="1.0.0", lifespan=lifespan,
              description="AI-assisted phishing detection with explainable risk scoring.")
app.state.limiter = limiter


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(status_code=429, content={"detail": "Too many requests. Please slow down and try again shortly."})


@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    # Only expose field/message, never echo raw submitted input back.
    errors = [{"field": ".".join(str(p) for p in e["loc"]), "message": e["msg"]} for e in exc.errors()]
    return JSONResponse(status_code=422, content={"detail": "Invalid request.", "errors": errors})


@app.exception_handler(Exception)
async def unhandled_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "An unexpected error occurred. Please try again."})


@app.middleware("http")
async def limit_body_size(request: Request, call_next):
    cl = request.headers.get("content-length")
    if cl and cl.isdigit() and int(cl) > MAX_BODY_BYTES:
        return JSONResponse(status_code=413, content={"detail": "Request body too large."})
    return await call_next(request)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    if request.url.path.startswith("/api"):
        csp = "default-src 'none'; frame-ancestors 'none'"
    else:
        csp = ("default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
               "script-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'")
    response.headers["Content-Security-Policy"] = csp
    return response


app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins_list, allow_credentials=False,
                   allow_methods=["GET", "POST"], allow_headers=["Content-Type"])

for r in (health.router, analyze.router, scans.router, dashboard.router, threat_intel.router):
    app.include_router(r)


if not mount_frontend(app, find_dist()):
    @app.get("/")
    def root():
        return {"message": "PhishGuard API is running. See /docs for the API reference."}
