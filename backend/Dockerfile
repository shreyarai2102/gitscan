# syntax=docker/dockerfile:1

# ---------------------------------------------------------------------------
# Stage 1: build an isolated virtual environment.
# ---------------------------------------------------------------------------
FROM python:3.12-slim-bookworm AS dependencies

ENV PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONDONTWRITEBYTECODE=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential \
    && rm -rf /var/lib/apt/lists/*

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:${PATH}"

COPY requirements.txt /tmp/requirements.txt
RUN python -m pip install -r /tmp/requirements.txt

# ---------------------------------------------------------------------------
# Stage 2: runtime image.
# ---------------------------------------------------------------------------
FROM python:3.12-slim-bookworm AS runtime

ARG TARGETARCH=amd64

# CodeQL is optional. The slim image skips the large download.
ARG INSTALL_CODEQL=false
ARG CODEQL_VERSION=2.27.6
ARG CODEQL_SHA256=6c79af6d18c48f23a05fc11810f35061a70134b9e143dd40d8e563703af1525a
ARG CODEQL_ARM64_SHA256=43a11308c1821029d748db1289627c789b84c86469e6d38dd4d1643015220c9a

# Gitleaks is small and always installed.
ARG GITLEAKS_VERSION=8.30.1
ARG GITLEAKS_SHA256=551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb
ARG GITLEAKS_ARM64_SHA256=e4a487ee7ccd7d3a7f7ec08657610aa3606637dab924210b3aee62570fb4b080

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    PATH="/opt/venv/bin:${PATH}" \
    ENABLE_CODEQL=${INSTALL_CODEQL} \
    CODEQL_EXE=/opt/codeql/codeql/codeql \
    GITLEAKS_EXE=/usr/local/bin/gitleaks

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        ca-certificates \
        curl \
        tar \
        unzip \
    && rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    case "${TARGETARCH}" in \
      amd64) GITLEAKS_ARCH=x64; GITLEAKS_SHA="${GITLEAKS_SHA256}" ;; \
      arm64) GITLEAKS_ARCH=arm64; GITLEAKS_SHA="${GITLEAKS_ARM64_SHA256}" ;; \
      *) echo "Unsupported TARGETARCH: ${TARGETARCH}" >&2; exit 1 ;; \
    esac; \
    curl -fsSL -o /tmp/gitleaks.tar.gz \
      "https://github.com/gitleaks/gitleaks/releases/download/v${GITLEAKS_VERSION}/gitleaks_${GITLEAKS_VERSION}_linux_${GITLEAKS_ARCH}.tar.gz"; \
    echo "${GITLEAKS_SHA}  /tmp/gitleaks.tar.gz" | sha256sum -c -; \
    tar -xzf /tmp/gitleaks.tar.gz -C /usr/local/bin gitleaks; \
    chmod 0755 /usr/local/bin/gitleaks; \
    rm -f /tmp/gitleaks.tar.gz

RUN set -eux; \
    if [ "${INSTALL_CODEQL}" = "true" ]; then \
      case "${TARGETARCH}" in \
        amd64) CODEQL_PACKAGE=codeql-linux64.zip; CODEQL_SHA="${CODEQL_SHA256}" ;; \
        arm64) CODEQL_PACKAGE=codeql-linux-arm64.zip; CODEQL_SHA="${CODEQL_ARM64_SHA256}" ;; \
        *) echo "Unsupported TARGETARCH: ${TARGETARCH}" >&2; exit 1 ;; \
      esac; \
      curl -fsSL -o /tmp/codeql.zip \
        "https://github.com/github/codeql-cli-binaries/releases/download/v${CODEQL_VERSION}/${CODEQL_PACKAGE}"; \
      echo "${CODEQL_SHA}  /tmp/codeql.zip" | sha256sum -c -; \
      mkdir -p /opt/codeql; \
      unzip -q /tmp/codeql.zip -d /opt/codeql; \
      chmod -R a+rX /opt/codeql; \
      chmod 0755 /opt/codeql/codeql/codeql; \
      rm -f /tmp/codeql.zip; \
    fi

RUN groupadd --gid 10001 gitscan \
    && useradd --uid 10001 --gid gitscan \
        --create-home --home-dir /home/gitscan gitscan

COPY --from=dependencies /opt/venv /opt/venv

WORKDIR /app
# Build context is ./backend, so copy its contents into /app/backend.
COPY --chown=gitscan:gitscan . /app/backend
RUN chmod 0755 /app/backend/entrypoint.sh

USER gitscan

# CodeQL CLI bundles no longer ship the standard query suites. Download the
# Python pack into the runtime user's cache at build time so scans work
# offline. The pack is only needed by the full image.
RUN if [ "${INSTALL_CODEQL}" = "true" ]; then \
      /opt/codeql/codeql/codeql pack download codeql/python-queries; \
    fi

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=45s --retries=3 \
    CMD curl -fsS http://127.0.0.1:8000/health > /dev/null || exit 1

ENTRYPOINT ["/app/backend/entrypoint.sh"]
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1", "--proxy-headers", "--forwarded-allow-ips=*"]
