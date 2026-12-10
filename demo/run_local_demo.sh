#!/usr/bin/env bash
# Start the local interactive demo console & n8n stand-ins on http://127.0.0.1:8091/
#   ./demo/run_local_demo.sh mock     # offline deterministic triage (default, no API key)
#   ./demo/run_local_demo.sh openai   # real OpenAI-compatible LLM (reads .env)
set -euo pipefail
cd "$(dirname "$0")"
MODE="${1:-mock}"
echo "Starting Inquiry Triage Console on http://127.0.0.1:8091/ (llm=$MODE)"
exec python3 mock_services.py --llm "$MODE" --port 8091
