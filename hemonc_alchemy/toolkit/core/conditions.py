"""Queries for HemOnc conditions."""

from __future__ import annotations

import logging
from collections.abc import Iterable

from sqlalchemy import Select, select
from sqlalchemy.orm import Session, aliased

from ...model import Conditions, Studies

logger = logging.getLogger(__name__)


def _as_names(names: str | Iterable[str]) -> tuple[str, ...]:
    if isinstance(names, str):
        names = (names,)
    result = tuple(dict.fromkeys(name for name in names if name))
    if not result:
        raise ValueError("At least one condition name is required.")
    return result


def condition_cui_statement(names: str | Iterable[str]) -> Select:
    """Return a composable statement selecting condition CUIs by exact name."""
    return select(Conditions.condition_cui, Conditions.condition).where(
        Conditions.condition.in_(_as_names(names))
    )


def conditions_by_names(
    session: Session,
    names: str | Iterable[str],
) -> list[Conditions]:
    """Resolve exact condition names to rows in caller-supplied order.

    Missing names are logged and omitted. If a source contains more than one
    row for a name, all matching rows are returned in CUI order rather than an
    arbitrary row being selected.
    """
    requested = _as_names(names)
    rows = (
        session.execute(
            select(Conditions)
            .where(Conditions.condition.in_(requested))
            .order_by(Conditions.condition_cui)
        )
        .scalars()
        .all()
    )
    by_name: dict[str, list[Conditions]] = {}
    for row in rows:
        by_name.setdefault(row.condition, []).append(row)

    missing = [name for name in requested if name not in by_name]
    if missing:
        logger.warning("No HemOnc condition found for: %s", missing)

    return [row for name in requested for row in by_name.get(name, ())]


def condition_cuis_by_names(
    session: Session,
    names: str | Iterable[str],
) -> list[int]:
    """Resolve exact condition names to distinct condition CUIs."""
    return list(
        dict.fromkeys(row.condition_cui for row in conditions_by_names(session, names))
    )


def biomarker_subtype_findings(session: Session) -> dict[int, tuple[int, str]]:
    """Map each biomarker-subtype condition to its parent CUI and study finding.

    A subtype is a condition named ``<finding> <parent condition>`` where
    ``<finding>`` is a ``biomarker_finding`` recorded on studies.
    """
    parent = aliased(Conditions)
    findings = set(
        session.scalars(
            select(Studies.biomarker_finding)
            .where(Studies.biomarker_finding.is_not(None))
            .distinct()
        )
    )
    rows = session.execute(
        select(
            Conditions.condition_cui,
            Conditions.condition,
            parent.condition_cui,
            parent.condition,
        )
        .join(parent, parent.condition_cui == Conditions.parent_condition_cui)
        .where(Conditions.condition_cui != parent.condition_cui)
    )
    subtypes = {}
    for cui, name, parent_cui, parent_name in rows:
        suffix = f" {parent_name}"
        finding = name[: -len(suffix)] if name.endswith(suffix) else None
        if finding in findings:
            subtypes[int(cui)] = (int(parent_cui), finding)
    return subtypes


def regimen_class_conditions(session: Session) -> dict[int, str]:
    """Map each regimen class recorded as a study condition to its name.

    A regimen class is a study ``condition_cui`` with no ``conditions`` row,
    recorded under a name that is not a condition name either.
    """
    rows = session.execute(
        select(Studies.condition_cui, Studies.condition)
        .where(
            Studies.condition_cui.not_in(select(Conditions.condition_cui)),
            Studies.condition.not_in(select(Conditions.condition)),
        )
        .distinct()
        .order_by(Studies.condition_cui)
    )
    return {int(cui): name for cui, name in rows}
