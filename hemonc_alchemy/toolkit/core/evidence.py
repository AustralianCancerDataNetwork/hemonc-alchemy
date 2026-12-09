"""A regimen's studies, study results and references as plain records.

Studies are reached through the regimen's current variants and their study
tokens, accepting bare and ``study--substudy`` names. Results and references
attach to a study through the model's shared study grain match.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from typing import Any

from sqlalchemy import select

from ...model import Refs, Studies, StudyResults, Variants, variants_StudyMap
from ...model.relationships import join_mapped_studies, study_grain_match
from ._values import plain, plain_date, text
from .catalogue.variants import current_versions_only


@dataclass(frozen=True)
class StudyRecord:
    """One studies row linked to the regimen through a current variant."""

    study_row_id: int
    study: str
    substudy: str | None
    study_cui: int | None
    substudy_cui: int | None
    condition_cui: int | None
    condition: str | None
    biomarker_finding: str | None
    phase: str | None
    trial_id: str | None
    registry: str | None
    study_design: str | None
    enrollment: str | None
    start_raw: str | None
    end_raw: str | None
    pubs_in_hemonc: int | None
    variant_cuis: tuple[int, ...]


@dataclass(frozen=True)
class StudyResultRecord:
    """One study_results row for this regimen's arm, values as stored."""

    result_id: int
    study_row_ids: tuple[int, ...]
    study: str
    substudy: str | None
    condition_cui: int | None
    biomarker_finding: str | None
    context: str | None
    regimen_cui: int | None
    regimen: str | None
    comparator: str | None
    arm_type: str | None
    intent: str | None
    endpoint: str | None
    endpoint_class: str | None
    endpoint_type: str | None
    metric: str | None
    metric_unit: str | None
    metric_this_arm: str | None
    metric_that_arm: str | None
    statistic: str | None
    estimate: str | None
    estimate_lower: str | None
    estimate_upper: str | None
    estimate_ci: str | None
    p_value: str | None
    landmark: int | None
    landmark_unit: str | None
    efficacy: str | None
    toxicity: str | None
    error: bool | None


@dataclass(frozen=True)
class RefRecord:
    """One refs row cited for a linked study."""

    ref_id: int
    study_row_ids: tuple[int, ...]
    pmid: int | None
    doi: str | None
    pmcid: str | None
    pub_date: date | None
    journal: str | None
    ref_type: str | None
    errata: bool | None


@dataclass(frozen=True)
class RegimenEvidence:
    regimen_cui: int
    condition_cui: int | None
    studies: tuple[StudyRecord, ...]
    results: tuple[StudyResultRecord, ...]
    refs: tuple[RefRecord, ...]


# Columns are listed so rows load without the models' select-in relationships.
_STUDY_COLUMNS = (
    Studies.id,
    Studies.study,
    Studies.substudy,
    Studies.study_cui,
    Studies.substudy_cui,
    Studies.condition_cui,
    Studies.condition,
    Studies.biomarker_finding,
    Studies.phase,
    Studies.trial_id,
    Studies.registry,
    Studies.study_design,
    Studies.enrollment,
    Studies.start_raw,
    Studies.end_raw,
    Studies.pubs_in_hemonc,
)
_RESULT_COLUMNS = (
    StudyResults.id,
    StudyResults.study,
    StudyResults.substudy,
    StudyResults.condition_cui,
    StudyResults.biomarker_finding,
    StudyResults.context,
    StudyResults.regimen_cui,
    StudyResults.regimen,
    StudyResults.comparator,
    StudyResults.arm_type,
    StudyResults.intent,
    StudyResults.endpoint,
    StudyResults.endpoint_class,
    StudyResults.endpoint_type,
    StudyResults.metric,
    StudyResults.metric_unit,
    StudyResults.metric_num_this_arm,
    StudyResults.metric_num_that_arm,
    StudyResults.statistic,
    StudyResults.estimate,
    StudyResults.est_lb,
    StudyResults.est_ub,
    StudyResults.est_ci,
    StudyResults.p_value,
    StudyResults.landmark_num,
    StudyResults.landmark_unit,
    StudyResults.efficacy,
    StudyResults.toxicity,
    StudyResults.error,
)
_REF_COLUMNS = (
    Refs.id,
    Refs.pmid,
    Refs.doi,
    Refs.pmcid,
    Refs.pub_date,
    Refs.journal,
    Refs.ref_type,
    Refs.errata,
)


