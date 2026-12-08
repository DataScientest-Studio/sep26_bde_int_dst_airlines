#!/bin/bash
# Runs FastAPI and the Streamlit dashboard side by side in one container.
# If either process exits, the container exits so Docker's restart policy restarts both.

trap 'kill -TERM $(jobs -p) 2>/dev/null' TERM INT

uvicorn src.main:app --host 0.0.0.0 --port 8000 &

streamlit run src/visualization/visualize.py \
    --server.address=0.0.0.0 \
    --server.port=8501 \
    --server.headless=true \
    --browser.gatherUsageStats=false &

wait -n
status=$?
kill -TERM $(jobs -p) 2>/dev/null
wait
exit $status
