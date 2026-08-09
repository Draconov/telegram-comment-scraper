from __future__ import annotations

import argparse
import csv
import itertools
import json
from collections import Counter, defaultdict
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
CATEGORICAL_FIELDS = ["target", "offense_type"]
AGREEMENT_FIELDS = ["offensive", "target", "target_presence", "vulgar", "offense_type", "discredit", "threat", *ASPECT_FIELDS]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate descriptive statistics and pairwise annotator agreement from annotated CSV data."
    )
    parser.add_argument("input", help="Annotated CSV. Multiple annotator rows per message_id are supported.")
    parser.add_argument(
        "--output-dir",
        default="data/annotated/statistics",
        help="Directory for statistics files.",
    )
    return parser.parse_args()


def clean(value: object) -> str:
    return "" if value is None else str(value).strip()


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def write_csv(path: Path, fieldnames: list[str], rows: Iterable[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def completed_rows(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    return [row for row in rows if clean(row.get("offensive")) in {"0", "1"}]


def frequency_rows(rows: list[dict[str, str]], field: str) -> list[dict[str, object]]:
    counts = Counter(clean(row.get(field)) for row in rows if clean(row.get(field)))
    total = sum(counts.values())
    return [
        {
            "field": field,
            "value": value,
            "count": count,
            "percentage": round(100.0 * count / total, 3) if total else 0.0,
        }
        for value, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    ]


def cohen_kappa(values_a: list[str], values_b: list[str]) -> tuple[float, float]:
    n = len(values_a)
    if n == 0:
        return float("nan"), float("nan")
    observed = sum(a == b for a, b in zip(values_a, values_b)) / n
    labels = sorted(set(values_a) | set(values_b))
    count_a = Counter(values_a)
    count_b = Counter(values_b)
    expected = sum((count_a[label] / n) * (count_b[label] / n) for label in labels)
    if expected == 1.0:
        kappa = 1.0 if observed == 1.0 else 0.0
    else:
        kappa = (observed - expected) / (1.0 - expected)
    return observed, kappa


def agreement_rows(rows: list[dict[str, str]]) -> list[dict[str, object]]:
    by_annotator: dict[str, dict[str, dict[str, str]]] = defaultdict(dict)
    for row in rows:
        annotator = clean(row.get("annotator_id"))
        message_id = clean(row.get("message_id"))
        if annotator and message_id:
            by_annotator[annotator][message_id] = row

    output: list[dict[str, object]] = []
    for annotator_a, annotator_b in itertools.combinations(sorted(by_annotator), 2):
        shared = sorted(set(by_annotator[annotator_a]) & set(by_annotator[annotator_b]))
        for field in AGREEMENT_FIELDS:
            values_a: list[str] = []
            values_b: list[str] = []
            for message_id in shared:
                a = clean(by_annotator[annotator_a][message_id].get(field))
                b = clean(by_annotator[annotator_b][message_id].get(field))
                if a and b:
                    values_a.append(a)
                    values_b.append(b)
            observed, kappa = cohen_kappa(values_a, values_b)
            if not values_a:
                continue
            output.append(
                {
                    "annotator_a": annotator_a,
                    "annotator_b": annotator_b,
                    "field": field,
                    "overlap_n": len(values_a),
                    "raw_agreement": round(observed, 6),
                    "cohen_kappa": round(kappa, 6),
                }
            )
    return output


def main() -> None:
    args = parse_args()
    input_path = Path(args.input)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    rows = read_rows(input_path)
    rows = completed_rows(rows)
    if not rows:
        raise SystemExit("No completed annotations found (offensive must contain 0 or 1).")

    label_freq: list[dict[str, object]] = []
    for field in ["offensive", "target", "target_presence", "vulgar", "offense_type", "discredit", "threat", *ASPECT_FIELDS]:
        label_freq.extend(frequency_rows(rows, field))
    write_csv(
        output_dir / "label_frequencies.csv",
        ["field", "value", "count", "percentage"],
        label_freq,
    )

    # Multi-label aspect co-occurrence matrix.
    co_rows: list[dict[str, object]] = []
    for aspect_a in ASPECT_FIELDS:
        for aspect_b in ASPECT_FIELDS:
            count = sum(
                clean(row.get(aspect_a)) == "1" and clean(row.get(aspect_b)) == "1"
                for row in rows
            )
            co_rows.append({"aspect_a": aspect_a, "aspect_b": aspect_b, "count": count})
    write_csv(output_dir / "aspect_cooccurrence.csv", ["aspect_a", "aspect_b", "count"], co_rows)

    # Per-source summary.
    by_source: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        source = clean(row.get("source")) or clean(row.get("source_id")) or "UNKNOWN"
        by_source[source].append(row)

    per_source: list[dict[str, object]] = []
    for source, group in sorted(by_source.items()):
        n = len(group)
        positives = sum(clean(row.get("offensive")) == "1" for row in group)
        hate = sum(clean(row.get("offense_type")) == "hate_speech" for row in group)
        vulgar = sum(clean(row.get("vulgar")) == "1" for row in group)
        threats = sum(clean(row.get("threat")) == "1" for row in group)
        per_source.append(
            {
                "source": source,
                "annotations": n,
                "offensive_count": positives,
                "offensive_percentage": round(100.0 * positives / n, 3),
                "hate_speech_count": hate,
                "vulgar_count": vulgar,
                "threat_count": threats,
            }
        )
    write_csv(
        output_dir / "per_source_summary.csv",
        [
            "source",
            "annotations",
            "offensive_count",
            "offensive_percentage",
            "hate_speech_count",
            "vulgar_count",
            "threat_count",
        ],
        per_source,
    )

    agreements = agreement_rows(rows)
    write_csv(
        output_dir / "inter_annotator_agreement.csv",
        ["annotator_a", "annotator_b", "field", "overlap_n", "raw_agreement", "cohen_kappa"],
        agreements,
    )

    unique_messages = {clean(row.get("message_id")) for row in rows if clean(row.get("message_id"))}
    annotators = sorted({clean(row.get("annotator_id")) for row in rows if clean(row.get("annotator_id"))})
    summary = {
        "schema_version": "1.0",
        "input": str(input_path),
        "completed_annotation_rows": len(rows),
        "unique_messages": len(unique_messages),
        "annotators": annotators,
        "offensive_count": sum(clean(row.get("offensive")) == "1" for row in rows),
        "non_offensive_count": sum(clean(row.get("offensive")) == "0" for row in rows),
        "hate_speech_count": sum(clean(row.get("offense_type")) == "hate_speech" for row in rows),
        "insult_count": sum(clean(row.get("offense_type")) == "insult" for row in rows),
        "threat_count": sum(clean(row.get("threat")) == "1" for row in rows),
        "discredit_count": sum(clean(row.get("discredit")) == "1" for row in rows),
        "output_files": [
            "label_frequencies.csv",
            "aspect_cooccurrence.csv",
            "per_source_summary.csv",
            "inter_annotator_agreement.csv",
        ],
    }
    (output_dir / "annotation_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
