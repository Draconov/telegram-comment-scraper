# Ukrainian case study — comparative classification results

<!-- BEGIN GENERATED: classification -->
Text-free aggregate snapshot of selected completed run `classification_results_final`.

## Dataset and design

980 eligible messages from 50 pseudonymized sources: 549 O and 431 N. TYPE: 498 TIN / 51 UNT. TARGET: 225 IND / 157 GRP / 116 OTH. No reviewed CSV supplied; provenance and hierarchical labels require verification.

![Class counts for the three label dimensions](figures/class_distribution.svg)

Representations: N-grams (37,687), TF-IDF (8,223), mBERT (768), UkrBERT (768). Test sizes: OFF: 196, TYPE: 110, TARGET: 100. The 24 RF/XGB configurations use stratified 80/20 splits (seed 42); metrics are sample accuracy and macro precision, recall and F1. See [the full experimental guide](../../../analysis/classification/README.md).

## Best observed configurations

| Task | Representation | Classifier | Accuracy | Macro-F1 |
|---|---|---|---:|---:|
| OFF | mBERT | Random Forest | 0.7908 | 0.7847 |
| TYPE | TF-IDF | XGBoost | 0.9091 | 0.7475 |
| TARGET | mBERT | XGBoost | 0.5900 | 0.5308 |

Scores describe a single holdout split. Compare macro-F1 and the majority-class baseline in the CSV, rather than accuracy alone. UA-OFF-500 is a separate offensive-only subset of the original validation pool.
<!-- END GENERATED: classification -->

## Regeneration

Run the [publication workflow](../../../docs/maintenance.md#publish-a-selected-completed-classification-run) to refresh this generated block and aggregate files from an explicitly selected completed export.

## Files

| File | Contents |
|---|---|
| [`classification_metrics.csv`](classification_metrics.csv) | All 24 configurations, including train/test sizes and majority accuracy |
| [`confusion_matrices.csv`](confusion_matrices.csv) | Aggregate confusion cells for all configurations |
| [`cosine_similarity.csv`](cosine_similarity.csv) | Four mean similarities for each representation, with pair counts |
| [`representation_sizes.csv`](representation_sizes.csv) | Full-sample matrix dimensions |
| [`label_statistics.csv`](label_statistics.csv) | Overall and label-level linguistic min/max/mean statistics; source-level rows intentionally omitted |
| [`run_summary.json`](run_summary.json) | Selected non-identifying settings, model metadata, software versions, exclusions and limitations |

The numerical CSVs preserve the values of the corresponding selected-run aggregate files (UTF-8, LF); `label_statistics.csv` omits source-level rows. The summary JSON contains selected run metadata, checksums of the manifest and aggregate inputs, and the validation status. The class-distribution SVG is regenerated from counts. The model checkpoint restoration and validation are documented there. The 16 point-level t-SNE plots, full source statistics and per-message artifacts remain in the private export. No independent annotation review or unseen benchmark performance is implied by this publication.
