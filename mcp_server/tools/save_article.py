"""
Tool: save_article
将生成的 Markdown 文章保存到本地
"""

import json
import logging
from typing import Any

from mcp.types import Tool, TextContent

from mcp_server.services.file_store import (
    Article,
    ArticleFileStore,
    save_article_async,
    get_file_store,
)

logger = logging.getLogger(__name__)


# ──────────────────────────────────────────────
# 工具定义（OpenClaw 通过 list_tools 发现工具）
# ──────────────────────────────────────────────
save_article_tool = Tool(
    name="save_article",
    description="将生成的中文 NBA 资讯文章保存为 Markdown 文件到本地",
    inputSchema={
        "type": "object",
        "properties": {
            "title": {
                "type": "string",
                "description": "文章标题"
            },
            "body_md": {
                "type": "string",
                "description": "文章正文，Markdown 格式"
            },
            "target_date": {
                "type": "string",
                "description": "目标日期，格式 YYYY-MM-DD，默认为当天"
            },
            "news_sources": {
                "type": "array",
                "items": {"type": "string"},
                "description": "新闻来源列表，用于记录在元数据中"
            },
            "source_count": {
                "type": "integer",
                "description": "使用的新闻条数"
            },
            "tags": {
                "type": "array",
                "items": {"type": "string"},
                "description": "文章标签列表"
            }
        },
        "required": ["title", "body_md"]
    }
)


# ──────────────────────────────────────────────
# 工具执行逻辑（由 server.call_tool 路由调用）
# ──────────────────────────────────────────────
async def call_save_article(arguments: dict[str, Any]) -> str:
    """
    实际执行保存文章的逻辑。

    返回执行结果的 JSON 字符串。
    """
    title = arguments.get("title", "无标题")
    body_md = arguments.get("body_md", "")
    target_date = arguments.get("target_date", "today")
    news_sources = arguments.get("news_sources")
    source_count = arguments.get("source_count", 0)
    tags = arguments.get("tags", ["NBA", "每日资讯"])

    logger.info(f"Saving article: {title}")

    try:
        # 1. 构造 Article 对象
        article = Article.from_arguments(
            title=title,
            body_md=body_md,
            target_date=target_date,
            news_sources=news_sources,
            source_count=source_count,
        )

        # 2. 如果有自定义标签，设置到元数据
        if tags:
            article.metadata.tags = tags

        # 3. 保存到文件系统
        store = get_file_store()
        result = store.save_article(article)

        logger.info(f"Article saved successfully: {result['file_path']}")

        # 4. 返回结果
        return json.dumps({
            "status": "ok",
            "success": result["success"],
            "file_path": result["file_path"],
            "manifest_path": result.get("manifest_path"),
            "title": result["title"],
            "date": result["date"],
            "word_count": result.get("word_count", 0),
            "char_count": result.get("char_count", 0),
            "reading_time_minutes": result.get("reading_time_minutes", 0),
        }, ensure_ascii=False, indent=2)

    except Exception as e:
        logger.error(f"Failed to save article: {e}")
        import traceback
        traceback.print_exc()

        return json.dumps({
            "status": "error",
            "success": False,
            "error": str(e),
            "title": title,
        }, ensure_ascii=False, indent=2)
