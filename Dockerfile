FROM python:3.15.2-slim-trixie

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

RUN groupadd --system bioconsent \
    && useradd --system \
       --gid bioconsent \
       --no-create-home bioconsent

COPY pyproject.toml README.md LICENSE ./

COPY src/biometric_consent/ ./src/biometric_consent/

RUN python -m pip install \
    --no-cache-dir \
    --only-binary=:all: . \
    && python -m pip check

COPY scripts/verify-postgres-security.py ./scripts/

USER bioconsent

EXPOSE 8000

CMD ["python", "-m", "uvicorn", \
     "biometric_consent.api:create_demo_app", \
     "--factory", "--host", "0.0.0.0", \
     "--port", "8000", "--workers", "1"]
