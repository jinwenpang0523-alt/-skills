"""
多维度文本风格分析器 (Multi-Dimensional Text Style Analyzer)
Main entry point.
"""

import json
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional

from dimensions.scorer import DimensionScorer


@dataclass
class StyleReport:
    text_preview: str
    word_count: int
    dimensions: dict = field(default_factory=dict)
    style_fingerprint: dict = field(default_factory=dict)
    style_label: str = ""
    overall_summary: str = ""
    similar_to: str = ""
    strengths: list = field(default_factory=list)
    weaknesses: list = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> dict:
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)


class TextStyleAnalyzer:
    """
    Multi-dimensional text style analyzer powered by Claude LLM.

    Usage:
        analyzer = TextStyleAnalyzer()
        report = analyzer.analyze("你的文本内容")
        print(report.to_json())
    """

    def __init__(self, api_key: Optional[str] = None):
        self.scorer = DimensionScorer(api_key=api_key)

    def analyze(
        self,
        text: str,
        include_fingerprint: bool = True,
        dimensions: Optional[list] = None,
    ) -> StyleReport:
        """
        Analyze text across all (or selected) style dimensions.

        Args:
            text: Input text to analyze
            include_fingerprint: Whether to generate overall style fingerprint summary
            dimensions: Optional list of specific dimensions to analyze.
                        Defaults to all 6: lexical/syntactic/sentiment/register/rhetorical/readability

        Returns:
            StyleReport with all dimension scores and optional fingerprint
        """
        all_dimensions = ["lexical", "syntactic", "sentiment", "register", "rhetorical", "readability"]
        dims_to_run = dimensions if dimensions else all_dimensions

        # Score each dimension
        dimension_results = {}
        for dim in dims_to_run:
            dimension_results[dim] = self.scorer.score_dimension(text, dim)

        # Generate fingerprint summary (requires all 6 dimensions)
        fingerprint_data = {}
        if include_fingerprint and set(dims_to_run) == set(all_dimensions):
            fingerprint_data = self.scorer.generate_fingerprint(text, dimension_results)

        word_count = len(text.replace("\n", " ").split())

        return StyleReport(
            text_preview=text[:120] + ("..." if len(text) > 120 else ""),
            word_count=word_count,
            dimensions=dimension_results,
            style_fingerprint=fingerprint_data.get("style_fingerprint", {}),
            style_label=fingerprint_data.get("style_label", ""),
            overall_summary=fingerprint_data.get("overall_summary", ""),
            similar_to=fingerprint_data.get("similar_to", ""),
            strengths=fingerprint_data.get("strengths", []),
            weaknesses=fingerprint_data.get("weaknesses", []),
        )

    def compare(self, text_a: str, text_b: str) -> dict:
        """
        Compare style profiles of two texts.

        Returns:
            dict with both reports and a diff summary
        """
        report_a = self.analyze(text_a)
        report_b = self.analyze(text_b)

        # Compute fingerprint diff
        fp_a = report_a.style_fingerprint
        fp_b = report_b.style_fingerprint
        diff = {}
        for key in set(fp_a) | set(fp_b):
            a_val = fp_a.get(key, 0)
            b_val = fp_b.get(key, 0)
            diff[key] = {"text_a": a_val, "text_b": b_val, "delta": round(b_val - a_val, 1)}

        return {
            "text_a": report_a.to_dict(),
            "text_b": report_b.to_dict(),
            "fingerprint_diff": diff,
        }
