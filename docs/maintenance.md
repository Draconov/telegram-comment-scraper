# Repository maintenance

The layout keeps the original executable paths stable. Collection code stays under `src/`, offline workflows under `analysis/`, annotation utilities under `scripts/`, and research artifacts under `research/`. The original detailed scraper README is now `docs/collection.md`; the root README describes the complete research project.

The old add-on installation files (`INTEGRATION.md`, `PACKAGE_CONTENTS.md`, `SHA256SUMS.txt`) referred to an earlier standalone annotation package. They are superseded by the current documentation. The old lexical-only `analysis/classification/run.log` is also superseded; preserve original research logs in a restricted archive, not in the public source tree. The uploaded repository snapshot remains the historical backup.

## Reproducible versions

- Preserve the original collection export, dictionary snapshot, validation labels and prediction key.
- Use a new output directory for each run and retain the run manifest with private results.
- The completed classification run recorded spaCy 3.8.21, scikit-learn 1.10.0 and XGBoost 3.5.0. These are observed versions, not a fully pinned environment lock. Other dependency versions were not recorded in that manifest.
- Record the current Git commit, exact dependency versions (`python -m pip freeze` saved privately), model revisions and any label changes for future runs.
- The historical classification algorithm and checkpoint choices are preserved. New language profiles and labeled-CSV inputs are supported separately; the runner records the profile and script SHA-256 for new runs.

## Upgrade an existing local checkout

Back up or commit your local tracked edits before applying a patch. Check the patch with `git apply --check` from the repository root, then use `git apply` if it succeeds. Inspect the changes before committing. Do not replace or delete local `.env`, `sources.csv`, `exports/`, `data/`, virtual environments or Telegram sessions. This update does not change your live GitHub repository.

## Publish a selected completed classification run

The numerical results in `research/evaluation/classification/` and the generated
classification blocks in three READMEs are derived from one explicitly selected
private export. Never edit those blocks or CSVs by hand. The historical lexical
baseline and UA-OFF-500 snapshot are separate experiments and are not replaced by
this command.

```powershell
# Dry run: validate, show files that would change; no writes.
python research/scripts/publish_classification_run.py --run-dir "exports/classification_results_final"
# Publish locally after reviewing the selected run.
python research/scripts/publish_classification_run.py --run-dir "exports/classification_results_final" --write
# Check deterministic regeneration against the selected private run.
python research/scripts/publish_classification_run.py --run-dir "exports/classification_results_final" --check
python -m unittest discover -s research/tests -v
```

The publisher uses only the Python standard library. It rejects partial exports,
invalid label hierarchies, inconsistent splits, predictions, confusion matrices,
metrics, pair counts, grouped statistics and model metadata. It checks that all
17 expected figure files have PNG signatures. It does not retrain models or
recalculate cosine similarity from vectors; pair counts and pooled similarity
are validated for internal consistency. It regenerates an aggregate-only class
chart; it does not publish individual t-SNE points. Only selected numeric tables,
non-identifying run metadata and generated Markdown blocks are written. Private
files are not copied or modified. Publication requires `--write`; there is no
automatic Git commit or push. For future runs use `--run-id` to assign a short
public identifier if the folder name contains private information.

The source manifest's SHA-256 and the aggregate input checksums identify the
selected run. The historical run did not record the script hash or exact mBERT
revision; keep the historical checkout and the private environment record. Use Git
history to preserve previously published snapshots, and never silently change the
run used by the submitted diploma. New runs require a separate assessment of
reference-label quality. The publisher checks computational consistency, not
annotation provenance or independent scientific validity.

## Publish a new language case study

Run the same publisher with an explicitly selected completed labeled-CSV export:

```bash
python research/scripts/publish_classification_run.py --run-dir "exports/classification_en_001" --run-id en-001 --write
python research/scripts/publish_classification_run.py --run-dir "exports/classification_en_001" --run-id en-001 --check
```

The destination is `research/case_studies/en/en-001/` for this example. Only aggregate data, the profile, and generated summary/README/class chart are published. The historical Ukrainian Markdown blocks and aggregate snapshot are not changed. A generic run must use its configured trained spaCy model and both verified semantic checkpoints. Lexical-only runs remain private development outputs.
