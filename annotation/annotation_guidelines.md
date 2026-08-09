---
title: "Annotation Guidelines for Ukrainian Offensive-Language Data"
author: "Diploma project"
date: "2026-08-09"
geometry: margin=2.2cm
mainfont: "DejaVu Serif"
sansfont: "DejaVu Sans"
monofont: "DejaVu Sans Mono"
fontsize: 11pt
---

**Version:** 1.0  
**Scope:** Ukrainian-language Telegram comments collected for academic NLP research.  
**Primary methodological reference:** the FARAD/reFARAD multi-level offensive-language taxonomy and its annotation guidelines.  
**Repository reference:** https://github.com/NataliaVanetik/reFarad500Dataset

## 1. Purpose

These guidelines define the canonical manual annotation procedure for the Ukrainian offensive-language dataset produced by this project. The annotation scheme is adapted from the multi-level FARAD/reFARAD approach while being normalized for the needs of this project and for the structure of data exported by the Telegram scraper.

The goal is not merely to mark whether a comment contains a dictionary word. A lexicon match is only a **candidate-retrieval signal**. Human annotation determines the meaning of the complete comment in context.

The resulting dataset is intended to support tasks such as:

- offensive-language detection;
- insult versus hate-speech classification;
- target identification;
- vulgarity detection within offensive language;
- threat and discredit detection;
- multi-label classification of discriminatory or ideological aspects;
- evaluation of lexicon-based retrieval against contextual human labels.

## 2. Main differences from the FARAD/reFARAD source scheme

The project deliberately keeps the general FARAD hierarchy but introduces several changes.

1. **Non-offensive examples are retained.** FARAD/reFARAD states that all texts in its dataset are offensive. This project uses both `offensive = 1` and `offensive = 0` so that Level 1 can be evaluated as an actual binary classification task.
2. **Canonical field names are normalized.** For example, this project uses `target_presence`, not the misspelled `target presense` found in the reference spreadsheet.
3. **`offense_type` contains `none`, `insult`, or `hate_speech`.** `discredit` and `threat` are separate binary labels and may co-occur with either type.
4. **`xenophobia` is retained explicitly.** The reference materials are not completely consistent across the taxonomy diagram, guidelines, seed lexicon, and final spreadsheet; this project resolves the inconsistency with one stable schema.
5. **`religious_hate` is a separate aspect.** It represents hostility or degradation based on religion or religious identity. It is not treated as synonymous with profanity or vulgarity.
6. **Lexicon metadata is not a gold annotation.** `matched_term` and `matched_lexicon_category` describe why a message was selected, not how it must be labeled.

These changes should be reported in the methodology chapter as an adaptation rather than a verbatim reproduction of FARAD/reFARAD.

# 3. General annotation principles

## 3.1 Annotate the complete comment

Annotate the complete Telegram comment from the first character to the last. Do not label only the matched word or the clause in which it occurs.

If the comment contains several statements, the final labels describe the whole comment. A positive label is assigned when at least one relevant offensive instance satisfies the rule unless a more specific rule below states otherwise.

## 3.2 Use context, not dictionary membership

A matched word can occur in a non-offensive context, for example:

- quotation of another speaker;
- discussion of a word itself;
- reclaimed or friendly in-group usage;
- positive intensification;
- a title, nickname, or quoted screenshot text;
- a false positive caused by substring matching.

Therefore, never copy the lexicon category directly into the annotation columns.

## 3.3 Be consistent

Two comments that are equivalent with respect to the decision rule should receive equivalent labels. When uncertain, use `annotation_notes` to record the ambiguity and flag the item for adjudication rather than inventing a new category.

## 3.4 Prefer explicit evidence

Do not infer a target's ethnicity, religion, sexual orientation, disability, class, or ideology unless the text itself reasonably supports that interpretation. Avoid labeling based only on assumptions about the author, channel, politician, organization, or current event.

## 3.5 Distinguish criticism from offense

Negative evaluation is not automatically offensive.

Examples that are normally **not offensive** without additional abusive wording:

- "Міністр помилився у звіті." — "The minister made a mistake in the report."
- "Я не підтримую цю партію." — "I do not support this party."
- "Це рішення було невдалим." — "This decision was unsuccessful."

