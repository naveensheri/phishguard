# One image serves both the API and the built React app on a single port.
FROM node:22-alpine AS web
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt
COPY backend backend
COPY ml ml
# Trains the DEMO model on synthetic data so the ML stage is available. Use a real dataset for real use.
RUN cd ml && python train.py
COPY --from=web /app/frontend/dist frontend/dist
RUN useradd -m app && chown -R app /app
USER app
WORKDIR /app/backend
ENV PORT=8000
EXPOSE 8000
# --proxy-headers: use the real client IP behind the host's proxy (needed for per-IP rate limiting)
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT} --proxy-headers --forwarded-allow-ips='*'"]
