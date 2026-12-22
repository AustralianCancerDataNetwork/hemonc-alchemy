"""One definition of each generated summary, recomputed from the facts below it.

Sigs are linked by ``variant_cui`` alone, so variant counters describe the
sigs in force and are only meaningful for the current version.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from typing import Any

from sqlalchemy import func, select

from ...model import Regimens, Sigs, Variants
from ._values import plain, plain_date
from .catalogue.variants import current_versions_only

# Blank and NA are missing; NS ("not specified") counts as present, as in the source flags.
_MISSING_TOKENS = frozenset({"", "NA"})

# Dose, dose unit and route come first: the card also reports those three on their own.
FULLY_SPECIFIED_FLAGS = (
    Variants.allsigshavedose,
    Variants.allsigshavedoseunit,
    Variants.allsigshaveroute,
    Variants.allsigshaveschedule,
    Variants.allsigshaveduration,
    Variants.allsigshavedurationunit,
    Variants.allsigshavefrequency,
    Variants.allsigshavesequence,
    Variants.allsigshavecyclesigs,
)


@dataclass(frozen=True)
class VariantCounters:
    """Summary values recomputed from a variant's sigs in force."""

    variant_cui: int
    sigs: int
    components: int
    portions: int
    routes: int
    cyclesigs: int
    all_sigs_have_dose: bool
    all_sigs_have_dose_unit: bool
    all_sigs_have_route: bool


@dataclass(frozen=True)
class StoredVariantCounters:
    """The same summary values as stored on one variants row."""

    variant_cui: int
    version: int
    sigs: int | None
    components: int | None
    portions: int | None
    routes: int | None
    cyclesigs: int | None
    all_sigs_have_dose: bool | None
    all_sigs_have_dose_unit: bool | None
    all_sigs_have_route: bool | None
    fully_specified: bool | None
    fully_specified_from_flags: bool | None


@dataclass(frozen=True)
class RegimenCounts:
    """A regimen's variant count, stored beside recomputed."""

    regimen_cui: int
    variant_count: int
    stored_variant_count: int | None
    stored_variant_count_date: date | None


def present(value: Any) -> bool:
    """Whether a sig field is filled, counting NS as present."""
    value = plain(value)
    return value is not None and str(value).strip() not in _MISSING_TOKENS


def counters_from_sigs(variant_cui: int, sigs: Iterable[Any]) -> VariantCounters:
    """Counters from sig-shaped rows with the source column names."""
    rows = list(sigs)
    return VariantCounters(
        variant_cui=variant_cui,
        sigs=len(rows),
        components=len({r.component_cui for r in rows if r.component_cui is not None}),
        portions=len({r.portion for r in rows if r.portion is not None}),
        routes=len({plain(r.route) for r in rows if r.route is not None}),
        cyclesigs=len({r.cyclesigs for r in rows if r.cyclesigs is not None}),
        all_sigs_have_dose=all(present(r.doseminnum) for r in rows),
        all_sigs_have_dose_unit=all(present(r.doseunit) for r in rows),
        all_sigs_have_route=all(present(r.route) for r in rows),
    )


def variant_counters(
    session, variant_cuis: Iterable[int]
) -> dict[int, VariantCounters]:
    """Recomputed counters per variant CUI; a variant with no sigs counts zero."""
    wanted = tuple(dict.fromkeys(int(cui) for cui in variant_cuis))
    grouped: dict[int, list[Any]] = defaultdict(list)
    if wanted:
        for row in session.execute(
            select(
                Sigs.variant_cui,
                Sigs.component_cui,
                Sigs.portion,
                Sigs.route,
                Sigs.cyclesigs,
                Sigs.doseminnum,
                Sigs.doseunit,
            ).where(Sigs.variant_cui.in_(wanted))
        ):
            grouped[int(row.variant_cui)].append(row)
    return {cui: counters_from_sigs(cui, grouped.get(cui, ())) for cui in wanted}


def fully_specified_from_flags(flags: Iterable[Any]) -> bool | None:
    """The AND of the stored all-sigs-have flags; None if any is missing."""
    values = [plain(value) for value in flags]
    if any(value is None for value in values):
        return None
    return all(bool(value) for value in values)


def stored_variant_counters(
    session, variant_cui: int, *, version: int | None = None
) -> StoredVariantCounters | None:
    """Stored counters on one variants row, the current version by default; None when absent."""
    statement = select(
        Variants.variant_cui,
        Variants.version,
        Variants.sigs,
        Variants.components,
        Variants.portions,
        Variants.routes,
        Variants.cyclesigs,
        Variants.fullyspecified,
        *FULLY_SPECIFIED_FLAGS,
    ).where(Variants.variant_cui == variant_cui)
    if version is None:
        statement = current_versions_only(statement)
    else:
        statement = statement.where(Variants.version == version).order_by(
            Variants.id.desc()
        )
    row = session.execute(statement).first()
    if row is None:
        return None
    cui, found_version, sigs, components, portions, routes, cyclesigs, fully, *flags = (
        row
    )
    return StoredVariantCounters(
        variant_cui=cui,
        version=found_version,
        sigs=sigs,
        components=components,
        portions=portions,
        routes=routes,
        cyclesigs=cyclesigs,
        all_sigs_have_dose=flags[0],
        all_sigs_have_dose_unit=flags[1],
        all_sigs_have_route=flags[2],
        fully_specified=fully,
        fully_specified_from_flags=fully_specified_from_flags(flags),
    )


def regimen_summaries(session, regimen_cuis: Iterable[int]) -> dict[int, RegimenCounts]:
    """Distinct variant CUIs per regimen, beside the stored count and its date."""
    wanted = tuple(dict.fromkeys(int(cui) for cui in regimen_cuis))
    if not wanted:
        return {}
    counts = dict(
        session.execute(
            select(
                Variants.regimen_cui, func.count(func.distinct(Variants.variant_cui))
            )
            .where(Variants.regimen_cui.in_(wanted))
            .group_by(Variants.regimen_cui)
        ).all()
    )
    stored = {
        row.regimen_cui: row
        for row in session.execute(
            select(
                Regimens.regimen_cui,
                Regimens.variant_count,
                Regimens.variant_count_date,
            ).where(Regimens.regimen_cui.in_(wanted))
        )
    }
    return {
        cui: RegimenCounts(
            regimen_cui=cui,
            variant_count=int(counts.get(cui, 0)),
            stored_variant_count=stored[cui].variant_count,
            stored_variant_count_date=plain_date(stored[cui].variant_count_date),
        )
        for cui in wanted
        if cui in stored
    }


__all__ = [
    "FULLY_SPECIFIED_FLAGS",
    "RegimenCounts",
    "StoredVariantCounters",
    "VariantCounters",
    "counters_from_sigs",
    "fully_specified_from_flags",
    "present",
    "regimen_summaries",
    "stored_variant_counters",
    "variant_counters",
]