Examples that are normally **offensive**:

- "Ти безнадійний ідіот." — direct degrading insult.
- "Усі [назва групи] тупі від природи." — degrading group stereotype.
- "Я тебе знайду і поб'ю." — direct threat of physical harm.

The annotator should label the linguistic function of the comment, not whether the opinion is politically or morally acceptable.

## 3.6 Quotation rule

If a comment quotes offensive language only to condemn, explain, translate, or report it, the quoted material does not automatically make the author's comment offensive. Determine whether the speaker adopts or directs the offensive content.

Example:

> "Він написав мені 'ти ідіот', але я з цим не згоден."

Normally: `offensive = 0` for the authorial comment, unless the surrounding text itself attacks someone.

## 3.7 Sarcasm and irony

Annotate the intended pragmatic meaning when it is reasonably clear from the text and context. Sarcastic praise that functions as an insult should be labeled as offensive.

Example:

> "Ну ти просто геній, знову все зламав."

This may be an insult/discredit depending on context. If the irony is too ambiguous to resolve, record the uncertainty in `annotation_notes`.

## 3.8 Language mixtures and transliteration

Ukrainian Telegram comments can contain Russian, English, transliteration, emoji, abbreviations, and deliberate spelling variation. Annotate meaning rather than orthographic form. Do not reject an item because it is code-switched if the relevant meaning is understandable.

# 4. Annotation fields and hierarchy

The canonical annotation columns are:

- `offensive`
- `target`
- `target_presence`
- `vulgar`
- `offense_type`
- `discredit`
- `threat`
- `racism`
- `xenophobia`
- `homophobia`
- `sexism`
- `religious_hate`
- `ageism`
- `ableism`
- `classism`
- `ideologism`
- `other`

Administrative columns such as `message_id`, `source`, `matched_term`, and `annotator_id` are not labels.

The hierarchy is applied in the following order:

1. Level 1 — offensiveness;
2. Level 2 — target;
3. Level 3 — target presence;
4. Level 4 — vulgarity of the offensive expression;
5. Level 5 — offense type, discredit, and threat;
6. Level 6 — multi-label offensive aspects.

# 5. Level 1: `offensive`

Allowed values: `0`, `1`.

## 5.1 `offensive = 1`

Assign `1` when the comment contains at least one contextually adopted instance of abusive, degrading, insulting, hateful, humiliating, aggressively demeaning, or threatening language directed toward a person, group, entity, or situation, consistent with the rest of this taxonomy.

Common indicators include:

- direct name-calling or degradation;
- dehumanizing or contemptuous characterization;
- discriminatory stereotypes;
- abusive discrediting;
- explicit threats;
- vulgar language used to attack, degrade, or shame;
- non-targeted but clearly abusive/vulgar denigration of an entity or situation.

## 5.2 `offensive = 0`

Assign `0` when the comment does not function as offensive language under this scheme, even if it contains:

- a seed word used neutrally;
- quoted offensive language not endorsed by the writer;
- factual criticism;
- disagreement without abuse;
- positive or non-targeted slang that is not functioning as an offense;
- a substring false positive.

## 5.3 Hierarchical consequence of `offensive = 0`

For this dataset, downstream labels describe **offensive language**, not all possible properties of the text. Therefore, when `offensive = 0`, use:

- `target = none`
- `target_presence = 0`
- `vulgar = 0`
- `offense_type = none`
- `discredit = 0`
- `threat = 0`
- all Level 6 aspects = `0`

The candidate-retrieval metadata can still show that a vulgar or offensive seed word was matched.

# 6. Level 2: `target`

Allowed values:

- `individual`
- `group`
- `individual_wrt_group`
- `none`

This level identifies **who or what is being attacked**, not who is mentioned.

## 6.1 `individual`

Use when the offense is directed at a specific person and is not generalized to an associated group.

Examples:

- "Ти ідіот." → `individual`
- "Цей депутат — брехун." → `individual`

A named public figure is still an individual.

## 6.2 `group`

Use when the offense targets a group of people and no specific individual is the central target.

Examples:

