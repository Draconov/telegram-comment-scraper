# Research Results Summary

## UA-OFF-500 development dataset

- Offensive texts selected: **500**
- Contextually offensive pool available: **549**
- Sources represented: **33** pseudonymous source codes
- Comments: **475**
- Posts: **25**
- Lexicon-v1 true positives included: **347**
- Lexicon-v1 false negatives included: **153**

### Level 5 distribution

- Insult: **343**
- Hate speech: **73**
- Discrediting: **15**
- Threat: **69**

### Level 4 distribution

- Vulgar: **367**
- Non-vulgar: **133**

## Lexicon v1 evaluation

Weighted population estimates from the stratified 1,000-message validation sample:

- Precision: **0.9648**
- Recall: **0.1488**
- Specificity: **0.9972**
- Accuracy: **0.7111**
- F1: **0.2578**

Interpretation: v1 is high-precision but low-recall. It is useful as a candidate detector but does not cover most contextual offensiveness.

## Lexicon v2 development

- v1 entries: **162**
- proposed v2 additions: **62**
- v2-development total entries: **224**

The v2-development lexicon was built from v1 false-negative review. It has **not** been independently evaluated. A new unseen sample is required before reporting v2 performance.

<!-- BEGIN GENERATED: classification -->
## Comparative classification (selected completed run)

Run: `classification_results_final`. 980 eligible messages from 50 pseudonymized sources: 549 O and 431 N. TYPE: 498 TIN / 51 UNT. TARGET: 225 IND / 157 GRP / 116 OTH.

Four representations: N-grams (37,687), TF-IDF (8,223), mBERT (768), UkrBERT (768). The run produced 16 t-SNE charts, 16 cosine-similarity summaries and 24 classifier results using stratified 80/20 splits (seed 42).

| Task | Representation | Classifier | Accuracy | Macro-F1 |
|---|---|---|---:|---:|
| OFF | mBERT | Random Forest | 0.7908 | 0.7847 |
| TYPE | TF-IDF | XGBoost | 0.9091 | 0.7475 |
| TARGET | mBERT | XGBoost | 0.5900 | 0.5308 |

No reviewed CSV supplied; provenance and hierarchical labels require verification. These are development-sample results, not population estimates. See [aggregate results](evaluation/classification/README.md) and the [classification guide](../analysis/classification/README.md).
<!-- END GENERATED: classification -->
