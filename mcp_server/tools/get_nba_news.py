"""
Tool: get_nba_news
获取指定日期的 NBA 新闻
"""

import json
import logging
from pathlib import Path
from typing import Any

from mcp.types import Tool, TextContent

from mcp_server.utils.rss_parser import fetch_all_sources

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────
# 工具定义（OpenClaw 通过 list_tools 发现工具）
# ──────────────────────────────────────────────
get_nba_news_tool = Tool(
    name="get_nba_news",
    description="获取指定日期的 NBA 新闻列表，返回结构化的新闻数据",
    inputSchema={
        "type": "object",
        "properties": {
            "target_date": {
                "type": "string",
                "description": "目标日期，格式 YYYY-MM-DD，默认为当天",
                default="today"
            },
            "team": {
                "type": "string",
                "description": "可选，按球队名称过滤新闻",
            }
        },
        "required": []
    }
)


# ──────────────────────────────────────────────
# 工具执行逻辑（由 server.call_tool 路由调用）
# ──────────────────────────────────────────────
async def call_get_nba_news(arguments: dict[str, Any]) -> str:
    """
    实际执行获取新闻的逻辑。
    返回 JSON 字符串（给 OpenClaw / 模型使用）。
    """
    target_date = arguments.get("target_date", "today")
    team = arguments.get("team")

    logger.info(f"Fetching NBA news for {target_date}, team filter: {team}")

    try:
        # 1. 调用 RSS 解析器抓取新闻
        news_list = await fetch_all_sources(
            target_date=target_date,
            team=team,
            config_path="mcp_server/config/rss_sources.yaml"
        )

        # 2. 确定保存路径
        if target_date == "today":
            from datetime import datetime
            target_date = datetime.now().strftime("%Y-%m-%d")

        raw_dir = Path("data/raw") / target_date
        raw_dir.mkdir(parents=True, exist_ok=True)

        # 3. 落盘保存原始数据
        raw_file = raw_dir / "news.json"
        with open(raw_file, "w", encoding="utf-8") as f:
            json.dump({
                "fetch_time": datetime.now().isoformat(),
                "target_date": target_date,
                "team_filter": team,
                "count": len(news_list),
                "news": news_list
            }, f, ensure_ascii=False, indent=2)

        logger.info(f"Saved {len(news_list)} news to {raw_file}")

        # 4. 返回结果
        result = {
            "status": "ok",
            "target_date": target_date,
            "team_filter": team,
            "news_count": len(news_list),
            "news": news_list,
            "raw_file": str(raw_file)
        }

        return json.dumps(result, ensure_ascii=False, indent=2)

    except Exception as e:
        logger.error(f"Failed to fetch news: {e}")
        error_result = {
            "status": "error",
            "target_date": target_date,
            "team_filter": team,
            "error": str(e),
            "news_count": 0,
            "news": []
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)
