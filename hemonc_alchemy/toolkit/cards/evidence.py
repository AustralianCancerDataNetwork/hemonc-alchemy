"""EvidenceCard: one regimen's studies, arms, endpoints and PMIDs in one condition."""

from __future__ import annotations

from collections.abc import Iterable

from sqlalchemy import select

from ...model import Conditions, Regimens
from ..core._values import parse_number
from ..core.evidence import StudyResultRecord, regimen_evidence
from ._common import parse_include, source
from .model import (
    EvidenceCard,
    EvidenceInclude,
    EvidenceResult,
    EvidenceStudy,
    StoredParsed,
)
from .release import release_info
from .standardiser import Standardiser


def _pair(value: str | None) -> StoredParsed:
    return StoredParsed(value, parse_number(value))


def _result(record: StudyResultRecord) -> EvidenceResult:
    return EvidenceResult(
        result_id=record.result_id,
        study_row_ids=record.study_row_ids,
        context=record.context,
        arm_type=record.arm_type,
        comparator=record.comparator,
        endpoint=record.endpoint,
        endpoint_type=record.endpoint_type,
        metric=record.metric,
        metric_unit=record.metric_unit,
        metric_this_arm=_pair(record.metric_this_arm),
        metric_that_arm=_pair(record.metric_that_arm),
        statistic=record.statistic,
        estimate=_pair(record.estimate),
        estimate_lower=_pair(record.estimate_lower),
        estimate_upper=_pair(record.estimate_upper),
        p_value=_pair(record.p_value),
        landmark=record.landmark,
        landmark_unit=record.landmark_unit,
        efficacy=record.efficacy,
    )


def _distinct(values) -> tuple:
    return tuple(dict.fromkeys(v for v in values if v is not None))


def evidence_card(
    session,
    regimen_cui: int,
    condition_cui: int,
    *,
    include: Iterable[EvidenceInclude] = (),
    standardiser: Standardiser | None = None,
) -> EvidenceCard | None:
    """A regimen's evidence in one condition, or None if either CUI is unknown."""
    sections = parse_include(include, EvidenceInclude)
    regimen = session.scalar(
        select(Regimens.regimen_name)
        .where(Regimens.regimen_cui == regimen_cui)
        .limit(1)
    )
    condition = session.scalar(
        select(Conditions.condition)
        .where(Conditions.condition_cui == condition_cui)
        .limit(1)
    )
    if regimen is None or condition is None:
        return None
    evidence = regimen_evidence(session, regimen_cui, condition_cui=condition_cui)
    studies = tuple(
        EvidenceStudy(
            study_row_id=s.study_row_id,
            study=s.study,
            substudy=s.substudy,
            study_cui=s.study_cui,
            biomarker_finding=s.biomarker_finding,
            phase=s.phase,
            trial_id=s.trial_id,
            arms=_distinct(
                r.arm_type
                for r in evidence.results
                if s.study_row_id in r.study_row_ids
            ),
            contexts=_distinct(
                r.context for r in evidence.results if s.study_row_id in r.study_row_ids
            ),
            endpoints=_distinct(
                r.endpoint
                for r in evidence.results
                if s.study_row_id in r.study_row_ids
            ),
            pmids=_distinct(
                ref.pmid for ref in evidence.refs if s.study_row_id in ref.study_row_ids
            ),
            result_count=sum(
                1 for r in evidence.results if s.study_row_id in r.study_row_ids
            ),
        )
        for s in evidence.studies
    )
    caveats = []
    if not studies:
        caveats.append(
            "No study links this regimen's current variants to this condition."
        )
    return EvidenceCard(
        release=release_info(session, standardiser),
        regimen_cui=regimen_cui,
        regimen=regimen,
        condition_cui=condition_cui,
        condition=condition,
        studies=studies,
        pmids=_distinct(ref.pmid for ref in evidence.refs),
        results=(
            tuple(_result(r) for r in evidence.results)
            if EvidenceInclude.RESULTS in sections
            else None
        ),
        sources={
            "studies": source(
                "studies", "id", [s.study_row_id for s in evidence.studies]
            ),
            "results": source(
                "study_results", "id", [r.result_id for r in evidence.results]
            ),
            "refs": source("refs", "id", [r.ref_id for r in evidence.refs]),
        },
        caveats=tuple(caveats),
    )


__all__ = ["evidence_card"]
