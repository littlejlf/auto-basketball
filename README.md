# NBA 智能资讯自动化系统

基于 OpenClaw 工作流引擎和自定义 Skill 生态，构建了一套智能化的 NBA 资讯自动化系统。

## 项目概述

系统通过 Cron 定时任务每天检查赛程，有比赛时自动触发工作流：

1. 调用 nba-news Skill 采集近期新闻
2. OpenClaw 用 Claude AI 生成赛前预测
3. 调用 auto-post Skill 自动发布到虎扑论坛

整个流程实现全自动化，无需人工干预。

## 技术栈

OpenClaw、Python、AsyncIO、Cron、Claude API、Playwright、Feedparser、YAML、Pywin32

## 核心功能与技术亮点

- **Cron 定时赛程监控**：每天定时检查当天是否有 NBA 比赛，有比赛时触发自动化工作流，无比赛时跳过以节省资源

- **nba-news Skill（新闻采集）**：基于 AsyncIO 实现多 RSS 源（ESPN、Yahoo Sports、KSAT）并发抓取；智能缓存策略（今日强制刷新、历史优先缓存、缺失自动补全）；支持单日期/日期范围查询、球队过滤、JSON 输出

- **auto-post Skill（自动发帖）**：基于 Playwright 实现浏览器自动化；Markdown 转 HTML 富文本，通过 Windows CF_HTML 剪贴板格式粘贴到虎扑编辑器；Cookie 会话持久化，支持命令行传参

- **OpenClaw 工作流编排**：将新闻采集、AI 生成、自动发帖封装为标准化工作流；支持 Cron 定时触发和手动触发；错误重试机制，提升系统稳定性

- **Claude AI 内容生成**：根据近期新闻自动生成赛前预测；筛选重要新闻生成每日资讯；结构化输出（标题、导语、正文分条、总结）

- **Skill 自包含架构**：每个 Skill 独立目录（SKILL.md + scripts/），可迁移、易扩展；配置与代码分离；模块化设计，可快速复制到其他领域

## 项目结构

```
auto_basketball_new/
├── skills/
│   ├── nba_news/
│   │   ├── SKILL.md          # OpenClaw 入口
│   │   └── scripts/
│   │       ├── cli.py        # 命令行工具
│   │       ├── nba_news.py   # 核心逻辑
│   │       ├── rss_parser.py # RSS 解析
│   │       └── config.yaml   # 配置文件
│   ├── auto-post.skill.md    # 发帖 Skill
│   └── ...
├── auto_post/
│   └── auto_post.py          # 虎扑自动发帖脚本
├── mcp_server/               # MCP Server
├── openclaw/
│   └── workflows/            # 工作流配置
├── data/raw/                # 新闻缓存
└── output/                   # 生成的文章
```

## 快速开始

### 安装依赖

```bash
pip install -e .
```

### 新闻采集

```bash
# 获取今日新闻
python skills/nba_news/scripts/cli.py

# 查询日期范围
python skills/nba_news/scripts/cli.py --range 2026-03-18 2026-03-20

# 指定球队
python skills/nba_news/scripts/cli.py --team Spurs
```

### 自动发帖

```bash
python auto_post/auto_post.py --title "标题" --content "正文" --url "https://bbs.hupu.com/newpost/126"
```

## Skill 开发

每个 Skill 遵循自包含架构：

```
skills/<skill_name>/
├── SKILL.md          # OpenClaw 入口配置
└── scripts/
    ├── cli.py        # 命令行入口
    ├── *.py          # 业务逻辑
    └── config.yaml   # 配置
```

详细文档请查看各 Skill 目录下的 SKILL.md。
