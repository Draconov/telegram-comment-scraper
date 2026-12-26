# Adapting the toolkit to another language

The toolkit is language-configurable, while the Ukrainian diploma is a frozen research case study. Collection, SQLite exports, sampling, statistics, t-SNE, cosine similarity and supervised evaluation are reusable. A lexicon, annotation decisions, tokenizer and pretrained encoder must be appropriate to the intended language; changing a language code alone is insufficient.

## 1. Collect and annotate

Populate your own `sources.csv` with language and topic metadata (the `language` field is descriptive, not an automatic language filter). Set collection limits in `config.yaml`. The collector saves Unicode text without translating it. If working from an external annotated corpus, skip collection entirely.

Supply a UTF-8 lexicon CSV or TXT via `--dictionary` to the lexical analyzer and sampling tool. Review the lexicon and annotation guidelines with speakers familiar with the target language. The current matcher normalizes Unicode, apostrophes, hyphens, and case, and uses whole-term regular expressions; languages without whitespace word boundaries, complex morphology, or unusual orthography may need a different matcher. No universal lexical accuracy is claimed.

## 2. Standard dataset

Save a UTF-8 CSV under ignored `data/` with these case-sensitive columns:

| Column | Meaning |
|---|---|
| ID | Unique stable message ID (string) |
| Text | Original message |
| Source | Nonempty pseudonymous source code |
| Date | Optional ISO 8601 date/time |
| OFF | O, N, or REVIEW (uncertain; excluded) |
| TYPE | TIN, UNT for O; otherwise NA |
| TARGET | IND, GRP, OTH for TIN; otherwise NA |
| parent_post_text | Optional context, not an input feature |

The schema uses a shared OLID-style hierarchy. Adapt category definitions to the language and culture, and document label provenance. The runner does not annotate or infer the generic CSV labels. A single label-only CSV can be used with `--reviewed-csv` if it has all original IDs; this is optional and does not establish independent review. See `examples/classification_dataset.example.csv` for format only; it is intentionally too small to train models.

## 3. Language profile

Copy `analysis/classification/profiles/english.example.json` into ignored `data/` and modify it. All seven fields are required:

| Field | Meaning |
|---|---|
| language | Short case-study identifier, e.g. en, uk, de, ar, zh-Hans |
| spacy_language | spaCy language code, e.g. en or xx for a supported multilingual pipeline |
| spacy_model | Installed trained spaCy pipeline (full mode requires it) |
| multilingual_checkpoint | Hugging Face checkpoint used for the multilingual semantic role |
| multilingual_revision | Branch, tag or preferably immutable commit |
| language_checkpoint | Target-language encoder checkpoint |
| language_revision | Branch, tag or preferably immutable commit |

Choose encoder models with SafeTensors weights, a compatible tokenizer, and a last hidden state suitable for attention-mask mean pooling. Generic representations use the output names `mBERT` and `LanguageBERT` as role identifiers; actual checkpoints are recorded in the manifest. The YouScan weight-restoration exception is restricted to the known conversion revision. Other missing/mismatched weights are rejected. For unsupported spaCy languages or models, implement and validate a suitable tokenization backend before claiming full results. In lexical-only mode a supported blank spaCy language can be used as a fallback, with different statistics; it cannot be published as a completed four-representation experiment.

## 4. Run and publish

```bash
python -m pip install -r analysis/classification/requirements.txt
python -m spacy download en_core_web_sm
python analysis/classification/run_experiments.py "data/labeled_en.csv" --input-format labeled-csv --profile analysis/classification/profiles/english.example.json --out "exports/classification_en_001" --full
python research/scripts/publish_classification_run.py --run-dir "exports/classification_en_001" --run-id en-001
python research/scripts/publish_classification_run.py --run-dir "exports/classification_en_001" --run-id en-001 --write
```

Use a fresh output directory. The model and tokenizer must be suitable for the texts, and their downloads must succeed. All three tasks must have sufficient examples in every class to support stratified 80/20 train/test partitions; t-SNE requires at least 31 eligible texts. An English profile is included as a configuration example, not evidence of English benchmark performance. The existing Ukrainian command is unchanged (legacy archive mode). Generic runs are published under `research/case_studies/<language>/<run-id>/`, not over the Ukrainian research snapshot. Do not commit raw text, per-message vectors, test predictions, source mappings, credentials or private annotation files. The publisher checks computational consistency, not language coverage, label provenance or scientific validity.
