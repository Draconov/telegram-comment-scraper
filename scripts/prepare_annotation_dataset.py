from __future__ import annotations

import argparse
import csv
import hashlib
import random
import re
from collections import defaultdict
from pathlib import Path
from typing import Iterable

OUTPUT_COLUMNS = [
    "message_id",
    "source_id",
    "source",
    "telegram_username",
    "message_url",
    "date",
    "language",
    "post_text",
    "text",
    "candidate_origin",
    "matched_term",
    "matched_lexicon_category",
    "offensive",
    "target",
    "target_presence",
    "vulgar",
    "offense_type",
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
    "annotator_id",
    "annotation_notes",
]

ANNOTATION_COLUMNS = OUTPUT_COLUMNS[12:]

COLUMN_CANDIDATES = {
    "message_id": ("comment_uid", "message_id", "comment_id", "id"),
    "source_id": ("source_id",),
    "source": ("channel_title", "source", "channel", "source_name"),
    "telegram_username": ("telegram_username", "username", "channel_username"),
    "message_url": ("post_url", "message_url", "url"),
    "date": ("comment_date", "date", "created_at", "timestamp"),
    "language": ("language", "lang"),
    "post_text": ("post_text", "context", "parent_text"),
    "text": ("comment_text", "text", "message_text", "message", "content"),
}

MATCH_TERM_CANDIDATES = (
    "matched_term",
    "matched_word",
    "matched_words",
    "matched_terms",
    "offensive_word",
    "word",
    "term",
    "match",
)
MATCH_CATEGORY_CANDIDATES = (
    "matched_lexicon_category",
    "matched_category",
    "matched_categories",
    "lexicon_category",
    "dictionary_category",
    "category",
    "categories",
    "aspect",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Prepare a reproducible manual-annotation candidate file from the "
            "scraper export and, optionally, a lexicon-match file."
        )
    )
    parser.add_argument(
        "--comments",
        required=True,
        help="Path to comments_with_source_labels.csv (or a compatible CSV).",
    )
    parser.add_argument(
        "--matches",
        help="Optional messages_with_matches.csv produced by lexicon analysis.",
    )
    parser.add_argument(
        "--matched-size",
        type=int,
        default=500,
        help="Maximum number of lexicon-matched messages to sample (default: 500). Use 0 for none.",
    )
    parser.add_argument(
        "--unmatched-size",
        type=int,
        default=500,
        help="Maximum number of unmatched comments to sample (default: 500). Use 0 for none.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducible sampling and shuffling (default: 42).",
    )
    parser.add_argument(
        "--output",
        default="data/candidates/messages_for_annotation.csv",
        help="Output CSV path.",
    )
    return parser.parse_args()


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        raise FileNotFoundError(f"CSV not found: {path}")
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def clean(value: object) -> str:
    return "" if value is None else str(value).strip()


def normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", value.casefold()).strip()


def first_value(row: dict[str, str], candidates: Iterable[str]) -> str:
    for name in candidates:
        if name in row and clean(row.get(name)):
            return clean(row.get(name))
    return ""


def stable_generated_id(text: str, source_id: str, date: str) -> str:
    payload = f"{source_id}\x1f{date}\x1f{normalize_text(text)}".encode("utf-8")
    return "generated_" + hashlib.sha256(payload).hexdigest()[:20]


def canonical_comment(row: dict[str, str]) -> dict[str, str] | None:
    out = {field: first_value(row, candidates) for field, candidates in COLUMN_CANDIDATES.items()}
    if not out["text"]:
        return None
    if not out["message_id"]:
        out["message_id"] = stable_generated_id(out["text"], out["source_id"], out["date"])
    return out


def key_for(message_id: str, text: str) -> str:
    if message_id:
        return "id:" + message_id
    return "text:" + normalize_text(text)


def sample_at_most(rows: list[dict[str, str]], size: int, rng: random.Random) -> list[dict[str, str]]:
    if size <= 0:
        return []
    if len(rows) <= size:
        return list(rows)
    return rng.sample(rows, size)


