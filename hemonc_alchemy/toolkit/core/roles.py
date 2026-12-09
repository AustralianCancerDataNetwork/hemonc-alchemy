"""HemOnc component role relationships and the modalities they imply."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from enum import StrEnum
from types import MappingProxyType


class RoleRelationship(StrEnum):
    """A HemOnc relationship tying a component to a regimen it is used in."""

    CYTOTOXIC_CHEMO = "Cytotoxic chemo of"
    TARGETED_THERAPY = "Targeted therapy of"
    IMMUNOTHERAPY = "Immunotherapy of"
    LOCAL_THERAPY = "Local therapy of"
    ENDOCRINE = "Endocrine tx of"
    ANTINEOPLASTIC = "Antineoplastic of"
    RADIOTHERAPY = "Radiotherapy of"
    ANTIBODY_DRUG_CONJUGATE = "AB-drug cjgt of"
    RADIOCONJUGATE = "Radioconjugate of"
    PEPTIDE_DRUG_CONJUGATE = "Pept-drug cjgt of"
    STEROID = "Steroid tx of"
    SUPPORTIVE = "Supportive med of"
    IMMUNOSUPPRESSOR = "Immunosuppressor of"
    GROWTH_FACTOR = "Growth factor of"
    ANTICOAGULANT = "Anticoag tx of"


class Modality(StrEnum):
    """A HemOnc Modality concept name."""

    CHEMOTHERAPY = "Chemotherapy"
    TARGETED_THERAPY = "Targeted therapy"
    IMMUNOTHERAPY = "Immunotherapy"
    ENDOCRINE_THERAPY = "Endocrine therapy"
    ANTIBODY_DRUG_CONJUGATE = "Antibody-drug conjugate therapy"
    RADIOCONJUGATE = "Radioconjugate therapy"
    PEPTIDE_DRUG_CONJUGATE = "Peptide-drug conjugate therapy"
    RADIOTHERAPY = "Radiotherapy"
    SUPPORTIVE = "Supportive therapy"
    GLUCOCORTICOID = "Glucocorticoid therapy"
    IMMUNOSUPPRESSIVE = "Immunosuppressive therapy"
    GROWTH_FACTOR = "Growth factor therapy"
    ANTICOAGULATION = "Anticoagulation"


R = RoleRelationship

DEFINING_ROLES = frozenset(
    {
        R.CYTOTOXIC_CHEMO,
        R.TARGETED_THERAPY,
        R.IMMUNOTHERAPY,
        R.LOCAL_THERAPY,
        R.ENDOCRINE,
        R.ANTINEOPLASTIC,
        R.RADIOTHERAPY,
        R.ANTIBODY_DRUG_CONJUGATE,
        R.RADIOCONJUGATE,
        R.PEPTIDE_DRUG_CONJUGATE,
    }
)
ADJUNCT_ROLES = frozenset(set(RoleRelationship) - DEFINING_ROLES)

# Local therapy and antineoplastic roles imply no single modality in HemOnc's own regimen links.
ROLE_MODALITIES: Mapping[str, Modality] = MappingProxyType(
    {
        R.CYTOTOXIC_CHEMO: Modality.CHEMOTHERAPY,
        R.TARGETED_THERAPY: Modality.TARGETED_THERAPY,
        R.IMMUNOTHERAPY: Modality.IMMUNOTHERAPY,
        R.ENDOCRINE: Modality.ENDOCRINE_THERAPY,
        R.ANTIBODY_DRUG_CONJUGATE: Modality.ANTIBODY_DRUG_CONJUGATE,
        R.RADIOCONJUGATE: Modality.RADIOCONJUGATE,
        R.PEPTIDE_DRUG_CONJUGATE: Modality.PEPTIDE_DRUG_CONJUGATE,
        R.RADIOTHERAPY: Modality.RADIOTHERAPY,
        R.SUPPORTIVE: Modality.SUPPORTIVE,
        R.STEROID: Modality.GLUCOCORTICOID,
        R.IMMUNOSUPPRESSOR: Modality.IMMUNOSUPPRESSIVE,
        R.GROWTH_FACTOR: Modality.GROWTH_FACTOR,
        R.ANTICOAGULANT: Modality.ANTICOAGULATION,
    }
)

SACT_MODALITIES = frozenset(
    {
        Modality.CHEMOTHERAPY,
        Modality.TARGETED_THERAPY,
        Modality.IMMUNOTHERAPY,
        Modality.ENDOCRINE_THERAPY,
        Modality.ANTIBODY_DRUG_CONJUGATE,
        Modality.RADIOCONJUGATE,
        Modality.PEPTIDE_DRUG_CONJUGATE,
    }
)


def modalities_from_roles(relationship_ids: Iterable[str]) -> frozenset[Modality]:
    """Modalities implied by a component's role relationships."""
    return frozenset(
        modality
        for rel in relationship_ids
        if (modality := ROLE_MODALITIES.get(rel)) is not None
    )


def sact_modality_count(modalities: Iterable[str]) -> int:
    """How many of the modalities are systemic anticancer therapy."""
    return len(SACT_MODALITIES.intersection(modalities))


__all__ = [
    "ADJUNCT_ROLES",
    "DEFINING_ROLES",
    "ROLE_MODALITIES",
    "SACT_MODALITIES",
    "Modality",
    "RoleRelationship",
    "modalities_from_roles",
    "sact_modality_count",
]
