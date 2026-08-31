# Lexicon Versioning

## v1
- 162 unique entries.
- Used for the reported detector evaluation.
- Whole-term, case-insensitive matching.
- No lemmatization.

## v2-development
- 224 total entries.
- 62 proposed additions mined conservatively from lexicon-v1 false negatives.
- This is a **development lexicon**, not an independently evaluated final lexicon.
- Proposed additions include observed Ukrainian/Russian variants, inflections, masked forms, slurs, profanity, and dehumanizing labels.

Files:
- `offensive_lexicon_v1.csv`
- `offensive_lexicon_v2_development.csv`
- `lexicon_v2_proposed_additions.csv`
