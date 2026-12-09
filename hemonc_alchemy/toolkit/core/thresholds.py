"""A variant's lab and performance eligibility thresholds as plain records.

Threshold rows carry ``variant_cui`` but no version, so they are returned for
any imported version of the variant and never for an unknown one.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

from sqlalchemy import exists, select

from ...model import VariantEligibility, Variants, variant_eligibility_StudyMap
from ._values import text


@dataclass(frozen=True)
class VariantThreshold:
    """One variant_eligibility row, values as stored."""

    threshold_id: int
    variant_cui: int
    regimen_cui: int | None
    type: str | None
    subtype: str | None
    logic: str | None
    logic_count: str | None
    text: str | None
    unit: str | None
    unit_cui: int | None
    studies: tuple[str, ...]


def variant_thresholds(
    session, variant_cui: int, *, version: int | None = None
) -> tuple[VariantThreshold, ...]:
    """Thresholds for a variant, empty when it has no row at ``version`` (any version by default)."""
    known_row = Variants.variant_cui == variant_cui
    if version is not None:
        known_row = known_row & (Variants.version == version)
    known = session.scalar(select(exists().where(known_row)))
    if not known:
        return ()
    rows = session.execute(
        select(
            VariantEligibility.id,
            VariantEligibility.variant_cui,
            VariantEligibility.regimen_cui,
            VariantEligibility.type,
            VariantEligibility.subtype,
            VariantEligibility.logic,
            VariantEligibility.logic_count,
            VariantEligibility.string,
            VariantEligibility.unit,
            VariantEligibility.unit_cui,
        )
        .where(VariantEligibility.variant_cui == variant_cui)
        .order_by(VariantEligibility.logic_count, VariantEligibility.id)
    ).all()
    studies: dict[int, list[str]] = defaultdict(list)
    if rows:
        for parent_id, study in session.execute(
            select(
                variant_eligibility_StudyMap.parent_id,
                variant_eligibility_StudyMap.study,
            )
            .where(variant_eligibility_StudyMap.parent_id.in_([r.id for r in rows]))
            .order_by(
                variant_eligibility_StudyMap.parent_id,
                variant_eligibility_StudyMap.position,
            )
        ):
            studies[parent_id].append(study)
    return tuple(
        VariantThreshold(
            threshold_id=row.id,
            variant_cui=row.variant_cui,
            regimen_cui=row.regimen_cui,
            type=text(row.type),
            subtype=text(row.subtype),
            logic=text(row.logic),
            logic_count=text(row.logic_count),
            text=text(row.string),
            unit=text(row.unit),
            unit_cui=row.unit_cui,
            studies=tuple(studies.get(row.id, ())),
        )
        for row in rows
    )


__all__ = ["VariantThreshold", "variant_thresholds"]
