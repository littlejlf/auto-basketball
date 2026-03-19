@echo off
REM Start MCP Server for NBA Daily Brief

cd /d %~dp0..

echo Starting MCP Server...
python -m mcp_server.server

pause
