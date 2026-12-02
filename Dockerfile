FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 FLASK_DEBUG=0
WORKDIR /srv/mediturno
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt && useradd --system --uid 10001 appuser
COPY app ./app
EXPOSE 5000
USER appuser
CMD ["python", "-m", "flask", "--app", "app:app", "run", "--host=0.0.0.0", "--port=5000"]
