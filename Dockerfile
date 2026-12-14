# =============================================================================
# STAGE 1: Build do Frontend (React + Vite + Material UI)
# =============================================================================
FROM node:20-alpine AS frontend-builder

WORKDIR /frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# =============================================================================
# STAGE 2: Backend FastAPI + Frontend SPA Unificado (Hostinger / Easypanel)
# =============================================================================
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    BASE_DIR=/app/data \
    FRONTEND_DIST_DIR=/app/frontend_dist \
    USE_SQLITE_FALLBACK=false \
    AUTO_RUN_MIGRATIONS=true \
    SEED_DEMO_DATA=true

RUN apt-get update && apt-get install -y --no-install-recommends \
    postgresql-client \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app/backend

COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ /app/backend/
COPY database/ /app/database/
COPY --from=frontend-builder /frontend/dist /app/frontend_dist

RUN mkdir -p /app/data/uploads /app/data/relatorios /app/data/backups /app/data/logs /app/data/database /app/data/documentacao

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD curl -f http://localhost:8000/api/health || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
