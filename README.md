# Telegram Offensive Language Research Toolkit

A configurable Python toolkit for collecting Telegram discussions, constructing language-specific offensive-language resources, evaluating lexical retrieval, and comparing supervised text classifiers. **Ukrainian is the first documented research case study, not a restriction of the toolkit.** Developed for the final project **Methods for Collecting, Annotating, and Analyzing Ukrainian Offensive Lexicon from Social Media Texts for NLP Applications** (SCE – Shamoon College of Engineering).

## Research workflow

```mermaid
flowchart TD
    A[Public Telegram sources] --> B[Collection and SQLite storage]
    B --> C[Versioned CSV exports]
    C --> D[Language-specific lexicon and stratified sampling]
    D --> E[Contextual reference labels]
    E --> F[Lexical baseline evaluation]
    E --> G[Optional fine-grained research subset]
    E --> H[OFF / TYPE / TARGET classification dataset]
    H --> I[Configured spaCy statistics]
    H --> J[N-grams / TF-IDF / multilingual and language-specific embeddings]
    J --> K[t-SNE and cosine similarity]
    J --> L[Random Forest and XGBoost]
```

## Ukrainian case study at a glance

| Resource or experiment | Scope |
|---|---:|
| Archived analysis population | 104,541 messages |
| Frozen offensive lexicon v1 | 162 entries |
| Development lexicon v2 | 224 entries |
| Contextual validation sample | 1,000 messages (996 binary labels) |
| UA-OFF-500 | 500 offensive messages, six taxonomy dimensions |

<!-- BEGIN GENERATED: classification -->
Selected classification run: `classification_results_final`.

| Classification resource | Scope |
|---|---:|
| Eligible messages | 980 |
| Pseudonymized sources | 50 |
| Classifier configurations | 24 |
| t-SNE figures | 16 |

Best observed **macro-F1** on stratified 80/20 test partitions (seed 42):

| Task | Representation | Classifier | Accuracy | Macro-F1 |
|---|---|---|---:|---:|
| OFF | mBERT | Random Forest | 0.7908 | 0.7847 |
| TYPE | TF-IDF | XGBoost | 0.9091 | 0.7475 |
| TARGET | mBERT | XGBoost | 0.5900 | 0.5308 |

No reviewed CSV supplied; provenance and hierarchical labels require verification.
<!-- END GENERATED: classification -->

These are development-sample results, conditional on the reference labels and label preparation documented for the selected run. They are not population-weighted estimates or results from an independently verified benchmark. The corpus manifest and historical analyzer counts differ by 15 comments. Lexicon v2 has not been independently evaluated on unseen data. See the [research results](research/RESEARCH_RESULTS_SUMMARY.md) and [classification evaluation](research/evaluation/classification/README.md).

## Quick start

Use Python 3.10+ for collection; Python 3.11–3.13 is a practical starting point for classification, subject to wheel availability on your platform. From the repository root:

**Windows (PowerShell)**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

### A. Collect new messages

```powershell
python -m pip install -r requirements.txt
Copy-Item .env.example .env
Copy-Item sources.example.csv sources.csv
```

On macOS/Linux, use `cp` instead of `Copy-Item`. Set your own Telegram API credentials and a private anonymization salt in `.env`, populate `sources.csv`, and review `config.yaml` before collecting.

```bash
python run_scraper.py
```

The first execution requests Telegram QR authentication. Later runs reuse the local session. See the [collection guide](docs/collection.md) for configuration, run history, export commands and troubleshooting.

### B. Analyze an existing collection

No Telegram login is required for offline analysis.

```bash
python -m analysis.lexicon_validation.analyze_scraping_results --input "exports/YOUR_RUN_ID" --dictionary lexicons/offensive_lexicon.csv --include-posts
```

Follow the [lexicon validation guide](analysis/lexicon_validation/README.md) to generate a blinded sample, retain its prediction key, and evaluate the frozen dictionary against reference labels.

