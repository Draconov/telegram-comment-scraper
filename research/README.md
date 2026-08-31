# Ukrainian Offensive-Language Research Package

Contents:
1. `dataset/ua_off_500.csv` — 500 offensive texts with six-level Ukrainian taxonomy labels (private research use).
2. `dataset/ua_off_500_sample_50.csv` — 50-row private research sample.
3. `dataset/ua_off_500_public_metadata.csv` — text-free metadata safe for the public repository.
4. `taxonomy/ukrainian_offensive_taxonomy.md`.
5. `annotation/ANNOTATION_GUIDELINES_UA_OFF_500.md`.
6. `lexicons/offensive_lexicon_v1.csv`.
7. `lexicons/offensive_lexicon_v2_development.csv`.
8. `evaluation/lexicon_v1/` — frozen v1 evaluation.
9. `private/` — provenance files that must not be committed publicly.

## Current status
- UA-OFF-500: 500/500 rows generated.
- Six explicit taxonomy levels: complete.
- Lexicon v1 evaluation: frozen.
- Lexicon v2-development: generated from false-negative review.
- Independent unseen v2 evaluation: not yet performed.
- Independent two-human annotation of UA-OFF-500: not performed.

Reference methodology:
- https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0319900
- https://github.com/NataliaVanetik/reFarad500Dataset
