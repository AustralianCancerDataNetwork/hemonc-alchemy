"""Resolve filtered indication records through registered normalisers."""

from enum import StrEnum

from ..catalogue.specs import DEFAULT_INDICATION_SPEC, IndicationSpec
from .loader import load_indication_sources
from .model import ResolvedIndication
from .normalisers import Normaliser, default_normalisers


class WithdrawnMarker(StrEnum):
    """What a source withdrawn field holds, compared case-insensitively."""

    BLANK = ""
    TRUE = "true"
    FALSE = "false"
    OTHER = "other"


def withdrawn_marker(value: str | None) -> WithdrawnMarker:
    """Classify a withdrawn field; dates and any other text are OTHER."""
    folded = (value or "").strip().casefold()
    try:
        return WithdrawnMarker(folded)
    except ValueError:
        return WithdrawnMarker.OTHER


def is_withdrawn(value: str | None) -> bool:
    """Only an explicit TRUE counts; date markers stay in `raw` for the caller."""
    return withdrawn_marker(value) == WithdrawnMarker.TRUE


def resolve_indications(
    session,
    spec: IndicationSpec = DEFAULT_INDICATION_SPEC,
    normalisers: tuple[Normaliser, ...] | None = None,
) -> tuple[ResolvedIndication, ...]:
    """Return typed criteria while retaining the original indication fields."""
    if normalisers is None:
        normalisers = default_normalisers()
    result = []
    for source in load_indication_sources(session, spec):
        criteria = tuple(
            criterion
            for normaliser in normalisers
            for criterion in normaliser.normalise(source)
        )
        result.append(
            ResolvedIndication(
                source.indication_id,
                source.condition_cui,
                source.condition,
                source.component_cui,
                source.component,
                source.regimen_cuis,
                source.regulator,
                is_withdrawn(source.withdrawn_raw),
                criteria,
                source.raw,
                source.regimen_links,
            )
        )
    return tuple(result)


__all__ = ["WithdrawnMarker", "is_withdrawn", "resolve_indications", "withdrawn_marker"]
