# Research data access and confidentiality

The repository provides source code, documentation, dictionary resources, illustrative fixtures and selected aggregate experimental results. It is not a distribution of the original Telegram corpus.

## Public repository

- Collection/analysis code, configuration examples and annotation templates.
- Frozen dictionary resources and aggregate evaluation tables.
- The existing UA-OFF-500 metadata file contains no full message text, but includes sample identifiers, text hashes, lengths and matched terms. These fields can still pose linkage risks; review them before broad redistribution. Its presence is not a claim of anonymization.

## Restricted materials

Keep original Telegram exports, raw or pseudonymized text, parent context, source mappings, annotation files, private manifests, feature matrices, vocabulary, per-record predictions and t-SNE coordinates outside Git. Do not publish full experimental directories, archives, session files, credentials, salts or student records. Original message text can be searchable even without sender names.

## Supervisor handoff

The researcher should grant restricted viewing/downloading access through a private institutional or cloud folder. Include:

1. Final diploma and Research Progress Notes.
2. `Ukrainian_Offensive_Language_Dataset_Complete_Run.xlsx` (980 experimental messages, all 1,000 records with exclusions and experimental tables).
3. `classification_results_final/` (the complete run, including figures, matrices, predictions and manifest).
4. The annotation codebooks, source-selection documentation and, if authorized, the original research inputs needed for reproduction.

Verify access from the supervisor's account. A repository link or aggregate table alone does not give access to the actual dataset. The workbook and private export are intentionally not bundled here. No claim of sharing or professor approval is made.

## Before committing

Inspect `git status --short`, `git diff --cached --stat`, and the staged paths. `.gitignore` prevents accidental staging of many local outputs, but cannot remove already-tracked files or erase Git history. If credentials or private records were ever committed, restrict access and follow a separate remediation process; rotate exposed credentials. Do not use `git add -f` for private data.
