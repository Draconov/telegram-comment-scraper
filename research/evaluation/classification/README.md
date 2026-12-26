# Comparative classification results

Text-free aggregate snapshot of the completed `classification_results_final` export. The full run and original dataset remain restricted. This folder contains no raw messages, per-message identifiers, private source mappings, prediction records or feature vectors.

## Dataset and design

980 eligible messages from 50 pseudonymized sources: 549 O and 431 N. TYPE: 498 TIN / 51 UNT. TARGET: 225 IND / 157 GRP / 116 OTH. The labels are conditional on archived contextual annotations; TYPE/TARGET were derived using existing target fields, with no reviewed CSV supplied. The 20 exclusions and checkpoint details are recorded in `run_summary.json`.

![Class counts for the three label dimensions](figures/class_distribution.png)

All four representations were evaluated with RF and XGB on OFF, TYPE and TARGET. Stratified test splits use 20% of the applicable dataset and seed 42; the corresponding test sizes are 196, 110 and 100. Metrics are unweighted sample accuracy and macro precision, recall and F1. See [the full experimental guide](../../../analysis/classification/README.md).

## Best observed configurations

| Task | Representation | Classifier | Accuracy | Macro-F1 |
|---|---|---|---:|---:|
| OFF | mBERT | RF | 0.7908 | 0.7847 |
| TYPE | TF-IDF | XGB | 0.9091 | 0.7475 |
| TARGET | mBERT | XGB | 0.5900 | 0.5308 |

No representation is best across all three tasks. The scores are from one stratified holdout split, not repeated cross-validation. The TYPE majority-class accuracy is approximately 0.9091, so accuracy alone is misleading. The six-level UA-OFF-500 resource is a separate offensive-only subset of the same validation pool.

## Files

| File | Contents |
|---|---|
| [`classification_metrics.csv`](classification_metrics.csv) | All 24 configurations, including train/test sizes and majority accuracy |
| [`confusion_matrices.csv`](confusion_matrices.csv) | Aggregate confusion cells for all configurations |
| [`cosine_similarity.csv`](cosine_similarity.csv) | Four mean similarities for each representation, with pair counts |
| [`representation_sizes.csv`](representation_sizes.csv) | Full-sample matrix dimensions |
| [`label_statistics.csv`](label_statistics.csv) | Overall and label-level linguistic min/max/mean statistics; source-level rows intentionally omitted |
| [`run_summary.json`](run_summary.json) | Selected non-identifying settings, model metadata, software versions, exclusions and limitations |

The numerical CSVs preserve the values of the corresponding completed-run aggregate files (line endings normalized to LF); `label_statistics.csv` omits source-level rows. The summary JSON contains a selected subset of the run manifest. The model checkpoint restoration and validation are documented there. The 16 point-level t-SNE plots, full source statistics and per-message artifacts remain in the private export. No independent annotation review or unseen benchmark performance is implied by this publication.
