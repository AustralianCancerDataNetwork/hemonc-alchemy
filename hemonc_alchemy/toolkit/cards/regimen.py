"""RegimenCard: a regimen's components, conditions, contexts and summary counts."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable

from sqlalchemy import func, select

from ...model import Drugs, Regimens, Sigs, StudyResults, Variants
from ..core._values import text
from ..core.catalogue import (
    CatalogueSpec,
    condition_regimen_association_statement,
    current_versions_only,
    get_regimen_detail,
    variant_catalogue_statement,
)
from ..core.catalogue.specs import AssociationBasis
from ..core.condition_targets import condition_names
from ..core.recompute import regimen_summaries
from ..core.roles import modalities_from_roles, sact_modality_count
from ._common import parse_include, source
from .model import (
    ConditionLink,
    RegimenCard,
    RegimenComponent,
    RegimenContext,
    RegimenInclude,
    RegimenOmop,
    VariantSummary,
)
from .release import release_info
from .standardiser import NO_STANDARDISER, Standardiser


def current_variant_cuis(session, regimen_cui: int) -> tuple[int, ...]:
    """Variant CUIs of a regimen, at their current imported version."""
    return tuple(
        session.scalars(
            current_versions_only(select(Variants.variant_cui))
            .where(Variants.regimen_cui == regimen_cui)
            .order_by(Variants.variant_cui)
        ).all()
    )


def _components(session, variant_cuis, roles):
    if not variant_cuis:
        return ()
    rows = session.execute(
        select(
            Sigs.component_cui,
            Sigs.component,
            Sigs.component_role,
            Sigs.route,
            Drugs.drug,
            Drugs.main_class,
        )
        .outerjoin(Drugs, Drugs.drug_cui == Sigs.component_cui)
        .where(Sigs.variant_cui.in_(variant_cuis), Sigs.component_cui.is_not(None))
        .order_by(Sigs.component_cui, Sigs.id)
    ).all()
    grouped: dict[int, list] = defaultdict(list)
    for row in rows:
        grouped[int(row.component_cui)].append(row)
    components = []
    for cui, found in grouped.items():
        relationships = tuple(sorted(roles.get(cui, ()))) if roles is not None else None
        components.append(
            RegimenComponent(
                component_cui=cui,
                component=found[0].component,
                drug=text(found[0].drug),
                main_class=text(found[0].main_class),
                kb_roles=tuple(
                    dict.fromkeys(
                        r for r in (text(f.component_role) for f in found) if r
                    )
                ),
                routes=tuple(
                    dict.fromkeys(r for r in (text(f.route) for f in found) if r)
                ),
                role_relationships=relationships,
                modalities=(
                    tuple(sorted(modalities_from_roles(relationships)))
                    if relationships is not None
                    else None
                ),
            )
        )
    return tuple(components)


def _conditions(session, regimen_cui: int) -> tuple[ConditionLink, ...]:
    evidence = condition_regimen_association_statement(
        CatalogueSpec(regimen_cuis=(regimen_cui,))
    ).subquery("regimen_evidence")
    rows = session.execute(
        select(
            evidence.c.condition_cui,
            evidence.c.basis,
            func.count(func.distinct(evidence.c.evidence_id)),
        ).group_by(evidence.c.condition_cui, evidence.c.basis)
    ).all()
    counts: dict[int, dict[AssociationBasis, int]] = defaultdict(dict)
    for condition_cui, basis, count in rows:
        counts[int(condition_cui)][basis] = int(count)
    names = condition_names(session)
    return tuple(
        ConditionLink(
            condition_cui=cui,
            condition=names.get(cui),
            study_evidence_count=found.get("study", 0),
            regulatory_evidence_count=found.get("regulatory", 0),
        )
        for cui, found in sorted(
            counts.items(), key=lambda item: (-sum(item[1].values()), item[0])
        )
    )


def _contexts(session, regimen_cui: int) -> tuple[RegimenContext, ...]:
    rows = session.execute(
        select(StudyResults.condition_cui, StudyResults.context, func.count())
        .where(StudyResults.regimen_cui == regimen_cui)
        .group_by(StudyResults.condition_cui, StudyResults.context)
        .order_by(func.count().desc(), StudyResults.condition_cui, StudyResults.context)
    ).all()
    return tuple(
        RegimenContext(condition_cui, context, int(count))
        for condition_cui, context, count in rows
        if text(context)
    )


def _variants(session, regimen_cui: int) -> tuple[VariantSummary, ...]:
    rows = session.execute(
        variant_catalogue_statement(CatalogueSpec(regimen_cuis=(regimen_cui,)))
    ).mappings()
    return tuple(
        VariantSummary(
            variant_cui=row["variant_cui"],
            version=row["version"],
            variant=row["variant"],
            source_fullyspecified=row["source_fullyspecified"],
            sig_count=int(row["sig_count"]),
        )
        for row in rows
    )


def regimen_card(
    session,
    regimen_cui: int,
    *,
    include: Iterable[RegimenInclude] = (),
    standardiser: Standardiser | None = None,
) -> RegimenCard | None:
    """One regimen's card, or None for an unknown CUI."""
    sections = parse_include(include, RegimenInclude)
    row = session.execute(
        select(
            Regimens.regimen_cui,
            Regimens.regimen_name,
            Regimens.regimen_type,
            Regimens.sact_modalities,
        )
        .where(Regimens.regimen_cui == regimen_cui)
        .order_by(Regimens.id)
    ).first()
    if row is None:
        return None
    caveats: list[str] = []
    variant_cuis = current_variant_cuis(session, regimen_cui)
    roles = standardiser.component_roles(regimen_cui) if standardiser else None
    components = _components(session, variant_cuis, roles)
    summary = regimen_summaries(session, [regimen_cui])[regimen_cui]
    detail = get_regimen_detail(session, regimen_cui)

    synthetic_parents = modalities = stored_modalities = None
    sact_count = None
    if standardiser is not None:
        synthetic_parents = standardiser.synthetic_parents(regimen_cui)
        modalities = tuple(
            sorted({m for c in components for m in (c.modalities or ())})
        )
        stored_modalities = tuple(sorted(standardiser.regimen_modalities(regimen_cui)))
        sact_count = sact_modality_count(modalities)
    else:
        caveats.append(
            f"{NO_STANDARDISER} Synthetic status, component roles and modalities "
            "come from the vocabulary."
        )
    if summary.stored_variant_count != summary.variant_count:
        caveats.append(
            "The stored variant count differs from the recomputed one; both are shown."
        )

    omop = None
    if RegimenInclude.OMOP in sections:
        if standardiser is not None:
            ingredients = standardiser.component_ingredients(
                [c.component_cui for c in components]
            )
            omop = RegimenOmop(
                regimen=standardiser.regimen_concept(regimen_cui),
                component_ingredients=tuple(
                    (c.component_cui, tuple(ingredients.get(c.component_cui, ())))
                    for c in components
                ),
            )
        else:
            caveats.append(f"{NO_STANDARDISER} The omop section is absent.")

    return RegimenCard(
        release=release_info(session, standardiser),
        regimen_cui=int(row.regimen_cui),
        name=row.regimen_name,
        regimen_type=text(row.regimen_type),
        synthetic=(synthetic_parents != ()) if synthetic_parents is not None else None,
        synthetic_parents=synthetic_parents,
        components=components,
        conditions=_conditions(session, regimen_cui),
        contexts=_contexts(session, regimen_cui),
        variant_count=summary.variant_count,
        stored_variant_count=summary.stored_variant_count,
        stored_variant_count_date=summary.stored_variant_count_date,
        study_count=detail.study_count if detail else 0,
        study_linked=bool(detail and detail.study_linked),
        regulatory_linked=bool(detail and detail.regulatory_linked),
        modalities=modalities,
        stored_modalities=stored_modalities,
        sact_modality_count=sact_count,
        stored_sact_modality_count=row.sact_modalities,
        variants=_variants(session, regimen_cui)
        if RegimenInclude.VARIANTS in sections
        else None,
        omop=omop,
        sources={
            "regimen": source("regimens", "regimen_cui", [regimen_cui]),
            "components": source("sigs", "variant_cui", variant_cuis),
            "contexts": source("study_results", "regimen_cui", [regimen_cui]),
            "variants": source("variants", "variant_cui", variant_cuis),
        },
        caveats=tuple(caveats),
    )


__all__ = ["current_variant_cuis", "regimen_card"]
