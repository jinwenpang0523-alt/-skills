#!/usr/bin/env python3
"""
CLI for multi-dimensional text style analysis.

Usage:
    python cli.py analyze "你的文本内容"
    python cli.py analyze --file input.txt
    python cli.py analyze --file input.txt --output report.json
    python cli.py analyze "文本" --dimensions lexical sentiment
    python cli.py compare text_a.txt text_b.txt
"""

import argparse
import json
import sys
from text_style_analyzer import TextStyleAnalyzer


def cmd_analyze(args):
    analyzer = TextStyleAnalyzer()

    if args.file:
        with open(args.file, encoding="utf-8") as f:
            text = f.read()
    elif args.text:
        text = args.text
    else:
        print("错误：请提供文本（直接输入或使用 --file 指定文件）", file=sys.stderr)
        sys.exit(1)

    dims = args.dimensions if args.dimensions else None
    report = analyzer.analyze(text, dimensions=dims)
    output = report.to_json()

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
        print(f"分析报告已保存至：{args.output}")
    else:
        print(output)


def cmd_compare(args):
    with open(args.file_a, encoding="utf-8") as f:
        text_a = f.read()
    with open(args.file_b, encoding="utf-8") as f:
        text_b = f.read()

    analyzer = TextStyleAnalyzer()
    result = analyzer.compare(text_a, text_b)
    print(json.dumps(result, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(
        description="多维度文本风格分析器",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command")

    # analyze command
    analyze_parser = subparsers.add_parser("analyze", help="分析单段文本")
    analyze_parser.add_argument("text", nargs="?", help="待分析的文本（直接输入）")
    analyze_parser.add_argument("--file", "-f", help="从文件读取文本")
    analyze_parser.add_argument("--output", "-o", help="将 JSON 报告保存到文件")
    analyze_parser.add_argument(
        "--dimensions",
        "-d",
        nargs="+",
        choices=["lexical", "syntactic", "sentiment", "register", "rhetorical", "readability"],
        help="只分析指定维度（默认全部）",
    )

    # compare command
    compare_parser = subparsers.add_parser("compare", help="对比两段文本的风格差异")
    compare_parser.add_argument("file_a", help="文本 A 文件路径")
    compare_parser.add_argument("file_b", help="文本 B 文件路径")

    args = parser.parse_args()

    if args.command == "analyze":
        cmd_analyze(args)
    elif args.command == "compare":
        cmd_compare(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