def _linked_studies(session, regimen_cui: int, condition_cui: int | None):
    statement = current_versions_only(
        join_mapped_studies(
            select(*_STUDY_COLUMNS, Variants.variant_cui)
            .select_from(Variants)
            .join(variants_StudyMap, variants_StudyMap.parent_id == Variants.id)
        )
    ).where(Variants.regimen_cui == regimen_cui)
    if condition_cui is not None:
        statement = statement.where(Studies.condition_cui == condition_cui)
    studies: dict[int, Any] = {}
    variants: dict[int, set[int]] = defaultdict(set)
    for row in session.execute(statement.order_by(Studies.id)):
        studies.setdefault(row.id, row)
        variants[row.id].add(int(row.variant_cui))
    return studies, variants


def _study_record(study, variant_cuis: set[int]) -> StudyRecord:
    return StudyRecord(
        study_row_id=study.id,
        study=study.study,
        substudy=text(study.substudy),
        study_cui=study.study_cui,
        substudy_cui=study.substudy_cui,
        condition_cui=study.condition_cui,
        condition=text(study.condition),
        biomarker_finding=text(study.biomarker_finding),
        phase=text(study.phase),
        trial_id=text(study.trial_id),
        registry=text(study.registry),
        study_design=text(study.study_design),
        enrollment=text(study.enrollment),
        start_raw=text(study.start_raw),
        end_raw=text(study.end_raw),
        pubs_in_hemonc=study.pubs_in_hemonc,
        variant_cuis=tuple(sorted(variant_cuis)),
    )


def _result_record(row, study_row_ids: tuple[int, ...]) -> StudyResultRecord:
    return StudyResultRecord(
        result_id=row.id,
        study_row_ids=study_row_ids,
        study=row.study,
        substudy=text(row.substudy),
        condition_cui=row.condition_cui,
        biomarker_finding=text(row.biomarker_finding),
        context=text(row.context),
        regimen_cui=row.regimen_cui,
        regimen=text(row.regimen),
        comparator=text(row.comparator),
        arm_type=text(row.arm_type),
        intent=text(row.intent),
        endpoint=text(row.endpoint),
        endpoint_class=text(row.endpoint_class),
        endpoint_type=text(row.endpoint_type),
        metric=text(row.metric),
        metric_unit=text(row.metric_unit),
        metric_this_arm=text(row.metric_num_this_arm),
        metric_that_arm=text(row.metric_num_that_arm),
        statistic=text(row.statistic),
        estimate=text(row.estimate),
        estimate_lower=text(row.est_lb),
        estimate_upper=text(row.est_ub),
        estimate_ci=text(row.est_ci),
        p_value=text(row.p_value),
        landmark=row.landmark_num,
        landmark_unit=text(row.landmark_unit),
        efficacy=text(row.efficacy),
        toxicity=text(row.toxicity),
        error=plain(row.error),
    )


def _ref_record(row, study_row_ids: tuple[int, ...]) -> RefRecord:
    return RefRecord(
        ref_id=row.id,
        study_row_ids=study_row_ids,
        pmid=row.pmid,
        doi=text(row.doi),
        pmcid=text(row.pmcid),
        pub_date=plain_date(row.pub_date),
        journal=text(row.journal),
        ref_type=text(row.ref_type),
        errata=plain(row.errata),
    )


def _attached(session, columns, model, study_ids, *criteria):
    """Rows of `model` that match a linked study's grain, each with the study row ids it matches."""
    rows: dict[int, Any] = {}
    matched: dict[int, list[int]] = defaultdict(list)
    for row in session.execute(
        select(*columns, Studies.id.label("study_row_id"))
        .join(Studies, study_grain_match(model))
        .where(Studies.id.in_(study_ids), *criteria)
        .order_by(model.id, Studies.id)
    ):
        rows.setdefault(row.id, row)
        matched[row.id].append(row.study_row_id)
    return [(row, tuple(matched[key])) for key, row in rows.items()]


def regimen_evidence(
    session, regimen_cui: int, *, condition_cui: int | None = None
) -> RegimenEvidence:
    """Studies, this regimen's study results and references, optionally for one condition."""
    studies, variants = _linked_studies(session, regimen_cui, condition_cui)
    if not studies:
        return RegimenEvidence(regimen_cui, condition_cui, (), (), ())
    study_ids = list(studies)
    results = _attached(
        session,
        _RESULT_COLUMNS,
        StudyResults,
        study_ids,
        StudyResults.regimen_cui == regimen_cui,
    )
    refs = _attached(session, _REF_COLUMNS, Refs, study_ids)
    return RegimenEvidence(
        regimen_cui=regimen_cui,
        condition_cui=condition_cui,
        studies=tuple(_study_record(s, variants[s.id]) for s in studies.values()),
        results=tuple(_result_record(r, ids) for r, ids in results),
        refs=tuple(_ref_record(r, ids) for r, ids in refs),
    )


__all__ = [
    "RefRecord",
    "RegimenEvidence",
    "StudyRecord",
    "StudyResultRecord",
    "regimen_evidence",
]
