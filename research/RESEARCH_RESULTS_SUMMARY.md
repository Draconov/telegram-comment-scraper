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