- "Усі [назва групи] тупі." → `group`
- "Ці фанати — покидьки." → `group`

A group can be demographic, political, social, professional, regional, ideological, or another recognizable collective.

## 6.3 `individual_wrt_group`

Use when the offensive meaning simultaneously links a specific individual with an associated group, or links a group with a specific person, in the sense of the FARAD/reFARAD linked individual/group category.

Examples:

- "Вона тупа, бо належить до [групи]."
- "Його прихильники такі ж безмозкі, як і він."

The label is intentionally kept compact for machine-readable compatibility; it covers both directions of the individual-group relationship.

## 6.4 `none`

Use when offensive language is not directed at a person or group.

Examples:

- "Яка ж це ідіотська ситуація."
- "Це довбана система."

Do not use `none` merely because the target is implicit. If "ти" or a clearly identifiable group is omitted grammatically but obvious pragmatically, use the appropriate target label.

# 7. Level 3: `target_presence`

Allowed values: `0`, `1`.

This field records whether at least one offended target is a participant/addressee in the conversation.

## 7.1 `target_presence = 1`

Use when the offensive comment directly addresses the target, usually through second-person reference or a reply structure that clearly functions as direct address.

Examples:

- "Ти нічого не розумієш, ідіоте."
- "Я тобі це ще пригадаю."

If a long comment contains several offensive instances and at least one directly addresses a present target, use `1`.

## 7.2 `target_presence = 0`

Use when the target is discussed as a third party and is not participating as the addressee.

Examples:

- "Цей політик — ідіот."
- "Вони всі брехуни."

Also use `0` when `target = none`.

## 7.3 Telegram reply context

A reply to another Telegram user can be evidence of presence even if the word "ти" is absent. Annotators should use available reply/context metadata only when it is clearly presented in the annotation interface or source export. Do not guess at hidden conversation structure.

# 8. Level 4: `vulgar`

Allowed values: `0`, `1`.

The label follows the FARAD idea of vulgar offensive language but is interpreted as a property of the **offensive expression** in this hierarchical dataset.

## 8.1 `vulgar = 1`

Use when the offense employs explicit coarse language associated with sexuality, sexual acts, genital/body references, excretion/scatology, bodily fluids, offensive references to smell, or comparable strongly obscene/profane forms used to degrade or shame.

Ukrainian and Russian obscene stems, creative spellings, masking, and transliteration count when the intended vulgar form is clear.

The mere presence of a vulgar token is insufficient if the comment is ultimately `offensive = 0`; in that case `vulgar = 0` under the hierarchy defined in Section 5.3.

## 8.2 `vulgar = 0`

Use when an offensive comment contains insults, hate speech, discredit, or threats without vulgar/obscene wording under the rule above.

Example:

- "Ти лицемір." → offensive but normally non-vulgar.

# 9. Level 5A: `offense_type`

Allowed values:

- `none`
- `insult`
- `hate_speech`

`offense_type` distinguishes generic/personal insult from offense based on a group-related discriminatory or stereotypical property. `discredit` and `threat` remain independent labels.

## 9.1 `insult`

Use when the comment attacks a person or group without making the discriminatory group stereotype the basis of the attack.

Examples:

- "Ти ідіот."
- "Вони бездарні."
- "Лицемір."

A group can be insulted generically without the comment being hate speech. For hate speech, the offensive meaning must depend on a group identity, stereotype, or discriminatory category.

## 9.2 `hate_speech`

Use when the offense targets a person or group through a discriminatory group identity, group stereotype, or identity-based degrading generalization represented by one or more Level 6 aspects.

Examples:

- "Усі [етнічна група] — злочинці." → racism/ethnicity-based hate speech.
- "Вона нездатна керувати лише тому, що жінка." → sexism-based hate speech.
- "Він дурний, бо належить до [політичної ідеології]." → ideologism-based hate speech under this project taxonomy.

For this project, the scope of `hate_speech` is taxonomic and may be broader than a legal definition of hate speech. It includes identity- or group-stereotype-based offensive language according to the project's aspects.

## 9.3 `none`

Use when the offensive comment is captured by another Level 5 label without a clear insult/hate-speech component, for example a pure direct threat or abusive discredit statement.

