"""Card dataclasses: plain values and str enums only, never ORM rows or SQLAlchemy objects."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date, datetime
from enum import StrEnum

from ..analytics.treatment.scheduling.diagnostics import (
    DiagnosticCategory,
    DiagnosticCode,
    DiagnosticSeverity,
)

Sources = Mapping[str, tuple["SourceRef", ...]]


@dataclass(frozen=True)
class LoadInfo:
    """The snapshot load that built the database, as its bootstrap recorded it."""

    loaded_at: datetime
    alchemy_version: str
    kb_version: str | None
    kb_change_log_date: date | None
    source_sha256: str
    source_tables: int


@dataclass(frozen=True)
class ReleaseInfo:
    """The loaded KB build and, when a standardiser is given, its paired vocabulary."""

    package_version: str
    kb_latest_date_added: date | None
    vocabulary_version: str | None = None
    vocabulary_date: date | None = None
    load: LoadInfo | None = None


@dataclass(frozen=True)
class SourceRef:
    """The rows behind a card part; keys are release-local."""

    table: str
    column: str
    keys: tuple[int | str, ...]


@dataclass(frozen=True)
class ConceptRef:
    """An OMOP concept, naming its numeric id and its vocabulary code separately."""

    vocabulary_id: str
    concept_id: int
    concept_code: str
    concept_name: str
    standard_concept: str | None = None


class ConditionInclude(StrEnum):
    """Optional ConditionCard sections."""

    MAPPINGS = "mappings"


class RegimenInclude(StrEnum):
    """Optional RegimenCard sections."""

    VARIANTS = "variants"
    OMOP = "omop"


class VariantInclude(StrEnum):
    """Optional VariantCard sections."""

    THRESHOLDS = "thresholds"
    SCHEDULE = "schedule"


class EvidenceInclude(StrEnum):
    """Optional EvidenceCard sections."""

    RESULTS = "results"


class MappingAuthority(StrEnum):
    """Who asserts a mapping."""

    KB = "hemonc_kb_conditions"
    VOCABULARY = "omop_vocabulary_maps_to"


@dataclass(frozen=True)
class ConceptMapping:
    """One mapping, labelled with the authority that asserts it."""

    authority: MappingAuthority
    source_code: str | None
    relationship: str | None
    target: ConceptRef | None


@dataclass(frozen=True)
class NamedRef:
    cui: int
    name: str | None


@dataclass(frozen=True)
class ContextCount:
    context: str
    regimen_count: int


@dataclass(frozen=True)
class BiomarkerSubtype:
    biomarker_finding: str
    study_count: int


@dataclass(frozen=True)
class ConditionCard:
    release: ReleaseInfo
    condition_cui: int
    name: str
    section: str | None
    parents: tuple[NamedRef, ...] | None
    families: tuple[NamedRef, ...] | None
    biomarker_subtypes: tuple[BiomarkerSubtype, ...]
    contexts: tuple[ContextCount, ...]
    kb_map_snomed: tuple[str, ...]
    kb_map_type_snomed: str | None
    mappings: tuple[ConceptMapping, ...] | None
    sources: Sources = field(default_factory=dict)
    caveats: tuple[str, ...] = ()


@dataclass(frozen=True)
class RegimenComponent:
    component_cui: int
    component: str
    drug: str | None
    main_class: str | None
    kb_roles: tuple[str, ...]
    routes: tuple[str, ...]
    role_relationships: tuple[str, ...] | None
    modalities: tuple[str, ...] | None


@dataclass(frozen=True)
class ConditionLink:
    condition_cui: int
    condition: str | None
    study_evidence_count: int
    regulatory_evidence_count: int


@dataclass(frozen=True)
class RegimenContext:
    condition_cui: int | None
    context: str
    result_count: int


@dataclass(frozen=True)
class VariantSummary:
    variant_cui: int
    version: int
    variant: str
    source_fullyspecified: bool | None
    sig_count: int


@dataclass(frozen=True)
class RegimenOmop:
    regimen: ConceptRef | None
    component_ingredients: tuple[tuple[int, tuple[ConceptMapping, ...]], ...]


@dataclass(frozen=True)
class RegimenCard:
    release: ReleaseInfo
    regimen_cui: int
    name: str
    regimen_type: str | None
    synthetic: bool | None
    synthetic_parents: tuple[int, ...] | None
    components: tuple[RegimenComponent, ...]
    conditions: tuple[ConditionLink, ...]
    contexts: tuple[RegimenContext, ...]
    variant_count: int
    stored_variant_count: int | None
    stored_variant_count_date: date | None
    study_count: int
    study_linked: bool
    regulatory_linked: bool
    modalities: tuple[str, ...] | None
    stored_modalities: tuple[str, ...] | None
    sact_modality_count: int | None
    stored_sact_modality_count: int | None
    variants: tuple[VariantSummary, ...] | None
    omop: RegimenOmop | None
    sources: Sources = field(default_factory=dict)
    caveats: tuple[str, ...] = ()


@dataclass(frozen=True)
class DosingLine:
    sig_id: int
    component_cui: int
    component: str
    phase: str | None
    portion: str | None
    step_number: str | None
    dose_min: str | None
    dose_max: str | None
    dose_unit: str | None
    dose_cap: float | None
    dose_cap_unit: str | None
    route: str | None
    frequency: str | None
    duration_min: str | None
    duration_max: str | None
    duration_unit: str | None
    all_days: str | None
    timing_sequence: str | None
    sequence: str | None
    notes: tuple[str, ...]
    studies: tuple[str, ...]


@dataclass(frozen=True)
class CycleLength:
    lower: str | None
    upper: str | None
    unit: str | None


@dataclass(frozen=True)
class CycleTemplateSummary:
    """Cycle facts as stored; cycle count and stopping rule stay in the source prose."""

    cycle_lengths: tuple[CycleLength, ...]
    cycle_descriptions: tuple[str, ...]
    cycle_notes: tuple[str, ...]
    phases: tuple[str, ...]


@dataclass(frozen=True)
class UnresolvedItem:
    code: DiagnosticCode
    category: DiagnosticCategory
    severity: DiagnosticSeverity
    message: str
    sig_id: int | None
    raw_token: str | None


@dataclass(frozen=True)
class StudyRef:
    study_row_id: int
    study: str
    substudy: str | None
    condition_cui: int | None


@dataclass(frozen=True)
class CounterPair:
    """A summary value as recomputed and as stored, never merged."""

    name: str
    computed: int | bool | None
    stored: int | bool | None


@dataclass(frozen=True)
class Threshold:
    threshold_id: int
    type: str | None
    subtype: str | None
    logic: str | None
    logic_count: str | None
    text: str | None
    unit: str | None
    unit_cui: int | None
    studies: tuple[str, ...]


@dataclass(frozen=True)
class ScheduleEvent:
    sig_id: int
    component: str
    phase: str | None
    cycle_number: int | None
    source_day: int | None
    display_day: int | None
    optional: bool
    timing_status: str


@dataclass(frozen=True)
class ScheduleSummary:
    events: tuple[ScheduleEvent, ...]
    unplaced_sig_ids: tuple[int, ...]
    assumptions: tuple[str, ...]
    total_instructions: int
    represented_instructions: int | None
    bounded: bool


@dataclass(frozen=True)
class VariantCard:
    release: ReleaseInfo
    variant_cui: int
    version: int
    is_current: bool
    variant: str
    regimen_cui: int | None
    regimen: str | None
    dosing: tuple[DosingLine, ...]
    cycle: CycleTemplateSummary
    unresolved: tuple[UnresolvedItem, ...]
    source_studies: tuple[StudyRef, ...]
    unresolved_study_tokens: tuple[str, ...]
    counters: tuple[CounterPair, ...]
    stored_fully_specified: bool | None
    fully_specified_from_flags: bool | None
    thresholds: tuple[Threshold, ...] | None
    schedule: ScheduleSummary | None
    sources: Sources = field(default_factory=dict)
    caveats: tuple[str, ...] = ()


@dataclass(frozen=True)
class StoredParsed:
    """A stored value beside its parse; the parse is None when it is not one number."""

    stored: str | None
    parsed: float | None


@dataclass(frozen=True)
class EvidenceResult:
    result_id: int
    study_row_ids: tuple[int, ...]
    context: str | None
    arm_type: str | None
    comparator: str | None
    endpoint: str | None
    endpoint_type: str | None
    metric: str | None
    metric_unit: str | None
    metric_this_arm: StoredParsed
    metric_that_arm: StoredParsed
    statistic: str | None
    estimate: StoredParsed
    estimate_lower: StoredParsed
    estimate_upper: StoredParsed
    p_value: StoredParsed
    landmark: int | None
    landmark_unit: str | None
    efficacy: str | None


@dataclass(frozen=True)
class EvidenceStudy:
    study_row_id: int
    study: str
    substudy: str | None
    study_cui: int | None
    biomarker_finding: str | None
    phase: str | None
    trial_id: str | None
    arms: tuple[str, ...]
    contexts: tuple[str, ...]
    endpoints: tuple[str, ...]
    pmids: tuple[int, ...]
    result_count: int


@dataclass(frozen=True)
class EvidenceCard:
    release: ReleaseInfo
    regimen_cui: int
    regimen: str
    condition_cui: int
    condition: str
    studies: tuple[EvidenceStudy, ...]
    pmids: tuple[int, ...]
    results: tuple[EvidenceResult, ...] | None
    sources: Sources = field(default_factory=dict)
    caveats: tuple[str, ...] = ()


@dataclass(frozen=True)
class TypedCriterion:
    """A typed criterion flattened to plain fields; ``detail`` keeps its typed parts."""

    dimension: str
    kind: str
    source: str
    raw: str
    parsed: bool | None
    detail: tuple[tuple[str, object], ...]


@dataclass(frozen=True)
class SiblingIndication:
    group_id: int
    condition_cui: int | None
    condition: str


@dataclass(frozen=True)
class IndicationCard:
    release: ReleaseInfo
    group_id: int
    action_id: int
    member_ids: tuple[int, ...]
    regulator: str
    date_raw: str | None
    withdrawn_raw: str | None
    withdrawn: bool
    accelerated: bool
    status: str | None
    condition_cui: int | None
    condition: str
    component_cui: int | None
    component: str
    regimen_cuis: tuple[int, ...]
    criteria: tuple[TypedCriterion, ...]
    raw_text: str | None
    cited_studies: tuple[str, ...]
    other_indications_in_action: tuple[SiblingIndication, ...]
    sources: Sources = field(default_factory=dict)
    caveats: tuple[str, ...] = ()
