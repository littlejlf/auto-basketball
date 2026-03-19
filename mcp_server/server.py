"""
MCP Server Entry Point
基于官方 mcp Python SDK: https://github.com/modelcontextprotocol/python-sdk
"""

import asyncio
import logging
from typing import Any

from mcp.server import Server
from mcp.types import Tool, TextContent
from mcp.server.stdio import stdio_server

# 导入工具
from mcp_server.tools.get_nba_news import get_nba_news_tool, call_get_nba_news
from mcp_server.tools.save_article import save_article_tool, call_save_article

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mcp_server")

# Server 实例名称（必须全局唯一）
APP_NAME = "nba-daily-brief"
SERVER = Server(APP_NAME)


# ──────────────────────────────────────────────
# 注册工具列表
# ──────────────────────────────────────────────
@SERVER.list_tools()
async def list_tools() -> list[Tool]:
    """OpenClaw 调用 list_tools 时返回所有可用工具"""
    return [
        get_nba_news_tool,
        save_article_tool,
    ]


# ──────────────────────────────────────────────
# 工具执行入口
# ──────────────────────────────────────────────
@SERVER.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """OpenClaw 调用工具时的统一入口"""
    logger.info(f"Calling tool: {name} with args: {arguments}")

    try:
        if name == "get_nba_news":
            result = await call_get_nba_news(arguments)
        elif name == "save_article":
            result = await call_save_article(arguments)
        else:
            raise ValueError(f"Unknown tool: {name}")

        # MCP 协议要求返回 list[TextContent]
        return [TextContent(type="text", text=result)]
    except Exception as e:
        logger.error(f"Tool {name} failed: {e}")
        return [TextContent(type="text", text=f"Error: {e}")]


# ──────────────────────────────────────────────
# 启动入口
# ──────────────────────────────────────────────
async def main():
    """stdio 模式启动 MCP Server（OpenClaw 通过 stdio 通信）"""
    logger.info(f"Starting {APP_NAME} MCP Server...")
    async with stdio_server() as (read_stream, write_stream):
        await SERVER.run(
            read_stream,
            write_stream,
            SERVER.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
