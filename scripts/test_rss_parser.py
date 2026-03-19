"""
测试 RSS 解析器
验证新闻抓取功能是否正常工作
"""

import asyncio
import json
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from mcp_server.utils.rss_parser import fetch_all_sources, load_rss_config


async def test_rss_config():
    """测试配置文件加载"""
    print("=" * 60)
    print("测试 1: 加载 RSS 配置文件")
    print("=" * 60)

    try:
        config = load_rss_config()
        print(f"✓ 配置文件加载成功")
        print(f"  - RSS 源数量: {len(config['sources'])}")
        for source in config['sources']:
            print(f"    • {source['name']}: {source['url']}")
        print(f"  - 超时设置: {config['fetch']['timeout']} 秒")
        print(f"  - 最大条数: {config['filter']['max_items_per_source']}")
        return True
    except Exception as e:
        print(f"✗ 配置文件加载失败: {e}")
        return False


async def test_fetch_today():
    """测试抓取今天的新闻"""
    print("\n" + "=" * 60)
    print("测试 2: 抓取今天的 NBA 新闻")
    print("=" * 60)

    try:
        print("正在抓取...")
        news_list = await fetch_all_sources(
            target_date="today",
            team=None
        )

        print(f"✓ 抓取成功，共 {len(news_list)} 条新闻")

        if news_list:
            print("\n前 3 条新闻预览:")
            for i, news in enumerate(news_list[:3], 1):
                print(f"\n  [{i}] {news['title']}")
                print(f"      来源: {news['source']}")
                print(f"      时间: {news['published']}")
                print(f"      链接: {news['url']}")
                if news['summary']:
                    summary = news['summary'][:100] + "..." if len(news['summary']) > 100 else news['summary']
                    print(f"      摘要: {summary}")
        else:
            print("  (今天可能没有新闻，或日期过滤导致结果为空)")

        return True
    except Exception as e:
        print(f"✗ 抓取失败: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_team_filter():
    """测试球队过滤"""
    print("\n" + "=" * 60)
    print("测试 3: 测试球队过滤 (Spurs)")
    print("=" * 60)

    try:
        print("正在抓取 Spurs 相关新闻...")
        news_list = await fetch_all_sources(
            target_date="today",
            team="Spurs"
        )

        print(f"✓ 抓取成功，共 {len(news_list)} 条 Spurs 相关新闻")

        if news_list:
            print("\n前 3 条 Spurs 新闻预览:")
            for i, news in enumerate(news_list[:3], 1):
                print(f"\n  [{i}] {news['title']}")
                print(f"      来源: {news['source']}")
        else:
            print("  (今天没有 Spurs 相关新闻)")

        return True
    except Exception as e:
        print(f"✗ 抓取失败: {e}")
        return False


async def test_save_to_file():
    """测试保存到文件"""
    print("\n" + "=" * 60)
    print("测试 4: 测试数据落盘")
    print("=" * 60)

    try:
        from datetime import datetime

        news_list = await fetch_all_sources(target_date="today")

        target_date = datetime.now().strftime("%Y-%m-%d")
        raw_dir = Path("data/raw") / target_date
        raw_dir.mkdir(parents=True, exist_ok=True)

        raw_file = raw_dir / "news.json"

        with open(raw_file, "w", encoding="utf-8") as f:
            json.dump({
                "fetch_time": datetime.now().isoformat(),
                "target_date": target_date,
                "count": len(news_list),
                "news": news_list
            }, f, ensure_ascii=False, indent=2)

        print(f"✓ 数据已保存到: {raw_file}")
        print(f"  文件大小: {raw_file.stat().st_size} 字节")
        return True
    except Exception as e:
        print(f"✗ 保存失败: {e}")
        return False


async def main():
    """运行所有测试"""
    print("\n🏀 RSS 解析器测试\n")

    results = []

    # 运行测试
    results.append(await test_rss_config())
    results.append(await test_fetch_today())
    results.append(await test_team_filter())
    results.append(await test_save_to_file())

    # 汇总结果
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
        print("\n🎉 所有测试通过！RSS 解析器工作正常。")
        return 0
    else:
        print(f"\n⚠️  有 {failed} 个测试失败，请检查错误信息。")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
