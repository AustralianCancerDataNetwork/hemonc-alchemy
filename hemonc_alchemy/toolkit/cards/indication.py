"""IndicationCard: one grouped indication with its regulatory action and typed criteria.

Only an explicit ``TRUE`` marker counts as withdrawn; a date marker points at
an earlier indication and is kept raw.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import fields, is_dataclass
from enum import Enum
from typing import Any

from ..core.catalogue.specs import IndicationSpec
from ..core.indications import Criterion, Normaliser, resolve_indications
from ..core.indications.grouping import (
    action_member_ids,
    group_indication_sources,
)
from ..core.indications.loader import load_indication_sources
from ..core.indications.resolver import (
    WithdrawnMarker,
    is_withdrawn,
    withdrawn_marker,
)
from ._common import source
from .model import IndicationCard, SiblingIndication, TypedCriterion
from .release import release_info
from .standardiser import Standardiser

_CRITERION_FIELDS = frozenset({"dimension", "source", "raw", "parsed"})


def plain_detail(value: Any) -> Any:
    """Enums to values, dataclasses and mappings to name-value pairs, recursively."""
    if isinstance(value, Enum):
        return value.value
    if is_dataclass(value) and not isinstance(value, type):
        return tuple(
            (f.name, plain_detail(getattr(value, f.name))) for f in fields(value)
        )
    if isinstance(value, Mapping):
        return tuple((str(k), plain_detail(v)) for k, v in value.items())
    if isinstance(value, (tuple, list, set, frozenset)):
        return tuple(plain_detail(v) for v in value)
    return value


def typed_criterion(criterion: Criterion) -> TypedCriterion:
    """A criterion's shared fields, with its typed parts kept as plain pairs."""
    parsed = getattr(criterion, "parsed", None)
    return TypedCriterion(
        dimension=criterion.dimension,
        kind=type(criterion).__name__,
        source=criterion.source,
        raw=criterion.raw,
        parsed=parsed if isinstance(parsed, bool) else None,
        detail=tuple(
            (f.name, plain_detail(getattr(criterion, f.name)))
            for f in fields(criterion)
            if f.name not in _CRITERION_FIELDS
        ),
    )


def indication_card(
    session,
    indication_id: int,
    *,
    standardiser: Standardiser | None = None,
    normalisers: tuple[Normaliser, ...] | None = None,
) -> IndicationCard | None:
    """The card for the indication group holding a row id, or None if unknown."""
    ids = action_member_ids(session, indication_id)
    if not ids:
        return None
    sources = load_indication_sources(session, IndicationSpec(indication_ids=ids))
    grouping = group_indication_sources(sources)
    group = grouping.group_of(indication_id)
    if group is None:
        return None
    action = grouping.action_of(group)
    by_id = {s.indication_id: s for s in sources}
    first = by_id[group.group_id]
    resolved = resolve_indications(
        session, IndicationSpec(indication_ids=(group.group_id,)), normalisers
    )
    criteria = tuple(typed_criterion(c) for r in resolved for c in r.criteria)
    caveats = [
        (
            "Indication and action groups are derived from row fields; the source "
            "exports no ids for them, so group ids last only for this release."
        )
    ]
    marker = first.withdrawn_raw
    if withdrawn_marker(marker) == WithdrawnMarker.OTHER:
        caveats.append(
            "The withdrawn field holds a date: it points at an earlier indication "
            "that was withdrawn and does not withdraw this one."
        )
    return IndicationCard(
        release=release_info(session, standardiser),
        group_id=group.group_id,
        action_id=group.action_id,
        member_ids=group.member_ids,
        regulator=action.regulator,
        date_raw=action.date_raw,
        withdrawn_raw=marker,
        withdrawn=is_withdrawn(marker),
        accelerated=first.accelerated,
        status=first.status,
        condition_cui=first.condition_cui,
        condition=first.condition,
        component_cui=first.component_cui,
        component=first.component,
        regimen_cuis=first.regimen_cuis,
        criteria=criteria,
        raw_text=first.raw.get("string"),
        cited_studies=group.studies,
        other_indications_in_action=tuple(
            SiblingIndication(gid, by_id[gid].condition_cui, by_id[gid].condition)
            for gid in action.group_ids
            if gid != group.group_id
        ),
        sources={
            "indication": source("indications", "id", group.member_ids),
            "action": source("indications", "id", action.member_ids),
        },
        caveats=tuple(caveats),
    )


__all__ = ["indication_card", "is_withdrawn", "typed_criterion"]
