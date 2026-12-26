# Research resources and evaluation

The historical Ukrainian case study is documented in the existing files below. New datasets and language profiles can be published independently under `case_studies/<language>/<run-id>/` using the same aggregate validation workflow. Do not replace the Ukrainian thesis results with another language’s results.

| Resource | Description |
|---|---|
| [Results summary](RESEARCH_RESULTS_SUMMARY.md) | Lexical baseline and comparative classification results |
| [UA-OFF-500 dataset card](dataset/DATASET_CARD.md) | 500 offensive texts, construction and limitations |
| [Taxonomy](taxonomy/ukrainian_offensive_taxonomy.md) | Six descriptive dimensions |
| [Annotation guidelines](annotation/ANNOTATION_GUIDELINES_UA_OFF_500.md) | Fine-grained annotation specification |
| [Lexicons](lexicons/README.md) | Frozen v1 and development v2 resources |
| [Lexicon v1 evaluation](evaluation/lexicon_v1/README.md) | Weighted and unweighted baseline results |
| [Comparative classification](evaluation/classification/README.md) | Four representations, three tasks, two classifiers |

UA-OFF-500 and the original classification sample are related resources drawn from the same contextual validation sample; they must not be treated as independent or added together. The selected classification run is identified in its aggregate summary. The former contains only offensive texts; the latter includes offensive and non-offensive examples. The six-level taxonomy and the three-dimensional OFF/TYPE/TARGET scheme serve different analytical purposes.

The selected classification snapshot can be regenerated from a completed private run using the [publication workflow](../docs/maintenance.md#publish-a-selected-completed-classification-run).

The six-level labels and the classification hierarchy were derived from archived contextual labels. Reference-label provenance requires verification; derived fields have not been independently adjudicated. Lexicon v2 was developed from v1 errors and remains unevaluated on unseen data.

Full text, private provenance mappings and completed annotation files are not included. The existing metadata CSV is text-free but not necessarily anonymous. See the [data access guide](../docs/data-access.md).

Reference methodology: [FARAD-500 article](https://doi.org/10.1371/journal.pone.0319900) and [reference repository](https://github.com/NataliaVanetik/reFarad500Dataset).
