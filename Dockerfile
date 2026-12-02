FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 FLASK_DEBUG=0
WORKDIR /srv/mediturno
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt \
    && useradd --system --uid 10001 appuser \
    && mkdir -p /srv/mediturno/instance \
    && chown -R appuser:appuser /srv/mediturno/instance
COPY app ./app
COPY data ./data
EXPOSE 5000
USER appuser
CMD ["gunicorn", "--bind=0.0.0.0:5000", "--workers=2", "app:app"]
