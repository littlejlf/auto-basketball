"""
RSS 解析器工具函数
支持多源抓取、去重、过滤
"""

import asyncio
import logging
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlparse

import feedparser
import yaml
from dateutil import parser as date_parser

logger = logging.getLogger(__name__)


def load_rss_config(config_path: str = "mcp_server/config/rss_sources.yaml") -> dict[str, Any]:
    """加载 RSS 配置文件"""
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def is_target_date(published_str: str, target_date: str) -> bool:
    """
    判断新闻发布时间是否为目标日期

    Args:
        published_str: RSS 发布时间字符串
        target_date: 目标日期 YYYY-MM-DD 或 "today"

    Returns:
        是否匹配
    """
    try:
        # 解析发布时间
        published_dt = date_parser.parse(published_str)

        # 处理时区（如果没有时区信息，假设为 UTC）
        if published_dt.tzinfo is None:
            published_dt = published_dt.replace(tzinfo=timezone.utc)

        # 处理 target_date
        if target_date == "today":
            target_dt = datetime.now(timezone.utc)
        else:
            target_dt = datetime.strptime(target_date, "%Y-%m-%d")
            target_dt = target_dt.replace(tzinfo=timezone.utc)

        # 比较日期（忽略时间部分）
        return published_dt.date() == target_dt.date()

    except Exception as e:
        logger.warning(f"Failed to parse date '{published_str}': {e}")
        return False


def team_in_content(entry: Any, team: str) -> bool:
    """
    检查新闻内容是否包含指定球队

    Args:
        entry: feedparser entry 对象
        team: 球队名称

    Returns:
        是否包含
    """
    if not team:
        return True

    search_text = (
        entry.get("title", "") + " " +
        entry.get("summary", "") + " " +
        entry.get("description", "")
    ).lower()

    return team.lower() in search_text


def clean_html(html: str) -> str:
    """
    清理 HTML 标签，保留纯文本

    Args:
        html: HTML 字符串

    Returns:
        纯文本
    """
    import re
    # 简单的 HTML 标签去除
    text = re.sub(r"<[^>]+>", "", html)
    # 去除多余空白
    text = " ".join(text.split())
    return text.strip()


def normalize_news_entry(entry: Any, source_name: str) -> dict[str, Any] | None:
    """
    标准化单条新闻数据

    Args:
        entry: feedparser entry 对象
        source_name: 来源名称

    Returns:
        标准化后的新闻字典，如果不合法则返回 None
    """
    try:
        title = entry.get("title", "").strip()
        link = entry.get("link", "").strip()
        published = entry.get("published", entry.get("updated", ""))

        # 验证必填字段
        if not title or not link:
            return None

        # 清理正文
        summary = clean_html(
            entry.get("summary", entry.get("description", ""))
        )

        # 验证 URL 格式
        parsed = urlparse(link)
        if not parsed.scheme or not parsed.netloc:
            return None

        return {
            "title": title,
            "summary": summary[:500],  # 限制摘要长度
            "source": source_name,
            "url": link,
            "published": published,
        }
    except Exception as e:
        logger.warning(f"Failed to normalize entry: {e}")
        return None


async def fetch_single_source(
    url: str,
    name: str,
    config: dict[str, Any],
    target_date: str,
    team_filter: str | None = None
) -> list[dict[str, Any]]:
    """
    抓取单个 RSS 源

    Args:
        url: RSS URL
        name: 源名称
        config: 配置字典
        target_date: 目标日期
        team_filter: 球队过滤

    Returns:
        新闻列表
    """
    news_items = []
    timeout = config.get("fetch", {}).get("timeout", 10)
    max_items = config.get("filter", {}).get("max_items_per_source", 50)

    try:
        # feedparser 是同步的，用 asyncio.to_thread 放到线程池
        loop = asyncio.get_event_loop()
        feed = await asyncio.to_thread(
            feedparser.parse,
            url,
            request_headers={"User-Agent": "Mozilla/5.0"}
        )

        logger.info(f"Fetched {name}: {len(feed.entries)} entries")

        for entry in feed.entries[:max_items]:
            # 按日期过滤
            if not is_target_date(
                entry.get("published", entry.get("updated", "")),
                target_date
            ):
                continue

            # 按球队过滤
            if team_filter and not team_in_content(entry, team_filter):
                continue

            # 标准化数据
            normalized = normalize_news_entry(entry, name)
            if normalized:
                news_items.append(normalized)

        logger.info(f"Filtered {len(news_items)} entries from {name}")

    except Exception as e:
        logger.error(f"Failed to fetch {name} ({url}): {e}")

    return news_items


async def fetch_all_sources(
    target_date: str,
    team: str | None = None,
    config_path: str = "mcp_server/config/rss_sources.yaml"
) -> list[dict[str, Any]]:
    """
    并发抓取所有 RSS 源

    Args:
        target_date: 目标日期 YYYY-MM-DD 或 "today"
        team: 可选球队过滤
        config_path: 配置文件路径

    Returns:
        所有新闻列表
    """
    config = load_rss_config(config_path)
    sources = config.get("sources", [])

    # 并发抓取所有源
    tasks = [
        fetch_single_source(
            source["url"],
            source["name"],
            config,
            target_date,
            team
        )
        for source in sources
    ]

    results = await asyncio.gather(*tasks, return_exceptions=True)

    # 合并结果
    all_news = []
    for result in results:
        if isinstance(result, Exception):
            logger.error(f"Task failed: {result}")
        elif isinstance(result, list):
            all_news.extend(result)

    # 去重（基于 URL）
    seen_urls = set()
    unique_news = []
    for item in all_news:
        if item["url"] not in seen_urls:
            seen_urls.add(item["url"])
            unique_news.append(item)

    logger.info(f"Total unique news: {len(unique_news)}")
    return unique_news
