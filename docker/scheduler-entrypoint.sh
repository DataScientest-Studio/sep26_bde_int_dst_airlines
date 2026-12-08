#!/bin/sh
set -e

# cron does not pass the container's environment to jobs: save it for run_job.sh to load.
python - <<'PY'
import os, shlex
skip = {"PWD", "OLDPWD", "SHLVL", "_", "HOSTNAME"}
with open("/etc/airlines.env", "w", encoding="utf-8") as f:
    for key, value in os.environ.items():
        if key.isidentifier() and key not in skip:
            f.write(f"export {key}={shlex.quote(value)}\n")
PY
chmod 600 /etc/airlines.env

mkdir -p /var/log/airlines
echo "Scheduler started at $(date '+%Y-%m-%d %H:%M:%S %Z'); jobs:"
grep -v '^\s*#' /etc/cron.d/airlines | grep -v '^\s*$'

# Run cron in the foreground as the container's main process
exec cron -f