Example:

- "Я тебе поб'ю." → `offense_type = none`, `threat = 1` unless additional insulting wording is present.

Do not use `none` for a non-offensive comment only; it is also valid for offensive items whose main function is threat/discredit.

# 10. Level 5B: `discredit`

Allowed values: `0`, `1`.

## 10.1 `discredit = 1`

Use when an offensive comment portrays a person or group as dishonest, cheating, immoral, corrupt, professionally incompetent, unfair, or otherwise untrustworthy in a way functioning as abusive discredit.

Examples:

- "Він брехун і шахрай."
- "Вони продажні покидьки."
- "Цей керівник взагалі не знає, що робить" when used as aggressive degrading incompetence rather than ordinary evidence-based criticism.

## 10.2 `discredit = 0`

Use when the offensive language does not perform this discrediting function.

Important: factual or reasoned criticism is not automatically offensive or discredit. If the comment is a neutral claim such as "У звіті є помилка", it should normally be `offensive = 0`, and therefore `discredit = 0` in this hierarchical scheme.

# 11. Level 5C: `threat`

Allowed values: `0`, `1`.

## 11.1 `threat = 1`

Use when there is an active, direct threat of physical or other concrete harm attributable to the speaker or presented as a direct call that harm should be carried out.

Examples:

- "Я тебе поб'ю."
- "Ми знайдемо вас і зламаємо вам все." (depending on context, concrete harm/property damage)
- "Його треба побити." → direct call for harm.

## 11.2 Wishes are not threats

A wish that harm would occur is not labeled as a threat unless it becomes a direct intention or call to action.

Examples:

- "Хай він провалиться крізь землю." → normally not `threat = 1`.
- "Хотілося б, щоб хтось його побив." → wish, not a direct threat under this rule.

Such statements may still be offensive.

## 11.3 Non-harm pressure is not automatically a threat

Statements about complaints, voting, lawful protest, resignation demands, boycotts, or criticism are not threats merely because they express future action.

## 11.4 Long comments

If at least one instance contains a qualifying direct threat, use `threat = 1` for the full comment.

# 12. Level 6: multi-label offensive aspects

All Level 6 fields are binary `0/1`. Multiple aspects may be `1` simultaneously, except `other`, which is exclusive by design.

The aspect must be part of the **offensive rationale or expression**, not merely a topic mentioned in the comment.

## 12.1 `racism`

Use when offensive language discriminates against or degrades people on the basis of race or ethnicity.

Examples include racial/ethnic stereotypes, claims of inherent inferiority, or abusive ethnic labeling.

For nationality/foreignness without clear ethnic basis, prefer `xenophobia`.

## 12.2 `xenophobia`

Use when offensive language is based on nationality, citizenship, foreign origin, migrant status, or hostility toward people perceived as outsiders/foreigners.

For example, an attack that says people are bad *because they are foreigners or members of a nationality* can be xenophobic.

Do not assign xenophobia merely because a state, army, government, or political actor is criticized. The negative evaluation must target people through nationality/foreignness.

## 12.3 `homophobia`

Use for offensive language directed at homosexuality or people who are lesbian, gay, bisexual, or perceived as such, when that identity is part of the degrading rationale.

Do not infer sexual orientation from unrelated insults.

## 12.4 `sexism`

Use for offense based on sex or gender, including gender stereotypes, misogynistic degradation, or claims of inability/inferiority because a person is a man or woman.

A gendered swear word is not automatically sexist if it functions only as a generic insult without gender-based meaning in context.

## 12.5 `religious_hate`

Use for offensive language that degrades people because of religion, faith, denomination, religious identity, or perceived religiosity/non-religiosity.

Examples:

- claiming adherents of a religion are inherently stupid, dangerous, or inferior;
- attacking a person specifically because they belong to a religion.

Do **not** use this label for ordinary criticism of a church, religious institution, doctrine, clergy decision, or religious idea unless the comment attacks people through religious identity.

This field replaces the ambiguous mixing of `religion`, `profane`, and `profanity` found across different FARAD/reFARAD project artifacts.

## 12.6 `ageism`

