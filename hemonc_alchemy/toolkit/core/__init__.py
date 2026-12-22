"""Foundational queries and traversal for the HemOnc model.

This area is model-facing only. It does not know about SCOOP protocol
configuration, synthetic OMOP rows, external vocabulary resolution, or
treatment selection policy. HemOnc CUIs remain the identifiers used by these
helpers; mapping them to OMOP concepts belongs to ``integrations``.
"""

from ...dates import DateParts, parse_source_date
from .coercion import coerce_enum_value
from .components import (
    COMPONENT_SEARCH_COLUMNS,
    COMPONENT_SEARCH_EXPRESSIONS,
    ComponentHit,
    component_cui_subquery,
    component_search_statement,
    search_components,
)
from .conditions import (
    biomarker_subtype_findings,
    condition_cui_statement,
    condition_cuis_by_names,
    conditions_by_names,
    regimen_class_conditions,
)
from .evidence import (
    RefRecord,
    RegimenEvidence,
    StudyRecord,
    StudyResultRecord,
    regimen_evidence,
)
from .links import (
    condition_variant_objects,
    sig_condition_objects,
    sig_study_objects,
    sig_study_tokens,
    sig_variant_context,
    study_condition_object,
    study_variant_objects,
    variant_condition_objects,
)
from .recompute import (
    RegimenCounts,
    StoredVariantCounters,
    VariantCounters,
    regimen_summaries,
    stored_variant_counters,
    variant_counters,
)
from .roles import (
    Modality,
    RoleRelationship,
    modalities_from_roles,
    sact_modality_count,
)
from .search import ENTITY_KINDS, EntityHit, search_entities
from .sigs import SigSelectionSpec, VariantPolicy, find_sigs, sig_search_statement
from .thresholds import VariantThreshold, variant_thresholds

__all__ = [
    "COMPONENT_SEARCH_COLUMNS",
    "COMPONENT_SEARCH_EXPRESSIONS",
    "ENTITY_KINDS",
    "ComponentHit",
    "DateParts",
    "EntityHit",
    "Modality",
    "RefRecord",
    "RegimenCounts",
    "RegimenEvidence",
    "RoleRelationship",
    "SigSelectionSpec",
    "StoredVariantCounters",
    "StudyRecord",
    "StudyResultRecord",
    "VariantCounters",
    "VariantPolicy",
    "VariantThreshold",
    "biomarker_subtype_findings",
    "coerce_enum_value",
    "component_cui_subquery",
    "component_search_statement",
    "condition_cui_statement",
    "condition_cuis_by_names",
    "condition_variant_objects",
    "conditions_by_names",
    "find_sigs",
    "modalities_from_roles",
    "parse_source_date",
    "regimen_class_conditions",
    "regimen_evidence",
    "regimen_summaries",
    "sact_modality_count",
    "search_components",
    "search_entities",
    "sig_condition_objects",
    "sig_search_statement",
    "sig_study_objects",
    "sig_study_tokens",
    "sig_variant_context",
    "stored_variant_counters",
    "study_condition_object",
    "study_variant_objects",
    "variant_condition_objects",
    "variant_counters",
    "variant_thresholds",
]
