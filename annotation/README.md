# Annotation module

This directory contains the fine-grained annotation specification and templates developed for the Ukrainian case study. For another language, adapt the codebook and lexicon with appropriate linguistic expertise. The shared OFF/TYPE/TARGET CSV interface is described in the [language adaptation guide](../docs/language-adaptation.md).

## Files

- `annotation_guidelines.md` — full human annotation rules.
- `annotation_guidelines.pdf` — shareable PDF version of the same rules.
- `taxonomy.md` — compact hierarchy and label definitions.
- `annotation_schema.json` — machine-readable field names, allowed values, and consistency rules.
- `annotation_template.csv` — CSV header/template for annotation data.
- `annotation_template.xlsx` — Excel annotation workbook with dropdown validation and a codebook.

## Recommended workflow

1. Export a scraper run and locate `comments_with_source_labels.csv`.
2. If available, provide the lexicon-analysis file `messages_with_matches.csv`.
3. Run `scripts/prepare_annotation_dataset.py` to create a balanced candidate file.
4. Copy/import the candidate rows into the `Annotation` sheet of `annotation_template.xlsx` or annotate the generated CSV directly.
5. Use a stable `annotator_id` for every annotation row.
6. Export/save the completed data as CSV using UTF-8.
7. Run `scripts/validate_annotations.py`.
8. Resolve validation errors and, for multi-annotator data, adjudicate disagreements.
9. Run `scripts/annotation_statistics.py` to generate descriptive statistics and agreement metrics.

## Example commands

```powershell
python scripts\prepare_annotation_dataset.py `
  --comments exports\<RUN_ID>\comments_with_source_labels.csv `
  --matches analysis\messages_with_matches.csv `
  --matched-size 500 `
  --unmatched-size 500 `
  --output data\candidates\messages_for_annotation.csv
```

If you do not have a match file yet:

```powershell
python scripts\prepare_annotation_dataset.py `
  --comments exports\<RUN_ID>\comments_with_source_labels.csv `
  --unmatched-size 500 `
  --output data\candidates\messages_for_annotation.csv
```

Validate annotations:

```powershell
python scripts\validate_annotations.py `
  data\annotated\annotated_messages.csv
```

Generate statistics:

```powershell
python scripts\annotation_statistics.py `
  data\annotated\annotated_messages.csv `
  --output-dir data\annotated\statistics
```

## Important methodological rule

`matched_term` and `matched_lexicon_category` are **retrieval metadata**. They must never be copied automatically into gold annotation labels. The human annotator labels the complete comment in context.

For the separate historical contextual validation codebook see [lexicon validation guidelines](../analysis/lexicon_validation/ANNOTATION_GUIDELINES.md). For the OFF/TYPE/TARGET hierarchy used in the completed classification run see [classification methodology](../analysis/classification/README.md). These schemes are related but not identical.
