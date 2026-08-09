from __future__ import annotations

import argparse
import csv
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

BINARY_FIELDS = [
    "offensive",
    "target_presence",
    "vulgar",
    "discredit",
    "threat",
    "racism",
    "xenophobia",
    "homophobia",
    "sexism",
    "religious_hate",
    "ageism",
    "ableism",
    "classism",
    "ideologism",
    "other",
]
ASPECT_FIELDS = [
    "racism",
    "xenophobia",
    "homophobia",
    "sexism",
    "religious_hate",
    "ageism",
    "ableism",
    "classism",
    "ideologism",
    "other",
]
NAMED_ASPECT_FIELDS = [field for field in ASPECT_FIELDS if field != "other"]
TARGET_VALUES = {"individual", "group", "individual_wrt_group", "none"}
OFFENSE_TYPE_VALUES = {"none", "insult", "hate_speech"}
REQUIRED_COLUMNS = [
    "message_id",
    "text",
    "offensive",
    "target",
    "target_presence",
    "vulgar",
    "offense_type",
    "discredit",
    "threat",
    *ASPECT_FIELDS,
    "annotator_id",
]


@dataclass(frozen=True)
class Issue:
    severity: str
    row_number: int
    message_id: str
    field: str
    message: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate an annotated CSV against schema v1.0.")
    parser.add_argument("input", help="Annotated CSV to validate.")
    parser.add_argument(
        "--report",
        help="Optional path for a CSV validation report. Defaults to <input>.validation.csv.",
    )
    parser.add_argument(
        "--json-report",
        help="Optional path for a JSON summary report.",
    )
    parser.add_argument(
        "--allow-incomplete",
        action="store_true",
        help="Treat blank annotation cells as warnings instead of errors.",
    )
    return parser.parse_args()


def clean(value: object) -> str:
    return "" if value is None else str(value).strip()


def read_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader.fieldnames or []), [dict(row) for row in reader]


def as_binary(value: str) -> int | None:
    value = clean(value)
    if value in {"0", "1"}:
        return int(value)
    return None


def add_issue(
    issues: list[Issue], severity: str, row_number: int, row: dict[str, str], field: str, message: str
) -> None:
    issues.append(
        Issue(
            severity=severity,
            row_number=row_number,
            message_id=clean(row.get("message_id")),
            field=field,
            message=message,
        )
    )


def any_positive(row: dict[str, str], fields: Iterable[str]) -> bool:
    return any(as_binary(row.get(field, "")) == 1 for field in fields)