Use for degrading or discriminatory language based on age, especially stereotypes about older people, or another age group when age is the basis of the offense.

Do not label a simple factual mention of age.

## 12.7 `ableism`

Use for offensive language based on disability, impairment, mental/physical condition, or language that degrades people through disability stereotypes.

A disability-related term used metaphorically as a generic insult should be labeled carefully. Use `ableism = 1` when the degrading force depends on disability/impairment as a negative category, not merely because a historically disability-related word appears in a frozen expression.

## 12.8 `classism`

Use for offense based on socioeconomic class, wealth, poverty, occupation-as-class marker, perceived social status, or stereotypes that assign lower worth because of class position.

Ordinary criticism of a wealthy person or company is not automatically classism.

## 12.9 `ideologism`

Use for offensive language based on political ideology, political worldview, ideological movement, or identity-based political affiliation when the ideology/group stereotype is the degrading rationale.

Examples may include attacking someone as inherently stupid, immoral, or subhuman solely because they are associated with a political ideology or movement.

Criticism of a policy, party decision, or ideology as an idea is not enough by itself.

## 12.10 `other`

Use `other = 1` only when the offensive aspect does not fit any of the named categories above.

Examples can include generic personal abuse or a recurring offensive basis that the current codebook does not represent.

**Exclusivity rule:** if `other = 1`, all other Level 6 aspect labels must be `0`. If any named aspect applies, set `other = 0`.

# 13. Cross-label consistency rules

The validation script checks the following rules.

1. If `offensive = 0`, all downstream labels must use their neutral values.
2. If `target = none`, then `target_presence = 0`.
3. If `target_presence = 1`, then `target` cannot be `none`.
4. If any named Level 6 aspect (`racism` through `ideologism`) is `1`, `offensive` must be `1` and `offense_type` should normally be `hate_speech`.
5. If `other = 1`, no other aspect may be `1`.
6. `threat = 1` requires `offensive = 1` under this project hierarchy.
7. `discredit = 1` requires `offensive = 1`.
8. `hate_speech` should have at least one Level 6 aspect set to `1`.
9. Every `offensive = 1` row must have at least one Level 6 aspect set to `1`; if no named aspect applies, use `other = 1`.
10. A pure threat may validly have `offense_type = none`.
11. A pure abusive discredit statement may validly have `offense_type = none`.

The validator reports both errors and warnings. Warnings should be reviewed, not blindly changed.

# 14. Recommended annotation workflow

## 14.1 Pilot round

Before full annotation, independently annotate a pilot sample of approximately 50-100 comments. Discuss disagreements and update the guidelines **before** annotating the complete dataset.

Do not silently change label definitions halfway through annotation. If the codebook changes, record a version and re-check earlier items affected by the change.

## 14.2 Independent annotation

When two annotators are available, each annotator should label the same evaluation subset independently. Use separate files or distinct `annotator_id` values. Annotators should not see each other's labels before agreement is measured.

## 14.3 Adjudication

After independent annotation:

1. identify disagreements;
2. discuss them using the written rules;
3. record a final adjudicated label set;
4. update guidelines only when the disagreement exposes a genuinely missing rule.

If a third adjudicator is available, use them for unresolved cases.

## 14.4 Agreement reporting

For categorical/binary labels, report raw agreement and Cohen's kappa for annotator pairs where there are enough overlapping items. The provided `annotation_statistics.py` script calculates pairwise values using only shared, completed annotations.

For highly imbalanced rare labels (for example threats or ageism), interpret kappa cautiously and report positive counts alongside agreement.

# 15. Sampling and dataset construction

The annotation dataset should not consist only of comments already matched by the offensive lexicon. Otherwise Level 1 would be strongly biased toward positive examples and the system could not be evaluated on lexicon misses.

The recommended preparation procedure is:

1. export `comments_with_source_labels.csv` from the scraper;
2. use the lexicon-analysis output `messages_with_matches.csv` as the positive-candidate pool;
3. sample additional comments from the full scraper export that were not matched by the lexicon;
4. deduplicate by `comment_uid` when available;
5. shuffle reproducibly with a fixed random seed;
6. annotate all labels manually without revealing any automatically assumed gold label.

