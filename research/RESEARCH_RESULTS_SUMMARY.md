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

## Comparative classification (completed run)

The separate experimental sample contains 980 eligible messages: 549 offensive and 431 non-offensive, across 50 pseudonymized sources. TYPE is defined for 549 messages (498 TIN, 51 UNT); TARGET is defined for 498 (225 IND, 157 GRP, 116 OTH). See the [classification guide](../analysis/classification/README.md) for mapping and eligibility rules.

Four representations were generated: n-grams (37,687 dimensions), TF-IDF (8,223), multilingual BERT (768) and Ukrainian RoBERTa (768). The run produced 16 t-SNE charts, 16 cosine-similarity summaries and 24 classifier results using stratified 80/20 splits (seed 42).

| Label | Best configuration by macro-F1 | Accuracy | Macro-F1 |
|---|---|---:|---:|
| OFF | mBERT + RF | 0.7908 | 0.7847 |
| TYPE | TF-IDF + XGB | 0.9091 | 0.7475 |
| TARGET | mBERT + XGB | 0.5900 | 0.5308 |

The scores are conditional on the archived reference labels and provisional mappings, not evidence of independently verified annotation or population-level performance. Complete aggregate tables and the experimental configuration are in [evaluation/classification](evaluation/classification/README.md). Private per-message outputs are retained separately.
