#!/usr/bin/env python3
"""
Convert three-section Markdown interview notes into a question pack JSON file.

Supported Markdown sections:
1. 回答重点
2. 扩展知识
3. 面试官追问

Example:
    python scripts/convert_md_to_question_pack.py ^
      --input "data\\java热门面试题两百道（2）" ^
      --output "data\\Intelliview-data\\question-pack\\java-from-md.json" ^
      --role-code java_backend ^
      --role-name Java后端工程师 ^
      --category-id 2
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


SECTION_HEADERS = ("回答重点", "扩展知识", "面试官追问")
HEADING_PATTERN = re.compile(r"^\s{0,3}#{1,6}\s*(.+?)\s*$", re.MULTILINE)
QUESTION_PATTERN = re.compile(r"(?:提问[:：]\s*)?(.+?[?？])")
LEADING_INDEX_PATTERN = re.compile(r"^\s*\d+[\.\-_、\s]+")
INLINE_IMAGE_PATTERN = re.compile(r"!\[[^\]]*]\([^)]*\)")


@dataclass
class ConvertOptions:
    role_code: str
    role_name: str
    category_id: int | None
    question_type: str
    difficulty: str
    source_type: str
    interview_frequency: int
    skill_summary: str
    recursive: bool


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Convert three-section Markdown files into question pack JSON.")
    parser.add_argument("--input", required=True, help="Markdown file or directory.")
    parser.add_argument("--output", required=True, help="Target JSON file.")
    parser.add_argument("--role-code", required=True, help="primaryJobRoleCode, e.g. java_backend")
    parser.add_argument("--role-name", required=True, help="Role display name, e.g. Java后端工程师")
    parser.add_argument("--category-id", type=int, default=None, help="questions.category_id")
    parser.add_argument("--question-type", default="TECHNICAL", help="Default question type.")
    parser.add_argument("--difficulty", default="MEDIUM", help="Default difficulty.")
    parser.add_argument("--source-type", default="CURATED", help="Source type.")
    parser.add_argument("--interview-frequency", type=int, default=8, help="Default interview frequency.")
    parser.add_argument("--skill-summary", default="基础原理、技术深度、表达结构", help="skillDimensionSummary value.")
    parser.add_argument("--recursive", action="store_true", help="Recursively scan directories.")
    return parser.parse_args()


def normalize_heading_text(text: str) -> str:
    return re.sub(r"[*`_~\s]", "", text.strip())


def find_section_ranges(content: str) -> dict[str, tuple[int, int]]:
    matches: list[tuple[str, int, int]] = []
    for match in HEADING_PATTERN.finditer(content):
        raw_heading = match.group(1)
        normalized = normalize_heading_text(raw_heading)
        for header in SECTION_HEADERS:
            if header == normalized:
                matches.append((header, match.start(), match.end()))
                break

    ranges: dict[str, tuple[int, int]] = {}
    for index, (header, _, body_start) in enumerate(matches):
        body_end = len(content) if index + 1 >= len(matches) else matches[index + 1][1]
        ranges[header] = (body_start, body_end)
    return ranges


def clean_text_block(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    text = INLINE_IMAGE_PATTERN.sub("", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def strip_markdown_inline(text: str) -> str:
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"\*([^*]+)\*", r"\1", text)
    text = re.sub(r"_([^_]+)_", r"\1", text)
    text = text.replace("*", "")
    return text.strip()


def extract_section(content: str, section_name: str) -> str:
    section_ranges = find_section_ranges(content)
    if section_name not in section_ranges:
        return ""
    start, end = section_ranges[section_name]
    return clean_text_block(content[start:end])


def extract_title(path: Path) -> str:
    title = path.stem.strip()
    title = LEADING_INDEX_PATTERN.sub("", title)
    return title.strip() or path.stem


def split_answer_points(section: str) -> list[str]:
    lines = [line.strip() for line in section.splitlines()]
    candidates: list[str] = []

    for line in lines:
        if not line:
            continue
        if line.startswith("#"):
            continue
        if "|" in line:
            continue
        if set(line) <= {"-", "|", " "}:
            continue
        bullet = re.sub(r"^\s*(?:[-*+]|\d+[\.\)])\s*", "", line).strip()
        bullet = strip_markdown_inline(bullet)
        if bullet and len(bullet) >= 8:
            candidates.append(bullet)

    if candidates:
        return dedupe_preserve_order(candidates)[:8]

    paragraphs = [part.strip() for part in re.split(r"\n\s*\n", section) if part.strip()]
    return dedupe_preserve_order(paragraphs)[:6]


def extract_follow_ups(section: str) -> list[str]:
    prompts: list[str] = []
    for raw_line in section.splitlines():
        line = strip_markdown_inline(raw_line.strip())
        if "提问" in line and ("？" in line or "?" in line):
            q_match = QUESTION_PATTERN.search(line)
            if q_match:
                prompts.append(q_match.group(1).strip())

    blocks = [block.strip() for block in re.split(r"\n\s*\n", section) if block.strip()]

    for block in blocks:
        first_line = block.splitlines()[0].strip()
        first_line = re.sub(r"^\s{0,3}#{1,6}\s*", "", first_line).strip()
        first_line = strip_markdown_inline(first_line)
        match = QUESTION_PATTERN.search(first_line)
        if match:
            prompts.append(match.group(1).strip())
            continue

        for line in block.splitlines():
            line = strip_markdown_inline(line.strip())
            if "？" in line or "?" in line:
                q_match = QUESTION_PATTERN.search(line)
                if q_match:
                    prompts.append(q_match.group(1).strip())
                    break

    return dedupe_preserve_order(prompts)[:8]


def build_description(role_name: str, title: str) -> str:
    return f"{role_name}岗位题目，主题为{title}。"


def build_question_text(title: str, extension_text: str) -> str:
    summary = first_meaningful_paragraph(extension_text)
    if summary:
        return f"请围绕“{title}”展开回答，先说明核心原理，再结合场景、风险、取舍和项目经验展开。参考知识点：{summary}"
    return f"请围绕“{title}”展开回答，说明核心原理、适用场景、常见风险，以及你在真实项目中如何理解和落地这个知识点。"


def build_answer_text(extension_text: str) -> str:
    return extension_text or "请围绕问题结构化作答，优先说明核心概念、典型场景、边界条件和项目经验。"


def build_recommended_resources(title: str, role_name: str) -> list[str]:
    return dedupe_preserve_order([
        f"{title} 官方文档或权威资料",
        f"{role_name} 岗位相关技术手册",
    ])


def build_common_mistakes(answer_points: list[str], follow_ups: list[str]) -> list[str]:
    mistakes = [
        "只背定义，没有结合场景和项目经验",
        "回答没有结构，重点不清晰",
    ]
    if answer_points:
        mistakes.append("没有覆盖题目的核心知识点")
    if follow_ups:
        mistakes.append("忽略边界条件，无法应对进一步追问")
    return dedupe_preserve_order(mistakes)


def build_scoring_points(answer_points: list[str]) -> list[str]:
    points = ["原理准确", "表达清晰", "有场景感"]
    if answer_points:
        points.append("能覆盖关键回答要点")
    points.append("能结合项目经验")
    return dedupe_preserve_order(points)


def build_keywords(role_name: str, title: str, question_type: str) -> list[str]:
    keywords = [role_name, title, question_type]
    for token in re.split(r"[\s、/（）()\-]+", title):
        token = token.strip()
        if len(token) >= 2:
            keywords.append(token)
    return dedupe_preserve_order(keywords)[:10]


def first_meaningful_paragraph(text: str) -> str:
    for part in re.split(r"\n\s*\n", text):
        cleaned = part.strip()
        if not cleaned:
            continue
        cleaned = re.sub(r"`{3}.*?`{3}", "", cleaned, flags=re.S)
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        if len(cleaned) >= 12:
            return cleaned[:120]
    return ""


def dedupe_preserve_order(items: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for item in items:
        normalized = item.strip()
        if not normalized or normalized in seen:
            continue
        seen.add(normalized)
        result.append(normalized)
    return result


def convert_markdown(path: Path, options: ConvertOptions) -> dict[str, object]:
    raw = path.read_text(encoding="utf-8")
    answer_points_section = extract_section(raw, "回答重点")
    extension_section = extract_section(raw, "扩展知识")
    follow_up_section = extract_section(raw, "面试官追问")

    title = extract_title(path)
    answer_points = split_answer_points(answer_points_section)
    follow_ups = extract_follow_ups(follow_up_section)
    answer_text = build_answer_text(extension_section)

    return {
        "title": f"{options.role_name}技术知识题：{title}",
        "description": build_description(options.role_name, title),
        "questionText": build_question_text(title, extension_section),
        "answerText": answer_text,
        "difficulty": options.difficulty.upper(),
        "categoryId": options.category_id,
        "questionType": options.question_type.upper(),
        "primaryJobRoleCode": options.role_code,
        "skillDimensionSummary": options.skill_summary,
        "keywords": build_keywords(options.role_name, title, options.question_type.upper()),
        "standardAnswerPoints": answer_points,
        "commonMistakes": build_common_mistakes(answer_points, follow_ups),
        "followUpPrompts": follow_ups,
        "scoringPoints": build_scoring_points(answer_points),
        "recommendedResources": build_recommended_resources(title, options.role_name),
        "relatedQuestionIds": [],
        "metadata": {
            "source": "MD_CONVERTED",
            "sourceFile": str(path.as_posix()),
            "reviewStatus": "DRAFT",
        },
        "isForInterview": True,
        "isForPractice": True,
        "interviewFrequency": options.interview_frequency,
        "sourceType": options.source_type.upper(),
        "isVisible": True,
        "sortOrder": 0,
    }


def collect_markdown_files(input_path: Path, recursive: bool) -> list[Path]:
    if input_path.is_file():
        return [input_path]
    pattern = "**/*.md" if recursive else "*.md"
    return sorted(path for path in input_path.glob(pattern) if path.is_file())


def main() -> None:
    args = parse_args()
    input_path = Path(args.input)
    output_path = Path(args.output)

    if not input_path.exists():
        raise SystemExit(f"input not found: {input_path}")

    options = ConvertOptions(
        role_code=args.role_code,
        role_name=args.role_name,
        category_id=args.category_id,
        question_type=args.question_type,
        difficulty=args.difficulty,
        source_type=args.source_type,
        interview_frequency=args.interview_frequency,
        skill_summary=args.skill_summary,
        recursive=args.recursive,
    )

    files = collect_markdown_files(input_path, options.recursive)
    if not files:
        raise SystemExit(f"no markdown files found under: {input_path}")

    items = [convert_markdown(path, options) for path in files]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"input={input_path}")
    print(f"output={output_path}")
    print(f"count={len(items)}")


if __name__ == "__main__":
    main()
