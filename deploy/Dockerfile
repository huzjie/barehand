# syntax=docker/dockerfile:1
FROM python:3.12-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends bash grep sed gawk findutils ca-certificates \
 && rm -rf /var/lib/apt/lists/*

RUN useradd --create-home --uid 10001 runner
WORKDIR /app

COPY --chown=runner:runner barehand ./barehand
COPY --chown=runner:runner configs ./configs
COPY --chown=runner:runner pyproject.toml README.md ./
COPY --chown=runner:runner deploy/entrypoint.sh /usr/local/bin/entrypoint

RUN chmod +x /usr/local/bin/entrypoint \
 && python -m compileall -q barehand

USER runner
ENV PYTHONUNBUFFERED=1 \
    BAREHAND_WORKSPACE=/work

WORKDIR /work
ENTRYPOINT ["/usr/local/bin/entrypoint"]
CMD ["python", "-m", "barehand", "doctor"]
