"""
文件存储服务
负责所有文章、元数据的落盘操作
支持多格式、多平台扩展
"""

import json
import logging
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────
# 数据结构定义
# ─────────────────────────────────────────────────────────────

@dataclass
class ArticleMetadata:
    """文章元数据"""
    title: str
    date: str
    author: str = "NBA Daily Brief Bot"
    source_count: int = 0
    news_sources: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=lambda: ["NBA", "每日资讯"])
    word_count: int = 0
    char_count: int = 0
    reading_time_minutes: float = 0.0
    cover_prompt: str | None = None
    status: str = "draft"  # draft, ready, published
    platforms: list[str] = field(default_factory=list)
    created_at: str = ""
    updated_at: str = ""

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now(timezone.utc).isoformat()
        if not self.updated_at:
            self.updated_at = self.created_at


@dataclass
class Article:
    """文章对象"""
    title: str
    body_md: str
    metadata: ArticleMetadata = field(default_factory=ArticleMetadata)

    @classmethod
    def from_arguments(
        cls,
        title: str,
        body_md: str,
        target_date: str = "today",
        news_sources: list[str] | None = None,
        source_count: int = 0
    ) -> "Article":
        """从工具参数构造 Article"""
        now = datetime.now(timezone.utc).isoformat()

        # 计算字数统计
        word_count = len(body_md.replace("#", "").split())
        char_count = len(body_md)
        reading_time = round(word_count / 200, 1)  # 假设每分钟 200 字

        metadata = ArticleMetadata(
            title=title,
            date=target_date if target_date != "today" else datetime.now().strftime("%Y-%m-%d"),
            source_count=source_count,
            news_sources=news_sources or [],
            word_count=word_count,
            char_count=char_count,
            reading_time_minutes=reading_time,
            created_at=now,
            updated_at=now,
        )
        return cls(title=title, body_md=body_md, metadata=metadata)


# ─────────────────────────────────────────────────────────────
# 文件存储核心类
# ─────────────────────────────────────────────────────────────

