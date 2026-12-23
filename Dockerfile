# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
#
# Reproducible container for the cellular-inference-mesh simulator.
#
# Runs the test suite, the smoke simulation (default command) or the canonical 300-replicate
# Monte-Carlo in the sealed environment: Python 3.14.10 (the interpreter of the sealed run in
# runs/) and the packages of requirements.lock, installed from hash-pinned files.
#
# Build and run:
#   docker build -t cellular-inference-mesh:0.4.1 .
#   docker run --rm cellular-inference-mesh:0.4.1                       # smoke test
#   docker run --rm cellular-inference-mesh:0.4.1 python -m pytest      # test suite
#   docker run --rm -v "$PWD/output:/app/output" cellular-inference-mesh:0.4.1 \
#       python -m src.main --replicates 300 --duration 1800 --workers 8
#
# Author: Carlos Ulisses Flores (Codex Hash Research Laboratory),
# ORCID https://orcid.org/0000-0002-6034-7765.
# Repository: https://github.com/ulissesflores/cellular-inference-mesh

# python:3.14.10-slim, multi-architecture index pinned by digest
FROM python:3.14.10-slim@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604

LABEL org.opencontainers.image.title="cellular-inference-mesh"
LABEL org.opencontainers.image.description="Discrete-event simulator of an edge-cloud inference mesh and the analysis that re-examines its saturation conjecture"
LABEL org.opencontainers.image.authors="Carlos Ulisses Flores (https://orcid.org/0000-0002-6034-7765)"
LABEL org.opencontainers.image.source="https://github.com/ulissesflores/cellular-inference-mesh"
LABEL org.opencontainers.image.licenses="Apache-2.0"
LABEL org.opencontainers.image.version="0.4.1"

WORKDIR /app

# Dependencies first (cache layer), every file checked against its SHA-256.
COPY .github/requirements/ci.txt ./requirements-hashed.txt
RUN python -m pip install --no-cache-dir --require-hashes --no-deps -r requirements-hashed.txt

COPY src/ ./src/
COPY tests/ ./tests/
COPY scripts/ ./scripts/
COPY analysis/ ./analysis/
COPY output/ ./output/
COPY assets/brand/make_brand.py ./assets/brand/make_brand.py
COPY runs/ ./runs/
COPY run_all.py pyproject.toml CITATION.cff LICENSE README.md ./

ENV PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    MPLBACKEND=Agg

# Unprivileged user for the default command.
RUN useradd --create-home --uid 10001 mesh && chown -R mesh /app
USER mesh

CMD ["python", "-m", "src.main", "--smoke"]
