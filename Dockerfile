# Stage 1: Build the React frontend
FROM node:22-bookworm-slim AS frontend-build

WORKDIR /build/frontend

COPY frontend/package.json frontend/package-lock.json ./

RUN npm ci

COPY frontend/ ./

ENV VITE_API_BASE_URL=""
ENV VITE_DEMO_TARGET_ORIGIN="http://127.0.0.1:8000"

ARG VITE_ENABLE_EXTERNAL_TARGETS=false
ENV VITE_ENABLE_EXTERNAL_TARGETS=${VITE_ENABLE_EXTERNAL_TARGETS}

RUN npm run build


# Stage 2: Python and Chromium runtime
FROM python:3.11-slim-bookworm AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright

ENV ENABLE_EXTERNAL_TARGETS="false"

WORKDIR /app/backend

COPY backend/requirements.txt ./

RUN pip install --no-cache-dir -r requirements.txt

RUN apt-get update \
    && apt-get install -y --no-install-recommends libatomic1 util-linux \
    && rm -rf /var/lib/apt/lists/*

RUN python -m playwright install --with-deps chromium

COPY backend/app ./app

COPY --from=frontend-build /build/frontend/dist /app/frontend/dist

RUN groupadd --gid 10001 shipguard \
    && useradd --uid 10001 --gid 10001 \
       --create-home shipguard \
    && mkdir -p /app/backend/storage /app/backend/artifacts \
    && chown -R shipguard:shipguard /app

COPY docker/security/chromium-isolated /usr/local/bin/shipguard-chromium

RUN chmod 755 /usr/local/bin/shipguard-chromium

USER shipguard

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
