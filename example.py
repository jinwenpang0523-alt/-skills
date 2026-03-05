"""
示例脚本：演示多维度文本风格分析器的使用
"""

from text_style_analyzer import TextStyleAnalyzer

# 示例文本 A：学术论文风格
ACADEMIC_TEXT = """
本研究采用定量分析方法，对2020年至2023年间国内主要社交媒体平台的用户行为数据进行系统性分析。
研究发现，用户的信息消费模式与其教育背景存在显著相关性（r=0.67, p<0.01）。
通过构建多元回归模型，我们揭示了算法推荐机制对用户认知多样性的潜在负面影响，
并提出了相应的政策建议与技术优化方案。这一发现对理解数字信息生态具有重要理论价值。
"""

# 示例文本 B：网络口语风格
CASUAL_TEXT = """
昨天去吃了那家超火的火锅店，排了两个小时队，结果味道也就那样吧……
汤底还行，但肉质一般，而且服务态度真的有点差😤
不过朋友说可能我们去的时间不对？反正我是不会再去第二次了哈哈
有没有人知道最近哪家火锅比较好吃的，求推荐！！
"""


def demo_single_analysis():
    print("=" * 60)
    print("示例 1：分析学术文本")
    print("=" * 60)

    analyzer = TextStyleAnalyzer()
    report = analyzer.analyze(ACADEMIC_TEXT)

    print(f"文本预览：{report.text_preview}")
    print(f"词数：{report.word_count}")
    print(f"\n风格标签：{report.style_label}")
    print(f"相似风格：{report.similar_to}")
    print(f"\n综合描述：\n{report.overall_summary}")

    print("\n--- 风格指纹（雷达图数据）---")
    for dim, score in report.style_fingerprint.items():
        bar = "█" * int(score / 5)
        print(f"  {dim:8s}: {score:5.1f} {bar}")

    print("\n优点：")
    for s in report.strengths:
        print(f"  ✓ {s}")
    print("\n不足：")
    for w in report.weaknesses:
        print(f"  △ {w}")


def demo_single_dimension():
    print("\n" + "=" * 60)
    print("示例 2：仅分析情感维度")
    print("=" * 60)

    analyzer = TextStyleAnalyzer()
    report = analyzer.analyze(CASUAL_TEXT, dimensions=["sentiment", "register"])

    print("情感维度：")
    print(report.dimensions.get("sentiment", {}))
    print("\n语体维度：")
    print(report.dimensions.get("register", {}))


def demo_compare():
    print("\n" + "=" * 60)
    print("示例 3：对比两段文本")
    print("=" * 60)

    analyzer = TextStyleAnalyzer()
    result = analyzer.compare(ACADEMIC_TEXT, CASUAL_TEXT)

    print("风格指纹对比：")
    diff = result["fingerprint_diff"]
    print(f"{'维度':<10} {'学术文本':>8} {'网络口语':>8} {'差值':>8}")
    print("-" * 40)
    for key, val in diff.items():
        delta_str = f"{val['delta']:+.1f}"
        print(f"{key:<10} {val['text_a']:>8.1f} {val['text_b']:>8.1f} {delta_str:>8}")


if __name__ == "__main__":
    demo_single_analysis()
    demo_single_dimension()
    demo_compare()
