# Package contents

This package is an additive annotation module for `Draconov/telegram-comment-scraper`.

## Documentation and specification

- `annotation/annotation_guidelines.md` — full annotation codebook (v1.0).
- `annotation/annotation_guidelines.pdf` — PDF version of the codebook.
- `annotation/taxonomy.md` — concise hierarchy and Mermaid taxonomy diagram.
- `annotation/annotation_schema.json` — machine-readable schema and consistency rules.
- `annotation/README.md` — operational workflow and PowerShell examples.

## Annotation templates

- `annotation/annotation_template.xlsx` — Excel workbook with README, Annotation, Codebook, Lists sheets, dropdown validation, and visual grouping.
- `annotation/annotation_template.csv` — canonical CSV header template.

## Scripts

- `scripts/prepare_annotation_dataset.py` — creates reproducible matched/unmatched annotation samples from scraper exports.
- `scripts/validate_annotations.py` — validates allowed values and cross-label consistency.
- `scripts/annotation_statistics.py` — generates label frequencies, aspect co-occurrence, per-source summaries, and pairwise Cohen's kappa/raw agreement when multiple annotators overlap.

## Data directories

- `data/candidates/.gitkeep` — destination for candidate annotation data.
- `data/annotated/.gitkeep` — destination for completed annotations/statistics.

## Examples

- `examples/comments_with_source_labels.example.csv` — miniature scraper-export fixture.
- `examples/messages_with_matches.example.csv` — miniature lexicon-match fixture.
- `examples/annotated_messages.example.csv` — valid two-annotator example dataset.

## Integration

- `INTEGRATION.md` — how to copy the module into the existing repository and a suggested root README snippet.
