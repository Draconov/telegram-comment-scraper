# UA-OFF-500 Dataset Card

## Summary
`UA-OFF-500` is a 500-text Ukrainian Telegram offensive-language research subset constructed from the contextual reference sample produced by the Telegram comment scraper project.

The design is inspired by FARAD-500: a fixed-size set of offensive texts annotated across six explicit taxonomy levels.

## Construction
- Contextually evaluated validation rows: 996 binary rows (4 uncertain excluded in the detector evaluation)
- Offensive rows available: 549
- UA-OFF-500 rows selected: 500
- Selection seed: 20260901
- Telegram sources represented: 33 pseudonymous source codes
- Posts: 25
- Comments: 475
- Lexicon-v1 detected offensive rows in the 500: 347
- Lexicon-v1 missed offensive rows in the 500: 153

Selection was stratified by original usage type, original offensive aspect, message type, and lexicon-v1 TP/FN status. All sources represented in the 549-item offensive pool remain represented.

## Taxonomy columns
- `level_1_offensiveness`
- `level_2_target`
- `level_3_target_presence`
- `level_4_vulgarity`
- `level_5_offense_type`
- `level_6_aspects`

Original validation labels are retained for traceability. The six taxonomy fields are derived using documented mapping rules; the archived reference-label provenance requires verification. This is a development resource, not an independently verified gold standard. It is not the mixed 980-message classification dataset.

## Privacy
The research CSV pseudonymizes channel/source names and removes direct Telegram URLs. A separate private provenance map is stored under `private/` and should not be committed to a public repository.

Message text can itself be searchable and potentially re-identifiable. Therefore the GitHub-ready package generated alongside this research package contains metadata rather than the full 500 real texts.

The public metadata includes record identifiers, text hashes, lengths and matched terms. It is text-free, not necessarily anonymous; assess linkage risk before redistribution. See [data access](../../docs/data-access.md).
