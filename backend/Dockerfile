FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY backend/requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

RUN groupadd --system appgroup \
    && useradd --system --gid appgroup \
       --create-home appuser

COPY --chown=appuser:appgroup backend/ /app/backend/
COPY --chown=appuser:appgroup scripts/ /app/scripts/

RUN mkdir -p /app/data/vector_store \
    /app/data/processed \
    /app/results/evaluations \
    && chown -R appuser:appgroup /app/data /app/results

COPY --chown=appuser:appgroup data/knowledge_base/ /app/data/knowledge_base/

USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s \
    --start-period=30s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)" || exit 1

CMD ["python", "-m", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
