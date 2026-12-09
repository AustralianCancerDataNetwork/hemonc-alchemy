"""HemOnc condition rows and their source SNOMED mappings."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any

import sqlalchemy as sa

from ...caching import cached_per_engine
from ...model import Conditions


@dataclass(frozen=True)
class ConditionMapping:
    """One condition's HemOnc row fields used for matching; `map_snomed` may hold several codes."""

    condition_cui: int
    condition: str
    map_snomed: tuple[str, ...]
    map_type_snomed: str | None
    map_ncit: str | None
    map_type_ncit: str | None


def _value(field: Any) -> str | None:
    value = getattr(field, "value", field)
    return None if value is None or str(value).strip() == "" else str(value).strip()


def _snomed_codes(field: Any) -> tuple[str, ...]:
    """Normalize a scalar or pipe-separated mapping into individual codes."""
    value = _value(field)
    return (
        tuple(code.strip() for code in value.split("|") if code.strip())
        if value is not None
        else ()
    )


def accepted_codes(
    mappings: Mapping[int, ConditionMapping],
) -> dict[int, tuple[str, ...]]:
    """SNOMED codes per condition whose source map type is exact."""
    codes: dict[int, list[str]] = defaultdict(list)
    for cui, mapping in mappings.items():
        if mapping.map_type_snomed == "exact":
            codes[cui].extend(mapping.map_snomed)
    return {cui: tuple(found) for cui, found in codes.items() if found}


def broader_codes(
    mappings: Mapping[int, ConditionMapping],
) -> dict[int, tuple[str, ...]]:
    """SNOMED codes per condition that HemOnc marks `up` (the condition sits inside them)."""
    return {
        cui: m.map_snomed
        for cui, m in mappings.items()
        if m.map_type_snomed == "up" and m.map_snomed
    }


@cached_per_engine
def raw_condition_mappings(session: Any) -> dict[int, ConditionMapping]:
    """HemOnc's conditions table as loaded, before patches."""
    # Plain columns: loading `Conditions` entities would also select-in every child mapping table.
    rows = session.execute(
        sa.select(
            Conditions.condition_cui,
            Conditions.condition,
            Conditions.map_snomed,
            Conditions.map_type_snomed,
            Conditions.map_ncit,
            Conditions.map_type_ncit,
        )
    ).all()
    return {
        int(row.condition_cui): ConditionMapping(
            condition_cui=int(row.condition_cui),
            condition=str(row.condition),
            map_snomed=_snomed_codes(row.map_snomed),
            map_type_snomed=_value(row.map_type_snomed),
            map_ncit=_value(row.map_ncit),
            map_type_ncit=_value(row.map_type_ncit),
        )
        for row in rows
    }


@cached_per_engine
def condition_mappings(session: Any) -> dict[int, ConditionMapping]:
    """HemOnc's conditions table as loaded, with source mappings unchanged."""
    return raw_condition_mappings(session)


def condition_names(session: Any) -> dict[int, str]:
    """Each condition's HemOnc name."""
    return {
        cui: mapping.condition for cui, mapping in condition_mappings(session).items()
    }


def accepted_snomed_codes(
    session: Any, condition_cuis: Iterable[int] | None = None
) -> dict[int, tuple[str, ...]]:
    """Exact SNOMED codes in source mappings, optionally restricted to condition CUIs."""
    codes = accepted_codes(condition_mappings(session))
    if condition_cuis is None:
        return codes
    wanted = {int(cui) for cui in condition_cuis}
    return {cui: found for cui, found in codes.items() if cui in wanted}


__all__ = [
    "ConditionMapping",
    "accepted_codes",
    "accepted_snomed_codes",
    "broader_codes",
    "condition_mappings",
    "condition_names",
    "raw_condition_mappings",
]
