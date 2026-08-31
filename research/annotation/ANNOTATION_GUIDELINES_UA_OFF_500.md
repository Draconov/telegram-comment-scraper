# UA-OFF-500 Annotation Guidelines

## Unit of annotation
Annotate the message in `text`. For comments, `parent_post_text` may be read only as context.

## General rule
Do not infer offensiveness from a dictionary match alone. Judge the communicative use in context.

## Level 1
Choose `offensive` only when the message itself functions as abuse, hostility, harmful wish/threat, degrading profanity, group hate, dehumanization, or comparable offensive discourse. Quoted/reported offensive vocabulary is not automatically offensive.

## Level 2
- `individual`: one person is the target.
- `group`: a collective is the target.
- `individual_related_to_group`: one person is attacked using a group identity, stereotype, or group slur.
- `other`: institution, event/object, self, diffuse/unclear target, or no interpersonal/group target.

## Level 3
- `present`: target is directly addressed/participating as addressee.
- `absent`: target is discussed in third person or is a non-participating group/institution/event.

## Level 4
- `vulgar`: contains obscene/vulgar words, curses, sexual/scatological profanity, or clearly vulgar derivatives.
- `non_vulgar`: offensive without such vocabulary.

## Level 5
Use one primary offense type:
- `insult`: direct belittling/ridicule/general abuse.
- `hate_speech`: group-based hostility, protected-characteristic slur, or group generalization.
- `discrediting`: attacks reputation/integrity/competence/reliability.
- `threat`: threatens, advocates, wishes, celebrates, or approves harm/destruction.

When both insult and threat occur, use `threat`. When a group slur/generalization is central, use `hate_speech`.

## Level 6
Multiple labels are allowed, separated by semicolons:
`racism_ethnicity`, `xenophobia_nationality`, `homophobia`, `sexism`, `religious_offense`, `ageism`, `ableism`, `classism`, `ideologism`, `dehumanization`, `other`.

Use `other` when no listed aspect captures the offense (for example generic profanity or non-identity personal insult).

## Difficult cases
- Quotation/reporting: annotate the author's stance, not merely quoted vocabulary.
- War reporting: descriptions of harm are not automatically threats; approval/celebration/wishes of harm can be.
- National labels: neutral nationality terms are not hate speech. Derogatory labels/generalizations may be `xenophobia_nationality`.
- Profanity: vulgarity (Level 4) and offense type (Level 5) are separate.
- Ambiguous identity slurs: use `individual_related_to_group` only when a group identity/slur is part of the attack on the individual.
