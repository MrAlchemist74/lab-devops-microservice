# ---------- Builder stage ----------
FROM python:3.11-slim AS builder

WORKDIR /build

# Build deps for psycopg2 (PostgreSQL driver)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
  && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# Build wheels to avoid keeping build deps in runtime image
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r requirements.txt


# ---------- Runtime stage ----------
FROM python:3.11-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Runtime deps only (libpq for psycopg2)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
  && rm -rf /var/lib/apt/lists/*

# Install dependencies as root (so scripts go to /usr/local/bin)
COPY --from=builder /wheels /wheels
COPY requirements.txt .
RUN pip install --no-cache-dir --find-links=/wheels -r requirements.txt

# Copy app code
COPY app ./app

# Create non-root user
RUN useradd -m appuser
USER appuser

COPY --from=builder /wheels /wheels
COPY requirements.txt .

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "app.main:app", "--host=0.0.0.0", "--port=8000"]
