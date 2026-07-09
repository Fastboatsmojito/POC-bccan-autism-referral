# Single-container image: build the React SPA, then serve it + the API from FastAPI.
# Build context is the REPO ROOT (needs skills/ and specialized/):
#   docker build -f specialized/bc_autism_triage/app/Dockerfile -t bc-autism-triage .

# --- Stage 1: build the frontend ---
FROM node:20-alpine AS frontend
WORKDIR /ui
COPY specialized/bc_autism_triage/app/frontend/package.json ./package.json
RUN npm install
COPY specialized/bc_autism_triage/app/frontend/ ./
RUN npm run build

# --- Stage 2: python runtime ---
FROM python:3.11-slim AS runtime
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/app PORT=8000
WORKDIR /app

COPY specialized/bc_autism_triage/app/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# App code + the shared skills it reuses.
COPY skills/ ./skills/
COPY specialized/__init__.py ./specialized/__init__.py
COPY specialized/bc_autism_triage/ ./specialized/bc_autism_triage/

# Built SPA served by FastAPI (see main.py static mount).
COPY --from=frontend /ui/dist ./specialized/bc_autism_triage/app/backend/static

EXPOSE 8000
CMD ["sh", "-c", "uvicorn specialized.bc_autism_triage.app.backend.main:app --host 0.0.0.0 --port ${PORT}"]
