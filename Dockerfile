FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    TZ=Europe/Berlin

WORKDIR /app

RUN apt-get update && apt-get install -y cron tzdata

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
COPY crontab /etc/cron.d/airlines

# Default: FastAPI + Streamlit. The scheduler overrides this in docker-compose.yml.
CMD ["sh", "-c", "uvicorn src.main:app --host 0.0.0.0 --port 8000 & streamlit run src/visualization/visualize.py --server.address=0.0.0.0 --server.port=8501"]
