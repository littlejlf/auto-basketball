"""
Tool: save_article
将生成的 Markdown 文章保存到本地
"""

from typing import Any

from mcp.types import Tool, TextContent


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
    # TODO: 实现真实保存逻辑
    # - 解析参数
    # - 生成完整 Markdown（可加上元信息头）
    # - 保存到 output/YYYY-MM-DD/article.md
    # - 返回 {success, file_path}

    title = arguments.get("title", "无标题")
    body_md = arguments.get("body_md", "")
    target_date = arguments.get("target_date", "today")

    # 占位返回（后续替换为真实实现）
    placeholder_result = {
        "success": True,
        "title": title,
        "target_date": target_date,
        "file_path": f"output/{target_date}/article.md",
        "message": "TODO: 实现真实的文章保存逻辑"
    }

    import json
    return json.dumps(placeholder_result, ensure_ascii=False, indent=2)