def aggregate_matches(rows: list[dict[str, str]]) -> tuple[dict[str, dict[str, set[str]]], set[str]]:
    aggregated: dict[str, dict[str, set[str]]] = defaultdict(
        lambda: {"terms": set(), "categories": set()}
    )
    text_keys: set[str] = set()

    for row in rows:
        message_id = first_value(row, COLUMN_CANDIDATES["message_id"])
        text = first_value(row, COLUMN_CANDIDATES["text"])
        term = first_value(row, MATCH_TERM_CANDIDATES)
        category = first_value(row, MATCH_CATEGORY_CANDIDATES)

        possible_keys: list[str] = []
        if message_id:
            possible_keys.append("id:" + message_id)
        if text:
            text_key = "text:" + normalize_text(text)
            possible_keys.append(text_key)
            text_keys.add(text_key)

        for key in possible_keys:
            if term:
                aggregated[key]["terms"].add(term)
            if category:
                aggregated[key]["categories"].add(category)
            # Keep the key even if term/category columns are absent; the row itself
            # still identifies the message as part of the matched-candidate pool.
            _ = aggregated[key]

    return aggregated, text_keys


def blank_annotation_values() -> dict[str, str]:
    return {name: "" for name in ANNOTATION_COLUMNS}


def main() -> None:
    args = parse_args()
    if args.matched_size < 0 or args.unmatched_size < 0:
        raise SystemExit("Sample sizes must be zero or positive integers.")

    rng = random.Random(args.seed)
    raw_comments = read_csv(Path(args.comments))

    comments_by_key: dict[str, dict[str, str]] = {}
    text_key_to_primary: dict[str, str] = {}
    skipped_empty = 0

    for raw in raw_comments:
        comment = canonical_comment(raw)
        if comment is None:
            skipped_empty += 1
            continue
        primary_key = key_for(comment["message_id"], comment["text"])
        comments_by_key.setdefault(primary_key, comment)
        text_key_to_primary.setdefault("text:" + normalize_text(comment["text"]), primary_key)

    match_map: dict[str, dict[str, set[str]]] = {}
    if args.matches:
        raw_matches = read_csv(Path(args.matches))
        match_map, _ = aggregate_matches(raw_matches)

    matched_primary_keys: set[str] = set()
    match_info_by_primary: dict[str, dict[str, set[str]]] = defaultdict(
        lambda: {"terms": set(), "categories": set()}
    )

    if match_map:
        for match_key, info in match_map.items():
            primary_key = match_key if match_key in comments_by_key else None
            if primary_key is None and match_key.startswith("text:"):
                primary_key = text_key_to_primary.get(match_key)
            if primary_key is None:
                continue
            matched_primary_keys.add(primary_key)
            match_info_by_primary[primary_key]["terms"].update(info["terms"])
            match_info_by_primary[primary_key]["categories"].update(info["categories"])

    matched_pool = [comments_by_key[k] for k in matched_primary_keys]
    unmatched_pool = [
        comment for key, comment in comments_by_key.items() if key not in matched_primary_keys
    ]

    selected_matched = sample_at_most(matched_pool, args.matched_size, rng)
    selected_unmatched = sample_at_most(unmatched_pool, args.unmatched_size, rng)

    output_rows: list[dict[str, str]] = []

    for comment in selected_matched:
        primary_key = key_for(comment["message_id"], comment["text"])
        info = match_info_by_primary[primary_key]
        row = {**comment}
        row.update(
            {
                "candidate_origin": "lexicon_match",
                "matched_term": " | ".join(sorted(info["terms"])),
                "matched_lexicon_category": " | ".join(sorted(info["categories"])),
            }
        )
        row.update(blank_annotation_values())
        output_rows.append(row)

    for comment in selected_unmatched:
        row = {**comment}
        row.update(
            {
                "candidate_origin": "random_unmatched",
                "matched_term": "",
                "matched_lexicon_category": "",
            }
        )
        row.update(blank_annotation_values())
        output_rows.append(row)

    rng.shuffle(output_rows)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_COLUMNS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(output_rows)

    print(f"Comments read: {len(raw_comments)}")
    print(f"Usable unique comments: {len(comments_by_key)}")
    if skipped_empty:
        print(f"Skipped empty-text rows: {skipped_empty}")
    if args.matches:
        print(f"Matched messages linked to comments: {len(matched_primary_keys)}")
    print(f"Selected matched candidates: {len(selected_matched)}")
    print(f"Selected unmatched candidates: {len(selected_unmatched)}")
    print(f"Total rows written: {len(output_rows)}")
    print(f"Random seed: {args.seed}")
    print(f"Output: {output_path}")


if __name__ == "__main__":
    main()
