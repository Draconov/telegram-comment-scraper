# Ukrainian Simplified Taxonomy of Explicit Offensive Language

Version: 1.0-development

This taxonomy adapts the six explicit levels described by Liebeskind et al. (2025) for Arabic offensive language to the Ukrainian Telegram research setting.

Reference article:
https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0319900

Reference FARAD-500 repository:
https://github.com/NataliaVanetik/reFarad500Dataset

## Level 1 — Offensiveness

- `offensive`
- `non_offensive`

`UA-OFF-500` contains only texts previously judged `offensive` in contextual validation.

## Level 2 — Target of the offense

- `individual`
- `group`
- `individual_related_to_group`
- `other`

`individual_related_to_group` is used when an individual is attacked through a group-associated slur or stereotype, for example a homophobic or sexist slur aimed at one person.

## Level 3 — Target presence

- `present`
- `absent`

`present` is used when the target is directly addressed or clearly participates as the addressee. `absent` is used for third-person discussion, groups not participating in the exchange, institutions, events, or other non-addressed targets.

## Level 4 — Vulgarity

- `vulgar`
- `non_vulgar`

Vulgarity is kept separate from offensiveness. A text can be offensive without vulgar words, and vulgar wording can occur without a protected-group aspect.

## Level 5 — Offense type / strength

- `insult`
- `hate_speech`
- `discrediting`
- `threat`

Definitions follow the reference taxonomy:
- **insult**: belittling, ridicule, contempt, or direct verbal abuse not primarily based on group generalization;
- **hate_speech**: group-based or protected-characteristic hostility/generalization;
- **discrediting**: attacks on reputation, integrity, competence, honesty, or reliability;
- **threat**: intended, advocated, wished, or approving harm/damage to a target.

## Level 6 — Explicit offensive aspects

A text may have more than one aspect. Ukrainian adaptation:

- `racism_ethnicity`
- `xenophobia_nationality`
- `homophobia`
- `sexism`
- `religious_offense`
- `ageism`
- `ableism`
- `classism`
- `ideologism`
- `dehumanization`
- `other`

`dehumanization` is retained as a separate Ukrainian-data aspect because animalization and reduction of people to objects/creatures are recurrent in the collected Telegram material.

## Scope

The current dataset addresses explicit offensive language only. Implicit offensive language is not given a separate Level 7 annotation in version 1.0, matching the reference article's decision to focus its experiments on explicit Levels 1–6.

## Mapping provenance

The 500 texts were drawn from 549 contextually offensive items in the validated 1,000-message sample. The original contextual labels (`usage_type`, `target_type`, and `primary_aspect_gold`) were preserved in the dataset. Six-level labels were added using documented deterministic mapping rules and lexical/contextual cues.

These six-level labels should therefore be described as **derived research annotations**. They are not a substitute for a new independent two-human re-annotation of all 500 texts.
