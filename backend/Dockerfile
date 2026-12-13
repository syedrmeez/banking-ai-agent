# syntax=docker/dockerfile:1.7

# =============================================================================
# STEP 1 - Base image + OS packages
# This layer only changes when you change the base image or OS packages.
# =============================================================================
FROM python:3.10-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    HF_HOME=/app/.cache/huggingface

WORKDIR /app

# libgomp1 is required at runtime by torch/faiss (used by sentence-transformers)
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# =============================================================================
# STEP 2 - Install dependencies in separate layers
# Each requirements file is copied and installed on its own layer.
# - Change core.txt    -> only core + later layers rebuild
# - Change rag.txt     -> only rag + later layers rebuild (torch/faiss stay cached)
# - Change app code    -> NO dependency layer rebuilds at all (code is copied last)
# The pip cache mount avoids re-downloading unchanged wheels.
# =============================================================================
COPY requirements/core.txt requirements/core.txt
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements/core.txt

COPY requirements/database.txt requirements/database.txt
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements/database.txt

COPY requirements/ai.txt requirements/ai.txt
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements/ai.txt

COPY requirements/rag.txt requirements/rag.txt
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements/rag.txt

COPY requirements/docs.txt requirements/docs.txt
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements/docs.txt

# NEW packages go here -> only this last layer rebuilds, everything above stays cached
COPY requirements/extra.txt requirements/extra.txt
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements/extra.txt

# Dev/optional packages are not needed in production (no frontend, no tests).
# Uncomment only if you want them inside the image.
# COPY requirements/dev.txt requirements/dev.txt
# RUN --mount=type=cache,target=/root/.cache/pip \
#     pip install -r requirements/dev.txt
#
# COPY requirements/optional.txt requirements/optional.txt
# RUN --mount=type=cache,target=/root/.cache/pip \
#     pip install -r requirements/optional.txt

# =============================================================================
# STEP 3 - Copy application code
# This is the most frequently changing layer, so it comes after dependencies.
# Updating your Python code will never reinstall packages.
# =============================================================================
COPY . .

# =============================================================================
# STEP 4 - Non-root user + runtime data directories
# =============================================================================
RUN useradd --create-home --uid 1000 appuser \
    && mkdir -p /app/data /app/documents \
    && chown -R appuser:appuser /app

USER appuser

# =============================================================================
# STEP 5 - Runtime configuration
# Secrets are NOT baked into the image. Pass them at run time with --env-file.
# =============================================================================
EXPOSE 8000

VOLUME ["/app/data"]

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3).status == 200 else 1)"

CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
