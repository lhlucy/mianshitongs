from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from openpyxl import Workbook


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "Intelliview-data"
OUTPUT_DIR = ROOT / "data" / "bailian-import"


def load_json(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8-sig") as handle:
        return json.load(handle)


def flatten(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, list):
        return " | ".join(str(item).strip() for item in value if str(item).strip())
    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False)
    return str(value).strip()


def write_sheet(path: Path, sheet_name: str, headers: list[str], rows: list[list[Any]]) -> None:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = sheet_name
    sheet.append(headers)

    for row in rows:
        sheet.append([flatten(item) for item in row])

    for column in sheet.columns:
        max_length = 0
        for cell in column:
            value = "" if cell.value is None else str(cell.value)
            max_length = max(max_length, len(value))
        sheet.column_dimensions[column[0].column_letter].width = min(max(max_length + 2, 12), 60)

    path.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(path)


def export_question_bank() -> Path:
    questions = load_json(DATA_DIR / "question-pack" / "phase4-core-question-pack.json")
    headers = [
        "question",
        "answer",
        "role_code",
        "question_type",
        "difficulty",
        "category_id",
        "title",
        "description",
        "keywords",
        "standard_answer_points",
        "common_mistakes",
        "follow_up_prompts",
        "scoring_points",
        "recommended_resources",
        "tags",
        "metadata",
    ]
    rows = [
        [
            item.get("questionText"),
            item.get("answerText"),
            item.get("primaryJobRoleCode"),
            item.get("questionType"),
            item.get("difficulty"),
            item.get("categoryId"),
            item.get("title"),
            item.get("description"),
            item.get("keywords"),
            item.get("standardAnswerPoints"),
            item.get("commonMistakes"),
            item.get("followUpPrompts"),
            item.get("scoringPoints"),
            item.get("recommendedResources"),
            item.get("tags"),
            item.get("metadata"),
        ]
        for item in questions
    ]
    output = OUTPUT_DIR / "题库表.xlsx"
    write_sheet(output, "question_bank", headers, rows)
    return output


def export_document_library() -> Path:
    documents = load_json(DATA_DIR / "knowledge-pack" / "phase5-knowledge-documents.json")
    headers = [
        "title",
        "content",
        "summary",
        "topic",
        "doc_type",
        "role_code",
        "applicable_question_types",
        "difficulty_level",
        "keywords",
        "recommended_examples",
        "source_type",
        "source_url",
        "status",
    ]
    rows = [
        [
            item.get("title"),
            item.get("content"),
            item.get("summary"),
            item.get("topic"),
            item.get("docType"),
            item.get("jobRoleCode"),
            item.get("applicableQuestionTypes"),
            item.get("difficultyLevel"),
            item.get("keywords"),
            item.get("recommendedExamples"),
            item.get("sourceType"),
            item.get("sourceUrl"),
            item.get("status"),
        ]
        for item in documents
    ]
    output = OUTPUT_DIR / "文档库.xlsx"
    write_sheet(output, "document_library", headers, rows)
    return output


def export_answer_examples() -> Path:
    examples = load_json(DATA_DIR / "knowledge-pack" / "phase5-excellent-answer-examples.json")
    headers = [
        "topic",
        "question_type",
        "role_code",
        "title",
        "question_example",
        "answer_content",
        "answer_level",
        "structure_template",
        "highlight_points",
        "keywords",
        "source_type",
        "status",
    ]
    rows = [
        [
            item.get("topic"),
            item.get("questionType"),
            item.get("jobRoleCode"),
            item.get("title"),
            item.get("questionExample"),
            item.get("answerContent"),
            item.get("answerLevel"),
            item.get("structureTemplate"),
            item.get("highlightPoints"),
            item.get("keywords"),
            item.get("sourceType"),
            item.get("status"),
        ]
        for item in examples
    ]
    output = OUTPUT_DIR / "优秀回答范例.xlsx"
    write_sheet(output, "answer_examples", headers, rows)
    return output


def main() -> None:
    outputs = [
        export_question_bank(),
        export_document_library(),
        export_answer_examples(),
    ]
    print("Generated files:")
    for path in outputs:
        print(path)


if __name__ == "__main__":
    main()
