# Ukrainian Offensive-Language Annotation Taxonomy

Version 1.0

This taxonomy is adapted from the FARAD/reFARAD multi-level annotation idea and normalized for Ukrainian Telegram comments collected by this project.

```mermaid
flowchart TD
    A[Telegram comment] --> B{Level 1: offensive}
    B -->|0| N[Non-offensive\nall downstream labels neutral]
    B -->|1| C[Offensive]

    C --> T[Level 2: target]
    T --> T1[individual]
    T --> T2[group]
    T --> T3[individual_wrt_group]
    T --> T4[none]

    C --> P[Level 3: target_presence]
    P --> P1[0 absent]
    P --> P2[1 present]

    C --> V[Level 4: vulgar]
    V --> V0[0 non-vulgar]
    V --> V1[1 vulgar]

    C --> L5[Level 5]
    L5 --> OT[offense_type]
    OT --> O0[none]
    OT --> O1[insult]
    OT --> O2[hate_speech]
    L5 --> D[discredit 0/1]
    L5 --> H[threat 0/1]

    C --> L6[Level 6: multi-label aspects]
    L6 --> R[racism]
    L6 --> X[xenophobia]
    L6 --> HO[homophobia]
    L6 --> S[sexism]
    L6 --> RH[religious_hate]
    L6 --> AG[ageism]
    L6 --> AB[ableism]
    L6 --> CL[classism]
    L6 --> ID[ideologism]
    L6 --> O[other]
```

## Canonical values

| Field | Allowed values | Meaning |
|---|---|---|
| `offensive` | `0`, `1` | Whether the complete comment functions as offensive language. |
| `target` | `individual`, `group`, `individual_wrt_group`, `none` | Target of the offense. |
| `target_presence` | `0`, `1` | Whether an offended target is directly present/addressed in the conversation. |
| `vulgar` | `0`, `1` | Whether the offensive expression uses vulgar/obscene wording. |
| `offense_type` | `none`, `insult`, `hate_speech` | Generic insult vs identity/group-stereotype-based offense. `none` is valid for pure threats/discredit. |
| `discredit` | `0`, `1` | Abusive portrayal as lying, cheating, immoral, corrupt, unfair, or incompetent. |
| `threat` | `0`, `1` | Active direct threat or direct call for concrete harm. |
| Level 6 aspects | `0`, `1` | Multi-label offensive basis/aspect. |

## Level 6 aspects

- `racism` — race or ethnicity.
- `xenophobia` — nationality, foreign origin, citizenship, migrants/outsiders.
- `homophobia` — homosexuality or LGB identity/perception.
- `sexism` — sex or gender.
- `religious_hate` — religion, faith, denomination, religious identity.
- `ageism` — age-based degradation/discrimination.
- `ableism` — disability/impairment-based degradation.
- `classism` — socioeconomic class or status.
- `ideologism` — political ideology/worldview/ideological affiliation.
- `other` — offensive basis not represented above; exclusive with all named aspects.

## Important hierarchy rules

- A lexicon match is metadata, not a label.
- `offensive = 0` forces all downstream annotation labels to their neutral values.
- `target = none` forces `target_presence = 0`.
- Named Level 6 aspects normally imply `offense_type = hate_speech`.
- Every `offensive = 1` row must have at least one Level 6 aspect; use `other = 1` when no named aspect applies.
- `other = 1` cannot co-occur with any other Level 6 aspect.
- `discredit` and `threat` are independent and can co-occur with `insult` or `hate_speech`.
- A pure threat can have `offense_type = none`.

See `annotation_guidelines.md` for operational definitions and edge cases.
