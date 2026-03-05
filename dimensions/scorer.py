"""
LLM-based dimension scorer.
Uses Claude API + each dimension's system prompt to score text across 6 dimensions.
"""

import json
import anthropic
from .prompts import (
    LEXICAL_SYSTEM_PROMPT,
    SYNTACTIC_SYSTEM_PROMPT,
    SENTIMENT_SYSTEM_PROMPT,
    REGISTER_SYSTEM_PROMPT,
    RHETORICAL_SYSTEM_PROMPT,
    READABILITY_SYSTEM_PROMPT,
    STYLE_FINGERPRINT_SYSTEM_PROMPT,
)

MODEL = "claude-sonnet-4-6"

DIMENSION_PROMPTS = {
    "lexical": LEXICAL_SYSTEM_PROMPT,
    "syntactic": SYNTACTIC_SYSTEM_PROMPT,
    "sentiment": SENTIMENT_SYSTEM_PROMPT,
    "register": REGISTER_SYSTEM_PROMPT,
    "rhetorical": RHETORICAL_SYSTEM_PROMPT,
    "readability": READABILITY_SYSTEM_PROMPT,
}


class DimensionScorer:
    """Scores text across 6 style dimensions using Claude LLM."""

    def __init__(self, api_key: str = None):
        self.client = anthropic.Anthropic(api_key=api_key)

    def score_dimension(self, text: str, dimension: str) -> dict:
        """
        Score a single dimension for the given text.

        Args:
            text: Input text to analyze
            dimension: One of lexical/syntactic/sentiment/register/rhetorical/readability

        Returns:
            dict with dimension scores and descriptions
        """
        if dimension not in DIMENSION_PROMPTS:
            raise ValueError(
                f"Unknown dimension '{dimension}'. "
                f"Valid options: {list(DIMENSION_PROMPTS.keys())}"
            )

        system_prompt = DIMENSION_PROMPTS[dimension]
        response = self.client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=system_prompt,
            messages=[{"role": "user", "content": f"请分析以下文本：\n\n{text}"}],
        )

        raw = response.content[0].text.strip()
        # Strip markdown code fences if model adds them
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip()
        return json.loads(raw)

    def score_all_dimensions(self, text: str) -> dict:
        """
        Score all 6 dimensions in parallel using separate API calls.

        Args:
            text: Input text to analyze

        Returns:
            dict mapping dimension name -> score result
        """
        results = {}
        for dimension in DIMENSION_PROMPTS:
            results[dimension] = self.score_dimension(text, dimension)
        return results

    def generate_fingerprint(self, text: str, dimension_results: dict) -> dict:
        """
        Generate overall style fingerprint + summary from dimension results.

        Args:
            text: Original input text
            dimension_results: Output from score_all_dimensions()

        Returns:
            dict with style_label, style_fingerprint, strengths, overall_summary, etc.
        """
        user_content = (
            "请基于以下六个维度的分析结果，生成综合风格指纹报告：\n\n"
            + json.dumps(dimension_results, ensure_ascii=False, indent=2)
        )
        response = self.client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=STYLE_FINGERPRINT_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_content}],
        )

        raw = response.content[0].text.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip()
        return json.loads(raw)
