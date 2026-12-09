"""ConditionCard: a condition with its hierarchy, subtypes, contexts and mappings."""

from __future__ import annotations

from collections.abc import Iterable

from sqlalchemy import func, select

from ...model import Conditions, Studies, StudyResults
from ..core._values import text
from ..core.condition_families import compute_condition_families
from ..core.condition_targets import condition_mappings, condition_names
from ._common import parse_include, source
from .model import (
    BiomarkerSubtype,
    ConceptMapping,
    ConditionCard,
    ConditionInclude,
    ContextCount,
    MappingAuthority,
    NamedRef,
)
from .release import release_info
from .standardiser import NO_STANDARDISER, Standardiser


def _hierarchy(session, condition_cui: int, standardiser: Standardiser):
    parents = standardiser.condition_parents()
    families = compute_condition_families({condition_cui}, parents)[condition_cui]
    direct = set(parents.get(condition_cui, ()))
    names = condition_names(session)
    return (
        tuple(NamedRef(c, names.get(c)) for c in sorted(direct)),
        tuple(NamedRef(c, names.get(c)) for c in sorted(families)),
    )


def condition_card(
    session,
    condition_cui: int,
    *,
    include: Iterable[ConditionInclude] = (),
    standardiser: Standardiser | None = None,
) -> ConditionCard | None:
    """One condition's card, or None for an unknown CUI."""
    sections = parse_include(include, ConditionInclude)
    mapping = condition_mappings(session).get(condition_cui)
    if mapping is None:
        return None
    section = session.scalar(
        select(Conditions.section)
        .where(Conditions.condition_cui == condition_cui)
        .order_by(Conditions.id)
        .limit(1)
    )
    caveats: list[str] = []

    parents = families = None
    if standardiser is not None:
        parents, families = _hierarchy(session, condition_cui, standardiser)
    else:
        caveats.append(f"{NO_STANDARDISER} Parents and families need the vocabulary.")

    subtype_rows = session.execute(
        select(Studies.biomarker_finding, func.count(func.distinct(Studies.id)))
        .where(
            Studies.condition_cui == condition_cui,
            Studies.biomarker_finding.is_not(None),
        )
        .group_by(Studies.biomarker_finding)
        .order_by(
            func.count(func.distinct(Studies.id)).desc(), Studies.biomarker_finding
        )
    ).all()
    subtypes = tuple(
        BiomarkerSubtype(finding, int(count))
        for finding, count in subtype_rows
        if text(finding)
    )
    context_rows = session.execute(
        select(
            StudyResults.context, func.count(func.distinct(StudyResults.regimen_cui))
        )
        .where(StudyResults.condition_cui == condition_cui)
        .group_by(StudyResults.context)
        .order_by(
            func.count(func.distinct(StudyResults.regimen_cui)).desc(),
            StudyResults.context,
        )
    ).all()
    contexts = tuple(
        ContextCount(context, int(count))
        for context, count in context_rows
        if text(context)
    )

    kb_codes = mapping.map_snomed
    kb_type = mapping.map_type_snomed
    mappings: tuple[ConceptMapping, ...] | None = None
    if ConditionInclude.MAPPINGS in sections:
        if standardiser is not None:
            mappings = standardiser.condition_mappings(condition_cui, kb_codes, kb_type)
        else:
            mappings = tuple(
                ConceptMapping(MappingAuthority.KB, code, kb_type, None)
                for code in kb_codes
            )
            caveats.append(
                f"{NO_STANDARDISER} Only the KB's own SNOMED codes are shown, without concept ids."
            )

    return ConditionCard(
        release=release_info(session, standardiser),
        condition_cui=condition_cui,
        name=mapping.condition,
        section=text(section),
        parents=parents,
        families=families,
        biomarker_subtypes=subtypes,
        contexts=contexts,
        kb_map_snomed=kb_codes,
        kb_map_type_snomed=kb_type,
        mappings=mappings,
        sources={
            "condition": source("conditions", "condition_cui", [condition_cui]),
            "biomarker_subtypes": source(
                "studies", "condition_cui", [condition_cui] if subtypes else []
            ),
            "contexts": source(
                "study_results", "condition_cui", [condition_cui] if contexts else []
            ),
        },
        caveats=tuple(caveats),
    )


__all__ = ["condition_card"]
