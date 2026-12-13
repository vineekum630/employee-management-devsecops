FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY backend/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt \
    && addgroup --system app \
    && adduser --system --ingroup app app

COPY --chown=app:app backend/app /app/backend/app
COPY --chown=app:app backend/migrations /app/backend/migrations
COPY --chown=app:app backend/alembic.ini /app/backend/alembic.ini
COPY --chown=app:app frontend /app/frontend

WORKDIR /app/backend
USER app:app

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=20s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health/live', timeout=2)"]

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