class ArticleFileStore:
    """
    文章文件存储

    支持功能：
    - 多格式输出（Markdown、JSON、HTML）
    - 自动创建目录结构
    - 元数据管理
    - 扩展钩子（子类可重写）
    """

    # 子类可覆盖的默认配置
    DEFAULT_OUTPUT_DIR = "output"
    DEFAULT_DATA_DIR = "data"
    ARTICLE_FILENAME = "article.md"
    MANIFEST_FILENAME = "manifest.json"
    COVER_FILENAME = "cover_prompt.md"

    def __init__(
        self,
        output_dir: str | Path | None = None,
        data_dir: str | Path | None = None,
    ):
        self.output_dir = Path(output_dir or self.DEFAULT_OUTPUT_DIR)
        self.data_dir = Path(data_dir or self.DEFAULT_DATA_DIR)
        self.logger = logging.getLogger(self.__class__.__name__)

    # ─────────────────────────────────────────────────────────
    # 核心方法
    # ─────────────────────────────────────────────────────────

    def save_article(self, article: Article) -> dict[str, Any]:
        """
        保存文章到文件系统

        Args:
            article: Article 对象

        Returns:
            保存结果字典
        """
        try:
            # 1. 准备目录
            date_dir = self.output_dir / article.metadata.date
            date_dir.mkdir(parents=True, exist_ok=True)

            # 2. 构建文件路径
            article_file = date_dir / self.ARTICLE_FILENAME
            manifest_file = date_dir / self.MANIFEST_FILENAME

            # 3. 序列化内容
            full_md = self._build_markdown(article)
            metadata_dict = self._metadata_to_dict(article.metadata)

            # 4. 写入文件
            article_file.write_text(full_md, encoding="utf-8")
            manifest_file.write_text(
                json.dumps(metadata_dict, ensure_ascii=False, indent=2),
                encoding="utf-8"
            )

            # 5. 扩展钩子（子类可重写）
            self._on_article_saved(article, date_dir)

            self.logger.info(f"Article saved to {article_file}")

            return {
                "success": True,
                "file_path": str(article_file),
                "manifest_path": str(manifest_file),
                "title": article.title,
                "date": article.metadata.date,
                "word_count": article.metadata.word_count,
                "char_count": article.metadata.char_count,
                "reading_time_minutes": article.metadata.reading_time_minutes,
            }

        except Exception as e:
            self.logger.error(f"Failed to save article: {e}")
            return {
                "success": False,
                "error": str(e),
                "title": article.title,
            }

    def load_article(self, target_date: str) -> Article | None:
        """
        加载指定日期的文章

        Args:
            target_date: YYYY-MM-DD 格式日期

        Returns:
            Article 对象，如果不存在则返回 None
        """
        article_file = self.output_dir / target_date / self.ARTICLE_FILENAME
        if not article_file.exists():
            return None

        content = article_file.read_text(encoding="utf-8")
        # 简单解析：从 Markdown 中提取正文（跳过 frontmatter）
        body = self._extract_body(content)

        return Article(
            title="",  # 标题需要从 manifest 或 frontmatter 读取
            body_md=body,
        )

    def get_manifest(self, target_date: str) -> dict[str, Any] | None:
        """获取指定日期的 manifest"""
        manifest_file = self.output_dir / target_date / self.MANIFEST_FILENAME
        if not manifest_file.exists():
            return None
        return json.loads(manifest_file.read_text(encoding="utf-8"))

    def list_articles(self, limit: int = 10) -> list[dict[str, Any]]:
        """列出最近的文章"""
        if not self.output_dir.exists():
            return []

        articles = []
        for date_dir in sorted(self.output_dir.iterdir(), reverse=True)[:limit]:
            if not date_dir.is_dir():
                continue
            manifest = self.get_manifest(date_dir.name)
            if manifest:
                articles.append(manifest)

        return articles

    def delete_article(self, target_date: str) -> bool:
        """删除指定日期的文章"""
        import shutil
        date_dir = self.output_dir / target_date
        if date_dir.exists():
            shutil.rmtree(date_dir)
            return True
        return False

    # ──────────────────────��──────────────────────────────────
    # 格式化方法
    # ─────────────────────────────────────────────────────────

    def _build_markdown(self, article: Article) -> str:
        """
        构建完整的 Markdown 内容

        子类可重写以自定义格式
        """
        meta = article.metadata
        lines = [
            "---",
            f"title: {meta.title}",
            f"date: {meta.date}",
            f"author: {meta.author}",
            f"source_count: {meta.source_count}",
            f"word_count: {meta.word_count}",
            f"reading_time: {meta.reading_time_minutes} min",
            f"tags: [{', '.join(meta.tags)}]",
            f"status: {meta.status}",
            "---",
            "",
            f"# {meta.title}",
            "",
        ]

        # 添加阅读信息
        info_parts = [f"📅 {meta.date}"]
        if meta.news_sources:
            info_parts.append(f"📰 来源: {', '.join(meta.news_sources)}")
        info_parts.append(f"📝 {meta.word_count} 字")
        lines.append(" | ".join(info_parts))
        lines.append("")
        lines.append("---")
        lines.append("")

        # 添加正文
        lines.append(article.body_md)

        return "\n".join(lines)

    def _metadata_to_dict(self, metadata: ArticleMetadata) -> dict[str, Any]:
        """元数据转字典"""
        return asdict(metadata)

    def _extract_body(self, content: str) -> str:
        """从 Markdown 提取正文（去掉 frontmatter 和标题）"""
        lines = content.split("\n")
        body_lines = []
        in_frontmatter = False
        skip_header = True

        for line in lines:
            if line.strip() == "---":
                in_frontmatter = not in_frontmatter
                continue
            if in_frontmatter:
                continue
            if skip_header and line.startswith("# "):
                skip_header = False
                continue
            if skip_header and not line.strip():
                continue
            body_lines.append(line)

        return "\n".join(body_lines).strip()

    # ─────────────────────────────────────────────────────────
    # 扩展钩子
    # ─────────────────────────────────────────────────────────

    def _on_article_saved(self, article: Article, date_dir: Path) -> None:
        """
        文章保存后的扩展钩子

        子类可重写以添加额外逻辑：
        - 生成封面图
        - 推送到 Git
        - 发送通知
        """
        pass

    def save_cover_prompt(self, target_date: str, prompt: str) -> str | None:
        """
        保存封面图生成提示词

        Args:
            target_date: 日期
            prompt: AI 画图提示词

        Returns:
            文件路径，失败返回 None
        """
        try:
            date_dir = self.output_dir / target_date
            date_dir.mkdir(parents=True, exist_ok=True)
            cover_file = date_dir / self.COVER_FILENAME
            cover_file.write_text(prompt, encoding="utf-8")

            # 同时更新 manifest
            manifest = self.get_manifest(target_date)
            if manifest:
                manifest["cover_prompt"] = prompt
                manifest["updated_at"] = datetime.now(timezone.utc).isoformat()
                manifest_file = date_dir / self.MANIFEST_FILENAME
                manifest_file.write_text(
                    json.dumps(manifest, ensure_ascii=False, indent=2),
                    encoding="utf-8"
                )

            return str(cover_file)
        except Exception as e:
            self.logger.error(f"Failed to save cover prompt: {e}")
            return None


# ─────────────────────────────────────────────────────────────
# 便捷函数
# ─────────────────────────────────────────────────────────────

_default_store: ArticleFileStore | None = None


def get_file_store() -> ArticleFileStore:
    """获取全局默认文件存储实例"""
    global _default_store
    if _default_store is None:
        _default_store = ArticleFileStore()
    return _default_store


async def save_article_async(
    title: str,
    body_md: str,
    target_date: str = "today",
    news_sources: list[str] | None = None,
    source_count: int = 0,
) -> dict[str, Any]:
    """
    异步保存文章的便捷函数
    """
    article = Article.from_arguments(
        title=title,
        body_md=body_md,
        target_date=target_date,
        news_sources=news_sources,
        source_count=source_count,
    )
    store = get_file_store()
    return store.save_article(article)
