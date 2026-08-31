# Lexicon v1 Evaluation

Initial lexicon size: 162 entries.

## Stratified-sample population estimates
- Precision: **0.9648**
- Recall: **0.1488**
- Specificity: **0.9972**
- Accuracy: **0.7111**
- F1: **0.2578**

Interpretation: lexicon v1 is highly precise when it fires, but its low estimated recall shows that many contextually offensive messages do not contain one of the 162 exact whole-term entries.

## Development rule
The false-positive and false-negative files in this directory are retained as the development evidence for lexicon v2. Lexicon v2 must be evaluated on an unseen sample; performance on the same 1,000-message validation sample must not be reported as an independent v2 test.

## Inter-annotator field
The `validation_metrics.json` file contains an agreement value from two AI-generated human-style passes. It must not be reported as agreement between independent human annotators.
