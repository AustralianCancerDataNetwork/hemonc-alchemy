# Cards

A card answers one question about one entity in one call. Each builder takes a session and a key and returns a frozen dataclass of plain values, or `None` when the key is unknown. Cards never contain ORM rows, so `dataclasses.asdict(card)` always serialises.

```python
from hemonc_alchemy.toolkit.cards import RegimenInclude, regimen_card

card = regimen_card(session, 3199, include=[RegimenInclude.VARIANTS])
if card is None:
    ...  # unknown regimen CUI
```

## Builders and include options

Defaults stay small. Extra sections are opt-in through `include`, which takes members of the card's include enum (`ConditionInclude`, `RegimenInclude`, `VariantInclude`, `EvidenceInclude`); an unknown option raises `ValueError`.

| Builder | Key | Default contents | `include` |
| --- | --- | --- | --- |
| `condition_card` | condition CUI | name, section, biomarker-qualified subtypes, contexts with regimen counts, the KB's own SNOMED codes; parents and families with a standardiser | `MAPPINGS` |
| `regimen_card` | regimen CUI | type, components with KB role and route, linked conditions, contexts, variant count, study count; synthetic flag, component roles and modalities with a standardiser | `VARIANTS`, `OMOP` |
| `variant_card` | variant CUI, `version=None` for the current one | dosing lines, cycle facts, unresolved items, source studies, recomputed and stored counters | `THRESHOLDS`, `SCHEDULE` |
| `evidence_card` | regimen CUI and condition CUI | studies with arms, contexts, endpoints and PMIDs | `RESULTS` |
| `indication_card` | any indication row id | regulator, raw date, withdrawn marker, status, typed criteria, raw text, cited studies, other indications in the same action | none |

## What every card carries

- `release`: the package version, the newest `date_added` in the loaded KB, and, with a standardiser, the paired HemOnc vocabulary version and date.
- `sources`: for each section, the table, key column and row keys behind it. Row keys belong to one loaded release.
- `caveats`: plain sentences about anything absent, derived or inconsistent.

## Stored and computed values

Where a stored summary can drift, the card shows the recomputed value and the stored value side by side and never overwrites either. `variant_card.counters` pairs each counter; `regimen_card` has `variant_count` and `stored_variant_count`, `modalities` and `stored_modalities`. The formulas live in `hemonc_alchemy.toolkit.core.recompute`; role relationships and the modalities they imply live in `hemonc_alchemy.toolkit.core.roles`.

Sigs are shared by every version of a variant, so counters are recomputed only for the current version.

`regimen_card.study_count` is the catalogue's count: distinct study rows behind the regimen's study links, which counts substudies and conditions separately.

## Unknown values stay unknown

`NS`, blank and unparsed values come back as stored. The cycle count and stopping rule stay in the source prose (`cycle.cycle_descriptions`); nothing is filled in. Evidence values are shown as `StoredParsed(stored, parsed)`, where `parsed` is `None` unless the stored text is a single number.

Only an explicit `TRUE` marks an indication withdrawn. A date in the withdrawn field points at an earlier indication and is kept in `withdrawn_raw`.

## Indication groups

The source repeats one row per regulatory action, indication and cited study. `indication_card` groups rows that share regulator, component, date and text into an action, and rows of that action that differ only in their cited study into one indication. The group id is the smallest member row id. Grouping is derived until the source exports its own ids.

## Vocabulary sections and the standardiser

Parents, families, synthetic status, component roles, modalities and OMOP concepts come from the vocabulary. Pass a standardiser to get them:

```python
from hemonc_alchemy.integrations.omop import OmopStandardiser
from hemonc_alchemy.toolkit.cards import ConditionInclude, condition_card

card = condition_card(
    session,
    642,
    include=[ConditionInclude.MAPPINGS],
    standardiser=OmopStandardiser(omop_session),
)
```

Without one, these sections are `None` and a caveat says why. Any object that implements the `Standardiser` protocol works.

Condition mappings are returned from both authorities, each labelled with a `MappingAuthority`: `KB` (the KB's `map_snomed` codes) and `VOCABULARY` (the vocabulary's `Maps to` targets). They disagree for some conditions, and the card does not choose between them. Every `ConceptRef` names `concept_id` and `concept_code` separately, with its vocabulary and standard flag as read from the vocabulary; a code with no standard concept has `target=None`.

## Lookups behind the cards

These are also usable on their own from `hemonc_alchemy.toolkit.core`:

| Function | Returns |
| --- | --- |
| `regimen_evidence(session, regimen_cui, condition_cui=None)` | studies, this regimen's study results and references |
| `variant_thresholds(session, variant_cui, version=None)` | lab and performance thresholds, for any imported version by default |
| `search_entities(session, query, kinds=..., limit=20)` | hits across conditions, regimens, components, studies and contexts, ranked exact, normalised, then prefix |
| `variant_counters`, `stored_variant_counters(version=None)`, `regimen_summaries` | recomputed summaries; stored counters default to the current version |
| `modalities_from_roles`, `sact_modality_count` | modalities implied by role relationships |
| `indications.indication_groups(session, spec)` | action and indication groups |