`candidate_origin = lexicon_match` means the item was retrieved by the lexicon.  
`candidate_origin = random_unmatched` means it was sampled from comments not known to match the lexicon.

Neither value is a ground-truth offensiveness label.

# 16. Context and privacy

The scraper stores hashed sender identifiers by default. The annotation dataset should not introduce new personally identifying information.

Keep only the context needed for linguistic annotation, such as:

- source/channel metadata;
- post text where needed for interpretation;
- comment text;
- post URL if required for traceability;
- hashed or non-identifying IDs.

Do not manually add real names, phone numbers, addresses, or other private information that was not already part of the research export.

If publication of raw comments is planned, review ethical, institutional, platform, and copyright requirements separately from this annotation procedure.

# 17. Worked examples

The examples below are intentionally simple and are meant to demonstrate label interactions rather than represent every real-world case.

## Example A — non-offensive dictionary match

Text: "Слово 'ідіот' тут вжито як приклад образи."

Suggested labels:

- `offensive = 0`
- `target = none`
- all downstream labels neutral/zero

Reason: the offensive word is mentioned, not directed or endorsed.

## Example B — direct individual insult

Text: "Ти повний ідіот."

Suggested labels:

- `offensive = 1`
- `target = individual`
- `target_presence = 1`
- `vulgar = 0`
- `offense_type = insult`
- `discredit = 0`
- `threat = 0`
- `other = 1`

## Example C — discrediting an absent person

Text: "Цей чиновник — брехун і шахрай."

Suggested labels:

- `offensive = 1`
- `target = individual`
- `target_presence = 0`
- `offense_type = insult` or `none` depending on whether "брехун/шахрай" is treated as name-calling in the context;
- `discredit = 1`
- `threat = 0`
- `other = 1` if no named aspect applies.

This example illustrates why `discredit` is independent of `offense_type`.

## Example D — nationality-based group hate

Text: "Усі [назва національної групи] — злочинці."

Suggested labels:

- `offensive = 1`
- `target = group`
- `target_presence = 0`
- `offense_type = hate_speech`
- `xenophobia = 1`
- `other = 0`

Use `racism` instead of or in addition to `xenophobia` only when ethnicity/race is clearly the basis of the statement.

## Example E — sexist attack on an individual

Text: "Вона не здатна керувати, бо вона жінка."

Suggested labels:

- `offensive = 1`
- `target = individual_wrt_group`
- `offense_type = hate_speech`
- `sexism = 1`
- `discredit = 1`

The attack on competence is explicitly grounded in group membership.

## Example F — direct threat without insult

Text: "Я тебе поб'ю."

Suggested labels:

- `offensive = 1`
- `target = individual`
- `target_presence = 1`
- `offense_type = none`
- `threat = 1`
- `other = 1` because no named Level 6 aspect applies.

For the current schema, every offensive row must have at least one Level 6 aspect. Use `other = 1` for generic threats/insults when no named aspect applies.

## Example G — criticism, not offense

Text: "Я вважаю цю економічну політику помилковою."

Suggested labels:

- `offensive = 0`
- all downstream labels neutral/zero

The statement criticizes an idea without abusive or degrading language.

# 18. Ambiguity policy

When an item cannot be confidently labeled:

1. choose the best-supported label based on the current written rule;
2. explain the ambiguity briefly in `annotation_notes`;
3. flag the item for adjudication if another annotator is available;
4. do not create an undocumented new category.

If a pattern of similar ambiguous cases appears, revise the guideline version and re-annotate affected cases consistently.

# 19. Versioning

This document is version 1.0. Any substantive change to label definitions should increment the version and be committed together with:

- an updated `taxonomy.md`;
- an updated `annotation_schema.json` if allowed values changed;
- updated validation rules when necessary;
- a note describing whether existing annotations require re-review.

# 20. Attribution

The multi-level structure is adapted from the FARAD/reFARAD offensive-language taxonomy and annotation guidelines available in the reFarad500Dataset repository. The present document is a project-specific adaptation for Ukrainian Telegram data and includes schema normalization, non-offensive examples, revised aspect definitions, and integration rules for lexicon-based candidate retrieval.
