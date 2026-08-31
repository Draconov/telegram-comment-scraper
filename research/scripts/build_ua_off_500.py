from __future__ import annotations

"""
Rebuild the UA-OFF-500 development dataset from evaluated_sample_with_key.csv.

Standard-library only. The exact 500 selected validation IDs are read from the
public metadata file committed with the research package. The script then
re-applies the documented six-level derived taxonomy mapping.

This reproduces the development artifact; it does not replace independent
human annotation.
"""

import argparse
import csv
import hashlib
import re
from pathlib import Path

SECOND_PERSON_RE = re.compile(
    r"\b(ти|ты|тебе|тебя|тобі|тво(?:й|я|є|ю|ї)|твій|твоя|твоє|твою|ви|вы|вам|вас|ваш|ваша|ваше|вашу|"
    r"йди|иди|пішов|пошел|здохни|сдохни|вбийся|убейся|заткнись|мовчи|молчи|брысь|разбань|"
    r"подивись|посмотри|слухай|слушай|думай|думайте)\b",
    re.I,
)
DISCREDIT_RE = re.compile(
    r"\b(зрад\w*|предател\w*|шахра\w*|мошенн\w*|коруп\w*|продажн\w*|лицемір\w*|лицемер\w*|"
    r"лжив\w*|брех\w*|врун\w*|крад\w*|вор\w*|марод\w*|агент\w*|бот\w*|обман\w*|"
    r"некомпет\w*|бездар\w*|профнеприд\w*|криш\w*)\b",
    re.I,
)
VULGAR_RE = re.compile(
    r"(бля|бляд|блять|еб|ёб|єб|їб|йоб|хуй|хуя|хує|хуё|пизд|пізд|пзд|сука|сучк|"
    r"гандон|жоп|срак|ср\*|сра|обіср|говн|гівн|гімн|лайно|дроч|трах|нахуй|нахер|"
    r"хер\b|херн|ху\*|долбо|хуес|хуєс|ахуе|аху|вйоб|угандош|посер|ебач|пох\b|хулі|"
    r"мудил|мудак|пидор|підар|підарас|пидары|петушин|опущенн|шлюх|шалава|повія)",
    re.I,
)

def read_rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def level2(r):
    if r["target_type"] == "group":
        return "group"
    if r["target_type"] == "individual":
        if r["usage_type"] == "group_slur_or_hate" or r["primary_aspect_gold"] in {
            "Homophobia", "Misogyny / Sexism", "Classism / Social status insult"
        }:
            return "individual_related_to_group"
        return "individual"
    return "other"

def level3(r):
    text = r["text"]
    if r["target_type"] == "self":
        return "present"
    if r["target_type"] in {"none", "event_or_object", "institution"}:
        return "absent"
    if SECOND_PERSON_RE.search(text):
        return "present"
    if r["usage_type"] == "direct_insult":
        if re.search(r"\b(він|он|вона|она|вони|они|його|его|її|ее|цей|этот|эта|ці|эти)\b", text, re.I):
            return "absent"
        return "present"
    return "absent"

def level4(r):
    if r["primary_aspect_gold"] in {
        "Profanity / Vulgarity", "Sexual vulgarity", "Scatological vulgarity"
    }:
        return "vulgar"
    return "vulgar" if VULGAR_RE.search(r["text"]) else "non_vulgar"

def level5(r):
    if r["usage_type"] == "threat_or_harm":
        return "threat"
    if r["usage_type"] == "group_slur_or_hate":
        return "hate_speech"
    if r["usage_type"] == "dehumanization" and r["target_type"] == "group":
        return "hate_speech"
    if r["usage_type"] == "direct_insult" and DISCREDIT_RE.search(r["text"]):
        return "discrediting"
    return "insult"

def level6(r):
    text = r["text"].lower()
    mapping = {
        "Homophobia": "homophobia",
        "Misogyny / Sexism": "sexism",
        "Ableism / Intelligence insult": "ableism",
        "Classism / Social status insult": "classism",
        "Religious / devil-based insult": "religious_offense",
        "Dehumanization / Animalization": "dehumanization",
    }
    aspects = [mapping[r["primary_aspect_gold"]]] if r["primary_aspect_gold"] in mapping else []
    if re.search(r"євр|евре|жид|цыган|циган|чурок|негр|етнос|рас[аы]|білих|белых", text):
        aspects.append("racism_ethnicity")
    if re.search(r"русн|русск|россиян|росіян|кацап|москал|рашк|рашик|хохл|украинц|українц|срашк|чушк", text):
        aspects.append("xenophobia_nationality")
    if re.search(r"рашист|бандеров|нацист|лівац|левац|соро|зелен(их|ые)|ватн", text):
        aspects.append("ideologism")
    if (r["usage_type"] == "group_slur_or_hate" and re.search(r"\b(50|51|52|53|54|55)\b", text)) or "климакс" in text:
        aspects.append("ageism")
    if not aspects:
        aspects = ["other"]
    return ";".join(dict.fromkeys(aspects))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--evaluated-sample", required=True)
    ap.add_argument(
        "--selection-metadata",
        default="research/dataset/ua_off_500_public_metadata.csv",
        help="Public metadata file containing the exact 500 validation_sample_id values.",
    )
    ap.add_argument("--output", required=True)
    args = ap.parse_args()

    evaluated = {r["sample_id"]: r for r in read_rows(Path(args.evaluated_sample))}
    metadata = read_rows(Path(args.selection_metadata))
    selected_ids = [r["validation_sample_id"] for r in metadata]

    if len(selected_ids) != 500 or len(set(selected_ids)) != 500:
        raise ValueError("Selection metadata must contain 500 unique validation_sample_id values.")

    missing = [sid for sid in selected_ids if sid not in evaluated]
    if missing:
        raise ValueError(f"Selected IDs missing from evaluated sample: {missing[:10]}")

    selected = [dict(evaluated[sid]) for sid in selected_ids]
    source_codes = {
        r["validation_sample_id"]: r["source_code"]
        for r in metadata
    }
    uaoff_ids = {
        r["validation_sample_id"]: r["uaoff_id"]
        for r in metadata
    }

    for r in selected:
        sid = r["sample_id"]
        if r["context_label"] != "offensive":
            raise ValueError(f"{sid} is no longer labelled offensive.")
        r["uaoff_id"] = uaoff_ids[sid]
        r["source_code"] = source_codes[sid]
        r["level_1_offensiveness"] = "offensive"
        r["level_2_target"] = level2(r)
        r["level_3_target_presence"] = level3(r)
        r["level_4_vulgarity"] = level4(r)
        r["level_5_offense_type"] = level5(r)
        r["level_6_aspects"] = level6(r)
        r["text_sha256"] = hashlib.sha256(r["text"].encode("utf-8")).hexdigest()

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(selected[0].keys())
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(selected)

if __name__ == "__main__":
    main()
