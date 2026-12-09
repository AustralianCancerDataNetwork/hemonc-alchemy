"""Entity search across conditions, regimens, components, studies and contexts.

Matches rank exact, then normalised (case-folded, whitespace collapsed), then
prefix of the normalised label. Components collapse to one hit per
``component_cui`` and studies to one hit per study identity.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any, Literal, get_args

from sqlalchemy import func, select

from ...model import Conditions, Drugs, Regimens, Sigs, Studies, StudyResults
from ...model.relationships import (
    SUBSTUDY_SEPARATOR,
    qualified_study_name,
    split_pipe_values,
)

EntityKind = Literal["condition", "regimen", "component", "study", "context"]
MatchTier = Literal["exact", "normalised", "prefix"]

ENTITY_KINDS: tuple[EntityKind, ...] = get_args(EntityKind)
_TIERS: tuple[MatchTier, ...] = get_args(MatchTier)


@dataclass(frozen=True)
class EntityHit:
    """One matched entity; ``id`` is a CUI, or the source text where no CUI exists."""

    kind: EntityKind
    id: int | str
    label: str
    tier: MatchTier
    matched: str


def normalise(value: str) -> str:
    """Case-fold and collapse whitespace."""
    return " ".join(value.casefold().split())


def match_tier(query: str, label: str) -> MatchTier | None:
    """The best tier at which ``label`` matches ``query``, if any."""
    if label.strip() == query.strip():
        return "exact"
    wanted, found = normalise(query), normalise(label)
    if found == wanted:
        return "normalised"
    if found.startswith(wanted):
        return "prefix"
    return None


def _starts(column, token: str):
    return func.lower(func.trim(column)).startswith(token, autoescape=True)


def _conditions(session, token):
    for cui, label in session.execute(
        select(Conditions.condition_cui, Conditions.condition).where(
            _starts(Conditions.condition, token)
        )
    ):
        yield int(cui), label, label


def _regimens(session, token):
    for cui, label in session.execute(
        select(Regimens.regimen_cui, Regimens.regimen_name).where(
            _starts(Regimens.regimen_name, token)
        )
    ):
        yield int(cui), label, label


def _components(session, token):
    rows = session.execute(
        select(Drugs.drug_cui, Drugs.drug, Drugs.drug_inn).where(
            _starts(Drugs.drug, token) | _starts(Drugs.drug_inn, token)
        )
    )
    for cui, drug, inn in rows:
        for matched in (drug, inn):
            if matched:
                yield int(cui), drug, matched
    labels = session.execute(
        select(Sigs.component_cui, Sigs.component)
        .where(Sigs.component_cui.is_not(None), _starts(Sigs.component, token))
        .distinct()
    ).all()
    names = dict(
        session.execute(
            select(Drugs.drug_cui, Drugs.drug).where(
                Drugs.drug_cui.in_({cui for cui, _ in labels})
            )
        ).all()
    )
    for cui, component in labels:
        yield int(cui), names.get(cui) or component, component


def _studies(session, token):
    qualified = qualified_study_name()
    for cui, study, substudy in session.execute(
        select(Studies.study_cui, Studies.study, Studies.substudy)
        .where(_starts(Studies.study, token) | _starts(qualified, token))
        .distinct()
    ):
        key = int(cui) if cui is not None else study
        yield key, study, study
        if substudy:
            yield key, study, f"{study}{SUBSTUDY_SEPARATOR}{substudy}"


def _contexts(session, token):
    for (context,) in session.execute(
        select(StudyResults.context)
        .where(StudyResults.context.icontains(token, autoescape=True))
        .distinct()
    ):
        for part in split_pipe_values(context):
            yield part, part, part


_SOURCES = {
    "condition": _conditions,
    "regimen": _regimens,
    "component": _components,
    "study": _studies,
    "context": _contexts,
}


def search_entities(
    session,
    query: str,
    *,
    kinds: Iterable[EntityKind] = ENTITY_KINDS,
    limit: int = 20,
) -> tuple[EntityHit, ...]:
    """Ranked hits by tier, then kind order, then label."""
    wanted_kinds = tuple(dict.fromkeys(kinds))
    unknown = sorted(set(wanted_kinds) - set(ENTITY_KINDS))
    if unknown:
        raise ValueError(f"Unknown entity kind(s): {unknown}")
    if limit < 1:
        raise ValueError("limit must be positive")
    wanted = normalise(query)
    if not wanted:
        return ()
    token = wanted.split(" ", 1)[0].lower()
    best: dict[tuple[str, Any], EntityHit] = {}
    for kind in wanted_kinds:
        for key, label, matched in _SOURCES[kind](session, token):
            tier = match_tier(query, matched)
            if tier is None:
                continue
            hit = EntityHit(kind, key, label, tier, matched)
            current = best.get((kind, key))
            if current is None or _TIERS.index(tier) < _TIERS.index(current.tier):
                best[(kind, key)] = hit
    ranked = sorted(
        best.values(),
        key=lambda hit: (
            _TIERS.index(hit.tier),
            wanted_kinds.index(hit.kind),
            hit.label.casefold(),
            str(hit.id),
        ),
    )
    return tuple(ranked[:limit])


__all__ = [
    "ENTITY_KINDS",
    "EntityHit",
    "EntityKind",
    "MatchTier",
    "match_tier",
    "normalise",
    "search_entities",
]
