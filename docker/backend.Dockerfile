# RoboCopilot-X — backend image
# Multi-stage to keep the runtime image lean.

FROM python:3.11-slim AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# System deps required for httpx + tokenizers + healthcheck (curl)
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential curl && \
    rm -rf /var/lib/apt/lists/*

COPY backend/pyproject.toml /app/backend/pyproject.toml
COPY backend/robocopilot     /app/backend/robocopilot

RUN pip install --upgrade pip && \
    pip install /app/backend

# ---- runtime ----
FROM python:3.11-slim AS runtime
RUN apt-get update && apt-get install -y --no-install-recommends curl && \
    rm -rf /var/lib/apt/lists/*

COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin/uvicorn /usr/local/bin/uvicorn

WORKDIR /app
COPY agents          /app/agents
COPY prompts         /app/prompts
COPY ros_templates   /app/ros_templates
COPY isaac_templates /app/isaac_templates
COPY backend         /app/backend

ENV PYTHONPATH=/app/backend:/app
ENV ROBOCOPILOT_WORKSPACE_DIR=/workspace
RUN mkdir -p /workspace

EXPOSE 8000
CMD ["uvicorn", "robocopilot.main:app", "--host", "0.0.0.0", "--port", "8000"]