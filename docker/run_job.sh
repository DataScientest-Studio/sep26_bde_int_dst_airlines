#!/bin/sh
# Usage: run_job.sh <log-name> <working-dir> <command...>
# Loads the container's environment (cron starts jobs with an empty one),
# runs the command from <working-dir> and appends its output to /var/log/airlines/<log-name>.log.
. /etc/airlines.env

name="$1"
workdir="$2"
shift 2
log="/var/log/airlines/${name}.log"

cd "$workdir" || exit 1
{
    echo "=== $(date '+%Y-%m-%d %H:%M:%S %Z') start: $*"
    "$@"
    rc=$?
    echo "=== $(date '+%Y-%m-%d %H:%M:%S %Z') finished with exit code $rc"
} >> "$log" 2>&1
exit $rc
