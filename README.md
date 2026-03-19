# NBA Daily Brief - MCP 工具集

## 项目目标

极简 MCP 工具集，集成到 OpenClaw，用于自动生成每日 NBA 图文资讯。

## MVP 功能

- `get_nba_news`: 获取指定日期的 NBA 新闻
- `save_article`: 保存生成的 Markdown 文章到本地

## 快速开始

```bash
# 安装依赖
pip install -e .

# 启动 MCP Server
python -m mcp_server.server
```

## 目录结构

- `mcp_server/` - MCP 工具服务
- `openclaw/` - OpenClaw 工作流配置
- `data/` - 原始与处理后的数据
- `output/` - 生成的 Markdown 文章
- `logs/` - 日志文件
