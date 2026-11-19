FROM python:3.13.9-slim-bookworm AS builder

COPY --from=ghcr.io/astral-sh/uv:0.11.3 /uv /bin/uv

ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    FASTEMBED_CACHE_PATH=/opt/fastembed

WORKDIR /build

COPY pyproject.toml uv.lock ./
COPY packages ./packages
COPY apps/action ./apps/action

RUN uv sync --locked --no-dev --no-editable --package antibody-action

RUN /opt/venv/bin/python -c "from antibody.sources.grouping.embed import FastEmbedEmbedder; FastEmbedEmbedder()"


FROM python:3.13.9-slim-bookworm AS runtime

RUN apt-get update \
    && apt-get install --no-install-recommends --yes git \
    && rm -rf /var/lib/apt/lists/* \
    && git config --system --add safe.directory '*' \
    && useradd --uid 1001 --create-home antibody

COPY --from=builder /opt/venv /opt/venv
COPY --from=builder --chown=antibody:antibody /opt/fastembed /opt/fastembed

ENV PATH="/opt/venv/bin:${PATH}" \
    FASTEMBED_CACHE_PATH=/opt/fastembed \
    PYTHONUNBUFFERED=1

USER antibody

ENTRYPOINT ["antibody", "step"]
