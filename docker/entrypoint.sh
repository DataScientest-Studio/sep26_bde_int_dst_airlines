#!/bin/sh
set -e

# Export runtime environment variables cleanly for cron jobs
/usr/local/bin/python -c '
import os
with open("/etc/environment", "w", encoding="utf-8") as f:
    for k, v in os.environ.items():
        if k.isidentifier() and "\n" not in v and "\r" not in v:
            escaped = v.replace("\\", "\\\\").replace("\"", "\\\"")
            f.write(f"{k}=\"{escaped}\"\n")
'
chmod 600 /etc/environment

# Start cron service in the background
service cron start

# Launch FastAPI (src/main.py) in the foreground as PID 1 via exec
exec uvicorn src.main:app --host 0.0.0.0 --port 8000
