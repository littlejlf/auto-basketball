"""
MCP Server 集成测试
模拟 OpenClaw 与 MCP Server 的通信
"""

import asyncio
import json
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from mcp_server.server import SERVER
from mcp_server.tools.get_nba_news import call_get_nba_news
from mcp_server.tools.save_article import call_save_article


async def test_list_tools():
    """测试 list_tools 方法"""
    print("=" * 60)
    print("测试 1: list_tools - 列出所有可用工具")
    print("=" * 60)

    try:
        from mcp_server.server import list_tools
        tools = await list_tools()

        print(f"✓ 成功获取 {len(tools)} 个工具")
        for tool in tools:
            print(f"\n  📦 {tool.name}")
            print(f"     描述: {tool.description}")
            print(f"     参数: {list(tool.inputSchema.get('properties', {}).keys())}")
        return True
    except Exception as e:
        print(f"✗ list_tools 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_call_get_nba_news():
    """测试调用 get_nba_news 工具"""
    print("\n" + "=" * 60)
    print("测试 2: call_tool - get_nba_news")
    print("=" * 60)

    try:
        arguments = {
            "target_date": "2026-03-19",
            "team": None
        }

        print(f"调用参数: {arguments}")
        result_json = await call_get_nba_news(arguments)
        result = json.loads(result_json)

        print(f"\n✓ 工具调用成功")
        print(f"  状态: {result.get('status')}")
        print(f"  新闻数量: {result.get('news_count')}")
        print(f"  原始文件: {result.get('raw_file')}")

        if result.get('news'):
            print(f"\n  前 3 条新闻:")
            for i, news in enumerate(result['news'][:3], 1):
                print(f"    [{i}] {news['title'][:50]}...")
                print(f"        来源: {news['source']}")

        return True
    except Exception as e:
        print(f"✗ get_nba_news 调用失败: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_call_save_article():
    """测试调用 save_article 工具"""
    print("\n" + "=" * 60)
    print("测试 3: call_tool - save_article")
    print("=" * 60)

    try:
        # 先获取今天的新闻（模拟 OpenClaw 生成的完整文章）
        news_result = json.loads(await call_get_nba_news({"target_date": "today"}))
        news_sources = list(set(n.get("source") for n in news_result.get("news", [])))

        # 模拟 OpenClaw 生成的文章
        article_title = f"NBA 每日资讯 | {news_result.get('target_date', '2026-03-19')}"
        article_body = """## 今日重点

根据 ESPN、Yahoo Sports 等媒体今日报道，以下是今日 NBA 重点资讯：

### 1. 季后赛形势

随着常规赛进入最后阶段，东西部季后赛名额争夺愈发激烈。ESPN 分析了各队的晋级形势。

### 2. 球员动态

多位球星近期表现出色，为季后赛做最后冲刺。

### 3. 比赛回顾

今日多场比赛结果精彩，详见各队战报。

## 总结

今日 NBA 新闻涵盖了季后赛形势、球员动态等多个方面，让我们继续关注后续发展。

> 本资讯由 AI 自动生成，数据来源于 ESPN、Yahoo Sports 等媒体。
"""

        arguments = {
            "title": article_title,
            "body_md": article_body,
            "target_date": news_result.get("target_date", "2026-03-19"),
            "source_count": news_result.get("news_count", 0),
            "news_sources": news_sources,
            "tags": ["NBA", "每日资讯", "季后赛"]
        }

        print(f"调用参数:")
        print(f"  标题: {arguments['title']}")
        print(f"  日期: {arguments['target_date']}")
        print(f"  字数: {len(arguments['body_md'])}")
        print(f"  来源: {arguments['news_sources']}")

        result_json = await call_save_article(arguments)
        result = json.loads(result_json)

        print(f"\n✓ 工具调用成功")
        print(f"  状态: {result.get('status')}")
        print(f"  成功: {result.get('success')}")
        print(f"  文件路径: {result.get('file_path')}")
        print(f"  manifest: {result.get('manifest_path')}")
        print(f"  字数统计: {result.get('word_count')} 字")
        print(f"  阅读时间: {result.get('reading_time_minutes')} 分钟")

        # 验证文件
        file_path = Path(result.get('file_path', ''))
        if file_path.exists():
            print(f"\n  ✓ 文件已创建，大小: {file_path.stat().st_size} 字节")

        manifest_path = Path(result.get('manifest_path', ''))
        if manifest_path.exists():
            print(f"  ✓ Manifest 已创建")

        return True
    except Exception as e:
        print(f"✗ save_article 调用失败: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_full_workflow():
    """测试完整工作流：获取新闻 -> 生成文章 -> 保存"""
    print("\n" + "=" * 60)
    print("测试 4: 完整工作流测试")
    print("=" * 60)

    try:
        print("Step 1: 获取今日新闻...")
        news_result = json.loads(await call_get_nba_news({"target_date": "today"}))
        news_count = news_result.get("news_count", 0)
        print(f"  ✓ 获取到 {news_count} 条新闻")

        print("\nStep 2: 分析新闻（模拟 OpenClaw 的模型处理）...")
        # 模拟模型筛选和生成
        selected_count = min(5, news_count)
        print(f"  ✓ 筛选出 {selected_count} 条重点新闻")

        print("\nStep 3: 生成文章...")
        target_date = news_result.get("target_date", "2026-03-19")
        article_title = f"NBA 每日资讯 | {target_date}"
        article_body = f"""## 今日重点

今日 NBA 有 {news_count} 条新闻更新，以下是精选内容。

### 季后赛形势

随着常规赛接近尾声，各队都在为季后赛席位做最后冲刺。

### 球员表现

近期多位球星表现出色，为季后赛积蓄力量。

## 总结

今日 NBA 精彩纷呈��更多资讯请持续关注。

> 本资讯由 AI 自动生成 | 数据来源：ESPN、Yahoo Sports 等
"""
        print(f"  ✓ 生成文章，字数: {len(article_body)}")

        print("\nStep 4: 保存文章...")
        news_sources = list(set(n.get("source") for n in news_result.get("news", [])))
        save_result = json.loads(await call_save_article({
            "title": article_title,
            "body_md": article_body,
            "target_date": target_date,
            "source_count": news_count,
            "news_sources": news_sources,
        }))
        print(f"  ✓ 文章已保存到: {save_result.get('file_path')}")

        print("\n" + "-" * 40)
        print("📋 工作流执行汇总")
        print("-" * 40)
        print(f"  获取新闻: {news_count} 条")
        print(f"  筛选重点: {selected_count} 条")
        print(f"  生成文章: {len(article_body)} 字")
        print(f"  保存位置: {save_result.get('file_path')}")
        print("-" * 40)

        return True
    except Exception as e:
        print(f"✗ 工作流测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """运行所有集成测试"""
    print("\n" + "🏀" * 20)
    print("MCP Server 集成测试")
    print("🏀" * 20)

    results = []

    results.append(await test_list_tools())
    results.append(await test_call_get_nba_news())
    results.append(await test_call_save_article())
    results.append(await test_full_workflow())

    # 汇总
    print("\n" + "=" * 60)
    print("测试汇总")
    print("=" * 60)
    total = len(results)
    passed = sum(results)
    failed = total - passed

    print(f"总计: {total} 个测试")
    print(f"✓ 通过: {passed}")
    print(f"✗ 失败: {failed}")

    if failed == 0:
        print("\n🎉 所有集成测试通过！MCP Server 已准备就绪。")
        print("\n下一步：在 OpenClaw 中注册 MCP Server")
        print("  1. 打开 OpenClaw 配置")
        print("  2. 添加 MCP Server 配置")
        print("  3. 配置示例：")
        print("     mcpServers:")
        print("       nba-daily-brief:")
        print("         command: python")
        print("         args:")
        print("           - -m")
        print("           - mcp_server")
        print("         cwd: D:/Users/Desktop/auto_basketball_new")
        return 0
    else:
        print(f"\n⚠️  有 {failed} 个测试失败，请检查错误信息。")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
