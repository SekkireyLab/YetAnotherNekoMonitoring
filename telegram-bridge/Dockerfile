FROM python:3.13-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && useradd --system --no-create-home --uid 10001 bridge
COPY app.py .

USER bridge
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${BRIDGE_PORT:-8080} --workers 2 --threads 4 --access-logfile - app:app"]
