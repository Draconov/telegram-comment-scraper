# Repository maintenance

The layout keeps the original executable paths stable. Collection code stays under `src/`, offline workflows under `analysis/`, annotation utilities under `scripts/`, and research artifacts under `research/`. The original detailed scraper README is now `docs/collection.md`; the root README describes the complete research project.

The old add-on installation files (`INTEGRATION.md`, `PACKAGE_CONTENTS.md`, `SHA256SUMS.txt`) referred to an earlier standalone annotation package. They are superseded by the current documentation. The old lexical-only `analysis/classification/run.log` is also superseded; preserve original research logs in a restricted archive, not in the public source tree. The uploaded repository snapshot remains the historical backup.

## Reproducible versions

- Preserve the original collection export, dictionary snapshot, validation labels and prediction key.
- Use a new output directory for each run and retain the run manifest with private results.
- The completed classification run recorded spaCy 3.8.21, scikit-learn 1.10.0 and XGBoost 3.5.0. These are observed versions, not a fully pinned environment lock. Other dependency versions were not recorded in that manifest.
- Record the current Git commit, exact dependency versions (`python -m pip freeze` saved privately), model revisions and any label changes for future runs.
- The existing classification algorithm and checkpoints have not been changed by this documentation cleanup.

## Upgrade an existing local checkout

Back up or commit your local tracked edits before applying a patch. Check the patch with `git apply --check` from the repository root, then use `git apply` if it succeeds. Inspect the changes before committing. Do not replace or delete local `.env`, `sources.csv`, `exports/`, `data/`, virtual environments or Telegram sessions. This update does not change your live GitHub repository.
