"""Group flat indication rows into regulatory actions and indications.

The source repeats one row per action, indication and cited study. An action
is one regulator's announcement for one component on one date with one text;
an indication is the rows of an action that differ only in the cited study.
Groups are derived, not exported, so their ids are the smallest member row id
and last only for one loaded release.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any

from sqlalchemy import select

from ....model import Indications
from ..catalogue.specs import DEFAULT_INDICATION_SPEC, IndicationSpec
from .loader import IndicationSource, load_indication_sources

ACTION_COLUMNS = (
    Indications.regulator,
    Indications.component_cui,
    Indications.component,
    Indications.date,
    Indications.string,
)
STUDY_FIELDS = frozenset(
    column.key
    for column in (
        Indications.study,
        Indications.study_cui,
        Indications.substudy,
        Indications.substudy_cui,
        Indications.study_yn,
    )
)
_ROW_FIELDS = frozenset(
    column.key for column in (Indications.id, Indications.date_added, Indications.temp)
)


@dataclass(frozen=True)
class IndicationGroup:
    """Rows of one action that differ only in their cited study."""

    group_id: int
    action_id: int
    member_ids: tuple[int, ...]
    studies: tuple[str, ...]


@dataclass(frozen=True)
class ActionGroup:
    """One regulator's announcement for one component on one date."""

    action_id: int
    regulator: str
    component_cui: int | None
    component: str
    date_raw: str | None
    member_ids: tuple[int, ...]
    group_ids: tuple[int, ...]


@dataclass(frozen=True)
class IndicationGrouping:
    actions: tuple[ActionGroup, ...]
    indications: tuple[IndicationGroup, ...]

    def group_of(self, indication_id: int) -> IndicationGroup | None:
        return next(
            (g for g in self.indications if indication_id in g.member_ids), None
        )

    def action_of(self, group: IndicationGroup) -> ActionGroup:
        return next(a for a in self.actions if a.action_id == group.action_id)


def date_raw(source: IndicationSource) -> str | None:
    """The source date as written, falling back to the typed column."""
    return source.raw.get(Indications.date_raw.key) or source.raw.get(
        Indications.date.key
    )


def _action_key(source: IndicationSource) -> tuple[Any, ...]:
    return tuple(
        date_raw(source) if column is Indications.date else source.raw.get(column.key)
        for column in ACTION_COLUMNS
    )


def _indication_key(source: IndicationSource) -> tuple[Any, ...]:
    criteria = tuple(
        sorted(
            (name, value)
            for name, value in source.raw.items()
            if name not in STUDY_FIELDS | _ROW_FIELDS
        )
    )
    return (
        _action_key(source),
        criteria,
        source.biomarkers,
        source.context,
        source.clinical_phenotype,
        source.prior_therapy_setting,
        source.prior_therapy_negation,
        source.response_contingency,
        source.risk_stratification,
        tuple(
            (link.name, link.raw_code, link.partner) for link in source.regimen_links
        ),
    )


def group_indication_sources(sources: Iterable[IndicationSource]) -> IndicationGrouping:
    """Group loaded sources; members keep row-id order."""
    ordered = sorted(sources, key=lambda s: s.indication_id)
    actions: dict[tuple[Any, ...], list[IndicationSource]] = {}
    groups: dict[tuple[Any, ...], list[IndicationSource]] = {}
    for source in ordered:
        actions.setdefault(_action_key(source), []).append(source)
        groups.setdefault(_indication_key(source), []).append(source)
    action_ids = {key: members[0].indication_id for key, members in actions.items()}
    indications = tuple(
        IndicationGroup(
            group_id=members[0].indication_id,
            action_id=action_ids[key[0]],
            member_ids=tuple(m.indication_id for m in members),
            studies=tuple(
                dict.fromkeys(
                    study
                    for m in members
                    if (study := m.raw.get(Indications.study.key)) is not None
                )
            ),
        )
        for key, members in groups.items()
    )
    return IndicationGrouping(
        actions=tuple(
            ActionGroup(
                action_id=members[0].indication_id,
                regulator=members[0].regulator,
                component_cui=members[0].component_cui,
                component=members[0].component,
                date_raw=date_raw(members[0]),
                member_ids=tuple(m.indication_id for m in members),
                group_ids=tuple(
                    g.group_id
                    for g in indications
                    if g.action_id == members[0].indication_id
                ),
            )
            for members in actions.values()
        ),
        indications=indications,
    )


def indication_groups(
    session, spec: IndicationSpec = DEFAULT_INDICATION_SPEC
) -> IndicationGrouping:
    """Group the indication rows a spec selects."""
    return group_indication_sources(load_indication_sources(session, spec))


def action_member_ids(session, indication_id: int) -> tuple[int, ...]:
    """Row ids sharing one row's action fields, including the row itself."""
    anchor = session.execute(
        select(*ACTION_COLUMNS).where(Indications.id == indication_id)
    ).first()
    if anchor is None:
        return ()
    conditions = [
        column.is_not_distinct_from(value)
        for column, value in zip(ACTION_COLUMNS, anchor, strict=True)
    ]
    return tuple(
        session.scalars(
            select(Indications.id).where(*conditions).order_by(Indications.id)
        )
    )


__all__ = [
    "ACTION_COLUMNS",
    "STUDY_FIELDS",
    "ActionGroup",
    "IndicationGroup",
    "IndicationGrouping",
    "action_member_ids",
    "date_raw",
    "group_indication_sources",
    "indication_groups",
]
