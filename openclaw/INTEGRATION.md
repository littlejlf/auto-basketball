# OpenClaw + MCP Server 集成指南

## 1. MCP Server 注册

OpenClaw 通过 stdio 与 MCP Server 通信。在 OpenClaw 的配置中添加：

```yaml
# openclaw.yaml 或 claude_desktop_config.json
mcpServers:
  nba-daily-brief:
    command: python
    args:
      - mcp_server/server.py
    cwd: /path/to/auto_basketball_new
```

或者在 OpenClaw Web UI 中通过界面添加 MCP Server。

## 2. 工作流配置

编辑 `openclaw/workflows/daily_nba_brief.yaml`：

```yaml
name: Daily NBA Brief
description: 每日自动获取 NBA 新闻并生成中文资讯文章
trigger:
  type: schedule
  cron: "0 8 * * *"  # 每天 8:00

tools:
  - get_nba_news
  - save_article

steps:
  - name: fetch_news
    tool: get_nba_news
    input:
      target_date: "${DATE}"

  - name: select_news
    prompt: |
      你是一个体育编辑。请从以下新闻列表中挑选 3-5 条最重要、最值得报道的新闻。

      新闻列表：
      ${steps.fetch_news.news}

      要求：
      1. 优先选择重要比赛、球员表现、交易动态
      2. 忽略垃圾广告和无意义内容
      3. 用中文输出选中的新闻，格式：[序号] 标题 - 摘要

  - name: generate_article
    prompt: |
      请根据以下精选新闻，生成一篇中文 NBA 每日资讯文章。

      选中的新闻：
      ${steps.select_news.selected_news}

      要求：
      1. 标题简洁醒目
      2. 导语概括今日重点（50字以内）
      3. 正文分条描述（3-5条）
      4. 结尾有总结
      5. 风格像体育资讯简报
      6. 不要机械罗列，要有自己的整理归纳

      输出格式（只需输出 Markdown 正文，不需要 frontmatter）：
      [标题]

      [导语]

      ## 今日重点

      1. [要点1]
      2. [要点2]
      ...

      ## 总结

      [结尾]

  - name: save_article
    tool: save_article
    input:
      title: "${steps.generate_article.title}"
      body_md: "${steps.generate_article.body}"
      target_date: "${DATE}"
      source_count: "${steps.fetch_news.news_count}"
      news_sources: "${steps.fetch_news.news_sources}"
```

## 3. 环境变量

创建 `.env` 文件：

```bash
# .env
TODAY_DATE=$(date +%Y-%m-%d)
```

## 4. 启动 MCP Server 单独测试

```bash
# 方式一：直接运行
python mcp_server/server.py

# 方式二：使用脚本
bash scripts/run_mcp_server.sh
```

## 5. 手动触发工作流测试

```bash
# 使用 OpenClaw CLI
openclaw run daily-nba-brief --date 2026-03-19

# 或在 OpenClaw Web UI 中手动触发
```

## 6. 验证集成

运行集成测试脚本：

```bash
python scripts/test_integration.py
```

## 7. 常见问题

### Q: OpenClaw 找不到 MCP 工具？

检查：
1. MCP Server 是否正常启动
2. command 和 cwd 配置是否正确
3. 工具名称是否匹配（get_nba_news, save_article）

### Q: 工具调用失败？

检查：
1. `python mcp_server/server.py` 是否能独立运行
2. 依赖是否安装：`pip install mcp feedparser pyyaml python-dateutil`
3. 日志输出查看错误信息

### Q: 如何调试？

```python
# 在工具函数中添加日志
import logging
logger = logging.getLogger(__name__)
logger.info(f"Arguments: {arguments}")
```
