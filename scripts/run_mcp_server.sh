#!/bin/bash
# Start MCP Server for NBA Daily Brief

cd "$(dirname "$0")/.."

echo "Starting MCP Server..."
python -m mcp_server.server