### C. Analyze your own labeled dataset in another language

Provide a UTF-8 CSV with `ID,Text,Source,OFF,TYPE,TARGET` and optionally `Date`. Use a language profile specifying the spaCy model, stopword language, and semantic checkpoints. For example, for English:

```bash
python -m pip install -r analysis/classification/requirements.txt
python -m spacy download en_core_web_sm
python analysis/classification/run_experiments.py "data/labeled_en.csv" --input-format labeled-csv --profile analysis/classification/profiles/english.example.json --out "exports/classification_en_001" --full
```

Choose a suitable installed tokenizer and compatible pretrained checkpoints for your language. The English profile is a configuration example, not a published benchmark. See [language adaptation](docs/language-adaptation.md) for dataset requirements, limitations, and how to choose a lexicon.

### D. Reproduce the Ukrainian case study

```bash
python -m pip install -r analysis/classification/requirements.txt
python -m spacy download uk_core_news_sm
python analysis/classification/run_experiments.py "exports/20260824T150058Z_0e227acd_02" --out "exports/classification_results_reproduction" --full --uk-model youscan/ukr-roberta-base
```

The input is the **restricted historical export**, not a file supplied by this public repository. The script accepts either an extracted folder or a ZIP archive with the documented input layout. The `--full` flag enables both pretrained semantic representations and requires the trained spaCy model. Use a fresh output folder for every run. See the [classification guide](analysis/classification/README.md) for the required inputs, optional reviewed-label file, outputs and model-loading checks.

### E. Publish aggregate results from a selected completed run

```powershell
python research/scripts/publish_classification_run.py --run-dir "exports/classification_results_final" --write
```

Omit `--write` for a validation-only preview; use `--check` to verify that the public snapshot matches the selected run. This regenerates aggregate CSVs and the numerical README blocks without retraining classifiers or copying private message data. See the [maintenance guide](docs/maintenance.md#publish-a-selected-completed-classification-run). New labeled-CSV runs publish to `research/case_studies/<language>/<run-id>/`, leaving the historical Ukrainian results untouched.

## Repository map

| Location | Purpose |
|---|---|
| [`src/`](src/) | Telegram session, collection, SQLite and export implementation |
| [`analysis/lexicon_validation/`](analysis/lexicon_validation/) | Lexical retrieval, stratified sampling and metrics |
| [`analysis/classification/`](analysis/classification/) | Statistics, text representations, t-SNE, similarity and supervised classifiers |
| [`annotation/`](annotation/) | Annotation specifications, schemas and templates |
| [`scripts/`](scripts/) | Auxiliary annotation preparation, validation and statistics |
| [`lexicons/`](lexicons/) | Operational dictionary files |
| [`research/`](research/) | Versioned research resources, dataset documentation and aggregate results |
| [`examples/`](examples/) | Small illustrative CSV fixtures (not the research corpus) |
| [`tests/`](tests/) | Collection/export integration tests |
| [`docs/`](docs/) | Detailed operation, data access and maintenance guidance |

## Dataset access and responsible use

The actual Telegram texts, parent messages, annotation worksheets, identifiers, predictions and per-message representations are restricted research materials. They are **not included** in this public repository. The supervisor can receive the complete dataset workbook and experimental export via a private link supplied by the researcher. The [data access guide](docs/data-access.md) distinguishes public artifacts from restricted data and lists the files needed for academic review. Pseudonymization is not anonymization; distinctive text and metadata can remain identifiable. The resources contain offensive vocabulary for research purposes.

## Tests

```bash
python -m unittest discover -s tests -v
python -m unittest discover -s analysis/lexicon_validation/tests -v
python -m unittest discover -s research/tests -v
```

The automated workflow runs these suites with example/synthetic inputs, without contacting Telegram or downloading transformer checkpoints. Full classification reproduction requires private input data and external model downloads.
