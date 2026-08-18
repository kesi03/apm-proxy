# syntax=docker/dockerfile:1
FROM python:3.12-slim AS base

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    POETRY_VIRTUALENVS_CREATE=false

WORKDIR /app

# System deps (optional, but good for uvicorn performance/logging)
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy project
COPY pyproject.toml .
COPY apm_proxy ./apm_proxy

# Install dependencies + package
RUN pip install --upgrade pip && \
    pip install . 

# Default runtime env (can be overridden at run time)
ENV APM_PORT=8200
ENV APM_SAVE_DIR=/app/apm_logs

# Create logs dir
RUN mkdir -p /app/apm_logs

EXPOSE 8200

# Entrypoint: use CLI so all flags work
ENTRYPOINT ["apm-proxy"]
CMD ["--host", "0.0.0.0"]
