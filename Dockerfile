FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    TZ=Europe/Berlin

WORKDIR /app

# Set up scheduler
RUN apt-get update && apt-get install -y --no-install-recommends \
        cron \
        tzdata \
    && ln -snf /usr/share/zoneinfo/$TZ /etc/localtime \
    && echo "$TZ" > /etc/timezone \
    && rm -rf /var/lib/apt/lists/*

# Install Python packages
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy project source code (.env and credentials*.json are excluded by .dockerignore)
COPY . .

# Cron schedule and helper scripts
RUN install -m 0644 docker/crontab /etc/cron.d/airlines && \
    chmod +x docker/*.sh && \
    mkdir -p /var/log/airlines

EXPOSE 8000 8501

CMD ["/app/docker/app-entrypoint.sh"]