def validate_row(
    row: dict[str, str], row_number: int, issues: list[Issue], allow_incomplete: bool
) -> None:
    blank_severity = "warning" if allow_incomplete else "error"

    if not clean(row.get("message_id")):
        add_issue(issues, "error", row_number, row, "message_id", "message_id is required.")
    if not clean(row.get("text")):
        add_issue(issues, "error", row_number, row, "text", "text is required.")
    if not clean(row.get("annotator_id")):
        add_issue(issues, blank_severity, row_number, row, "annotator_id", "annotator_id is blank.")

    parsed_binary: dict[str, int | None] = {}
    for field in BINARY_FIELDS:
        value = clean(row.get(field))
        if not value:
            parsed_binary[field] = None
            add_issue(issues, blank_severity, row_number, row, field, "Annotation value is blank.")
        elif value not in {"0", "1"}:
            parsed_binary[field] = None
            add_issue(issues, "error", row_number, row, field, "Expected 0 or 1.")
        else:
            parsed_binary[field] = int(value)

    target = clean(row.get("target"))
    if not target:
        add_issue(issues, blank_severity, row_number, row, "target", "Annotation value is blank.")
    elif target not in TARGET_VALUES:
        add_issue(
            issues,
            "error",
            row_number,
            row,
            "target",
            f"Invalid target. Allowed: {', '.join(sorted(TARGET_VALUES))}.",
        )

    offense_type = clean(row.get("offense_type"))
    if not offense_type:
        add_issue(issues, blank_severity, row_number, row, "offense_type", "Annotation value is blank.")
    elif offense_type not in OFFENSE_TYPE_VALUES:
        add_issue(
            issues,
            "error",
            row_number,
            row,
            "offense_type",
            f"Invalid offense_type. Allowed: {', '.join(sorted(OFFENSE_TYPE_VALUES))}.",
        )

    # Stop relational checks when key values are incomplete/invalid.
    offensive = parsed_binary.get("offensive")
    target_presence = parsed_binary.get("target_presence")

    if offensive == 0:
        expected_zero = [
            "target_presence",
            "vulgar",
            "discredit",
            "threat",
            *ASPECT_FIELDS,
        ]
        if target and target != "none":
            add_issue(
                issues,
                "error",
                row_number,
                row,
                "target",
                "offensive=0 requires target=none.",
            )
        if offense_type and offense_type != "none":
            add_issue(
                issues,
                "error",
                row_number,
                row,
                "offense_type",
                "offensive=0 requires offense_type=none.",
            )
        for field in expected_zero:
            if parsed_binary.get(field) == 1:
                add_issue(
                    issues,
                    "error",
                    row_number,
                    row,
                    field,
                    f"offensive=0 requires {field}=0.",
                )

    if target == "none" and target_presence == 1:
        add_issue(
            issues,
            "error",
            row_number,
            row,
            "target_presence",
            "target=none requires target_presence=0.",
        )

    if target_presence == 1 and target == "none":
        add_issue(
            issues,
            "error",
            row_number,
            row,
            "target",
            "target_presence=1 requires a non-none target.",
        )

    if parsed_binary.get("other") == 1 and any_positive(row, NAMED_ASPECT_FIELDS):
        add_issue(
            issues,
            "error",
            row_number,
            row,
            "other",
            "other=1 is exclusive and cannot co-occur with named aspects.",
        )

    if offensive == 1 and not any_positive(row, ASPECT_FIELDS):
        add_issue(
            issues,
            "error",
            row_number,
            row,
            "other",
            "offensive=1 requires at least one Level 6 aspect=1; use other=1 when no named aspect applies.",
        )

    if offense_type == "hate_speech" and not any_positive(row, ASPECT_FIELDS):
        add_issue(
            issues,
            "warning",
            row_number,
            row,
            "offense_type",
            "hate_speech normally requires at least one Level 6 aspect=1.",
        )

    if any_positive(row, NAMED_ASPECT_FIELDS):
        if offensive == 0:
            add_issue(
                issues,
                "error",
                row_number,
                row,
                "offensive",
                "A named Level 6 aspect=1 requires offensive=1.",
            )
        if offense_type and offense_type != "hate_speech":
            add_issue(
                issues,
                "warning",
                row_number,
                row,
                "offense_type",
                "Named Level 6 aspects normally imply offense_type=hate_speech; review this row.",
            )

    for field in ("discredit", "threat"):
        if parsed_binary.get(field) == 1 and offensive == 0:
            add_issue(
                issues,
                "error",
                row_number,
                row,
                "offensive",
                f"{field}=1 requires offensive=1.",
            )

    if offensive == 1:
        has_l5_signal = offense_type in {"insult", "hate_speech"} or any(
            parsed_binary.get(field) == 1 for field in ("discredit", "threat", "vulgar")
        )
        if not has_l5_signal:
            add_issue(
                issues,
                "warning",
                row_number,
                row,
                "offensive",
                "offensive=1 has no insult/hate_speech, discredit, threat, or vulgar signal; review the rationale.",
            )


def write_report(path: Path, issues: list[Issue]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["severity", "row_number", "message_id", "field", "message"])
        for issue in issues:
            writer.writerow(
                [issue.severity, issue.row_number, issue.message_id, issue.field, issue.message]
            )


def main() -> None:
    args = parse_args()
    input_path = Path(args.input)
    if not input_path.exists():
        raise SystemExit(f"Input file not found: {input_path}")

    fieldnames, rows = read_rows(input_path)
    missing_columns = [field for field in REQUIRED_COLUMNS if field not in fieldnames]
    if missing_columns:
        raise SystemExit("Missing required columns: " + ", ".join(missing_columns))

    issues: list[Issue] = []
    seen_pairs: set[tuple[str, str]] = set()
    for index, row in enumerate(rows, start=2):
        validate_row(row, index, issues, args.allow_incomplete)
        pair = (clean(row.get("message_id")), clean(row.get("annotator_id")))
        if pair[0] and pair[1]:
            if pair in seen_pairs:
                add_issue(
                    issues,
                    "error",
                    index,
                    row,
                    "annotator_id",
                    "Duplicate message_id + annotator_id annotation.",
                )
            seen_pairs.add(pair)

    report_path = Path(args.report) if args.report else input_path.with_suffix(".validation.csv")
    write_report(report_path, issues)

    error_count = sum(issue.severity == "error" for issue in issues)
    warning_count = sum(issue.severity == "warning" for issue in issues)
    summary = {
        "schema_version": "1.0",
        "input": str(input_path),
        "rows": len(rows),
        "errors": error_count,
        "warnings": warning_count,
        "report": str(report_path),
    }

    if args.json_report:
        json_path = Path(args.json_report)
        json_path.parent.mkdir(parents=True, exist_ok=True)
        json_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if error_count:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
