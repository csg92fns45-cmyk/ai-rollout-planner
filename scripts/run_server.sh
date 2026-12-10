#!/usr/bin/env bash
# Launch the MCP server for Claude Code: install dependencies first (output to stderr,
# so it never mixes with the MCP messages on stdout), then run the server.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m pip install -q -r requirements.txt --break-system-packages >&2 2>/dev/null || python3 -m pip install -q -r requirements.txt >&2
exec python3 mcp_server/server.py
