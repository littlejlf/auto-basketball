"""
测试 save_article 工具
验证文章保存功能是否正常工作
"""

import asyncio
import json
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from mcp_server.services.file_store import (
    Article,
    ArticleFileStore,
    ArticleMetadata,
    save_article_async,
)


def test_article_creation():
    """测试 Article 对象创建"""
    print("=" * 60)
    print("测试 1: Article 对象创建")
    print("=" * 60)

    try:
        article = Article.from_arguments(
            title="测试文章标题",
            body_md="# 今日 NBA 资讯\n\n这是一篇测试文章...",
            target_date="2026-03-19",
            news_sources=["ESPN", "Yahoo Sports"],
            source_count=5,
        )

        print(f"✓ Article 创建成功")
        print(f"  - 标题: {article.title}")
        print(f"  - 日期: {article.metadata.date}")
        print(f"  - 字数: {article.metadata.word_count}")
        print(f"  - 阅读时间: {article.metadata.reading_time_minutes} 分钟")
        print(f"  - 来源: {article.metadata.news_sources}")
        print(f"  - 创建时间: {article.metadata.created_at}")
        return True
    except Exception as e:
        print(f"✗ Article 创建失败: {e}")
        return False


def test_markdown_generation():
    """测试 Markdown 生成"""
    print("\n" + "=" * 60)
    print("测试 2: Markdown 内容生成")
    print("=" * 60)

    try:
        article = Article.from_arguments(
            title="NBA 每日资讯 | 2026-03-19",
            body_md="""## 今日重点

**湖人 vs 火箭**

今日湖人主场迎战火箭，詹姆斯砍下三双...

**太阳 vs 勇士**

杜兰特缺阵，太阳队战绩受影响...
""",
            target_date="2026-03-19",
            news_sources=["ESPN", "Yahoo Sports", "KSAT"],
            source_count=12,
        )

        store = ArticleFileStore()
        md_content = store._build_markdown(article)

        print(f"✓ Markdown 生成成功")
        print(f"\n--- Markdown 预览 (前 30 行) ---")
        lines = md_content.split("\n")
        for i, line in enumerate(lines[:30], 1):
            print(f"{i:2}: {line}")
        print("...")

        return True
    except Exception as e:
        print(f"✗ Markdown 生成失败: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_save_to_file():
    """测试保存到文件"""
    print("\n" + "=" * 60)
    print("测试 3: 保存文章到文件系统")
    print("=" * 60)

    try:
        article = Article.from_arguments(
            title="NBA 每日资讯 | 2026-03-19",
            body_md="""## 今日重点

**湖人 vs 火箭**

今日湖人主场迎战火箭，詹姆斯砍下三双，率队以 118-112 战胜对手...

**太阳 vs 勇士**

杜兰特因伤缺阵两周，太阳队客场以 98-105 不敌勇士，遭遇两连败...

**季后赛形势分析**

随着常规赛进入最后阶段，东西部季后赛名额争夺愈发激烈...

## 球员表现

- 詹姆斯: 32分 11篮板 12助攻 (三双)
- 东契奇: 40分 8篮板 9助攻
- 字母哥: 28分 13篮板 6助攻

## 明日预告

明日将有多场焦点战：湖人 vs 掘金、勇士 vs 太阳...

> 本资讯由 AI 自动生成，仅供参考。
""",
            target_date="2026-03-19",
            news_sources=["ESPN", "Yahoo Sports", "KSAT", "SpursTalk"],
            source_count=12,
        )

        result = await save_article_async(
            title=article.title,
            body_md=article.body_md,
            target_date=article.metadata.date,
            news_sources=article.metadata.news_sources,
            source_count=article.metadata.source_count,
        )

        print(f"✓ 文章保存成功!")
        print(f"  - 文件路径: {result['file_path']}")
        print(f"  - Manifest: {result.get('manifest_path')}")
        print(f"  - 字数: {result.get('word_count')}")
        print(f"  - 阅读时间: {result.get('reading_time_minutes')} 分钟")

        # 验证文件存在
        article_path = Path(result['file_path'])
        if article_path.exists():
            print(f"  - 文件大小: {article_path.stat().st_size} 字节")
            print(f"  - ✓ 文件已创建")

        manifest_path = Path(result.get('manifest_path', ''))
        if manifest_path.exists():
            print(f"  - ✓ Manifest 已创建")

        return True
    except Exception as e:
        print(f"✗ 保存失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_manifest_structure():
    """测试 manifest 结构"""
    print("\n" + "=" * 60)
    print("测试 4: Manifest 结构验证")
    print("=" * 60)

    try:
        from mcp_server.services.file_store import get_file_store

        store = get_file_store()
        manifest = store.get_manifest("2026-03-19")

        if manifest:
            print(f"✓ Manifest 加载成功")
            print(f"\n--- Manifest 内容 ---")
            print(json.dumps(manifest, ensure_ascii=False, indent=2))
            return True
        else:
            print("✗ Manifest 不存在")
            return False

    except Exception as e:
        print(f"✗ Manifest 加载失败: {e}")
        return False


def test_list_articles():
    """测试文章列表"""
    print("\n" + "=" * 60)
    print("测试 5: 文章列表查询")
    print("=" * 60)

    try:
        store = ArticleFileStore()
        articles = store.list_articles(limit=5)

        print(f"✓ 查询成功，共 {len(articles)} 篇文章")
        for article in articles:
            print(f"  - {article.get('date')}: {article.get('title')}")

        return True
    except Exception as e:
        print(f"✗ 查询失败: {e}")
        return False


async def main():
    """运行所有测试"""
    print("\n🏀 save_article 工具测试\n")

    results = []

    # 同步测试
    results.append(test_article_creation())
    results.append(test_markdown_generation())

    # 异步测试
    results.append(await test_save_to_file())
    results.append(test_manifest_structure())
    results.append(test_list_articles())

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
        print("\n🎉 所有测试通过！save_article 工具工作正常。")
        return 0
    else:
        print(f"\n⚠️  有 {failed} 个测试失败，请检查错误信息。")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
