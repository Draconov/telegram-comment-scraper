# Comparative offensive-language classification

This module implements the comparative stage of the Ukrainian offensive-language research project. It is separate from the frozen dictionary evaluation and does not connect to Telegram.

## 1. Installation

From the repository root with your virtual environment active:

```bash
python -m pip install -r analysis/classification/requirements.txt
python -m spacy download uk_core_news_sm
```

The full run downloads pretrained model files through Hugging Face. CPU execution is supported; CUDA is used if PyTorch reports it available. A model cache requires several GB of available disk space. The scraper's separate dependencies are not necessary for this offline stage.

## 2. Input layout

The runner was written to reproduce the archived August 2026 experiment. Supply the complete extracted export directory or a ZIP with this structure (a surrounding ZIP directory is allowed):

```text
20260824T150058Z_0e227acd_02/
├── sources.csv
└── validation_sample_2026-08-24_20-10-18/
    ├── validation_sample_key.csv
    └── annotations 2/
        └── validation_sample_annotator_A.csv
```

The current loader searches by these exact path suffixes and rejects missing or ambiguous matches. It is **not a generic classifier for arbitrary CSV files**. The annotations must contain the archived sample identifiers, text, dates, source, contextual/usage/target labels and parent text. The key must contain unique `sample_id`, `source_id` and `source` values. The sources table must contain `source_id`. Input files are hashed in the run manifest.

The archive is restricted; request authorized access from the researcher. Do not publish it or alter the original annotation files.

## 3. Run

**Full experiment (folder input):**

```powershell
python analysis/classification/run_experiments.py "exports/20260824T150058Z_0e227acd_02" --out "exports/classification_results_reproduction" --full --uk-model youscan/ukr-roberta-base
```

A ZIP path can replace the folder argument directly. Use a new `--out` directory; the current runner can overwrite files in an existing directory.

**Lexical-only development run:** omit `--full`. If the trained Ukrainian spaCy model is unavailable, the lexical-only mode falls back to a Ukrainian tokenizer and rule-based sentence segmentation. Such statistics are not equivalent to the full run.

**Optional reviewed labels:** add `--reviewed-csv "data/reviewed_labels.csv"` when a completed review actually exists. The CSV must contain `ID,OFF,TYPE,TARGET` and exactly one row for every original sample ID, including excluded/uncertain rows. Do not supply the unfilled blind template. If labels change, repeat all experiments and report the new version separately. Supplying a CSV is not itself evidence of independent human annotation.

## 4. Methodology

- OFF: `O` (offensive), `N` (non-offensive); `REVIEW` is excluded from binary evaluation.
- TYPE: `TIN` (targeted), `UNT` (untargeted), `NA` for non-offensive/uncertain texts.
- TARGET: `IND` (individual), `GRP` (group), `OTH` (other), `NA` outside TIN.

The archived OFF labels are preserved. The default TYPE/TARGET mapping uses archived target information as a proxy for targeted offense; it requires contextual verification. The completed run excludes 13 invalid source/date records, four uncertain records and three normalized duplicate texts. The original 1,000 records remain in the review export.

The full experiment uses `uk_core_news_sm` to tokenize words and sentences. It generates lowercase token counts, unique tokens, character counts, and min/max/mean summaries by source and label. Punctuation is included in the non-space token counts. Lexical features use Ukrainian stopwords, word n-grams (1–3) and unigram TF-IDF. The semantic features use attention-mask mean pooling of last hidden states from `bert-base-multilingual-cased` and `youscan/ukr-roberta-base` (512-token maximum). The latter loads SafeTensors from `refs/pr/2`; the runner restores the exact saved tied decoder embedding when required and rejects other missing/mismatched weights. The completed run recorded the resolved Ukrainian checkpoint revision; the exact multilingual checkpoint revision was not captured.

Full-sample vectors are used only for descriptive analysis. Sparse representations are reduced with TruncatedSVD (up to 50 dimensions) for t-SNE; coordinates are reused across source/OFF/TYPE/TARGET plots. Cosine similarity means are calculated over distinct pairs, excluding self-comparisons. Classifiers use stratified 80/20 splits, seed 42 and training-only fitted lexical vectorizers. Both Random Forest and XGBoost are evaluated for each representation and label dimension; undefined labels are excluded. Report accuracy and macro precision, recall and F1, with the majority-class baseline as a diagnostic.

## 5. Outputs

| File | Purpose |
|---|---|
| `dataset_experimental.csv` | Eligible messages and hierarchical labels |
| `dataset_review.csv` | Original sample and inclusion/exclusion reasons |
| `blind_human_review.csv` | Blank review template containing private text/context |
| `text_statistics.csv`, `group_statistics.csv` | Per-message and grouped statistics |
| `representation_sizes.csv`, `cosine_similarity.csv` | Feature dimensions and similarity analysis |
| `classification_metrics.csv` | 24 experiment rows in a full run |
| `confusion_matrices.csv`, `test_predictions.csv`, `splits.csv` | Evaluation evidence and partitions |
| `*.npy`, `*.npz`, `*_vocabulary.json` | Per-message representations and vocabulary |
| `*_tsne_coordinates.csv`, `figures/` | Coordinates and 16 t-SNE plots plus a distribution plot |
| `model_loading_metadata.json`, `run_manifest.json` | Loading checks, input hashes and experiment settings |

Results are written progressively. A successful run ends with `DONE`; verify the manifest, four representations, 24 metric rows, 16 similarity rows and 17 PNGs. Check that model metadata reports no remaining missing or mismatched weights. `UNEXPECTED` language-model head weights can be normal for encoder-only extraction; unresolved `MISSING` weights are not. Do not bypass safe model loading or use partial outputs as a completed run.

The outputs contain restricted data and must stay outside Git. See [the data-access guide](../../docs/data-access.md). A text-free aggregate snapshot of the completed run is available in [research/evaluation/classification](../../research/evaluation/classification/README.md).

## 6. Limitations

The dataset is a stratified development sample, not a representative estimate of all Telegram messages. The label mapping, reference-label provenance, class imbalance, near-duplicates and thread/source dependence limit inference. A separate unseen or source-disjoint evaluation would strengthen the claims. Results are not directly comparable to the weighted frozen-lexicon evaluation, which uses a different denominator and metric definition.
