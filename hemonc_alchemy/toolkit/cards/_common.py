"""Small helpers shared by the card builders."""

from __future__ import annotations

from collections.abc import Iterable
from enum import StrEnum

from .model import SourceRef


def parse_include[E: StrEnum](include: Iterable[E], options: type[E]) -> frozenset[E]:
    """The requested sections as enum members; an option the card does not offer is an error."""
    try:
        return frozenset(options(value) for value in include)
    except ValueError as exc:
        raise ValueError(
            f"Unknown include option: {exc}; allowed: {[o.value for o in options]}"
        ) from None


def source(
    table: str, column: str, keys: Iterable[int | str | None]
) -> tuple[SourceRef, ...]:
    """One source reference with distinct, sorted keys; empty when there are none."""
    found = sorted(
        {key for key in keys if key is not None}, key=lambda k: (str(type(k)), k)
    )
    return (SourceRef(table, column, tuple(found)),) if found else ()


__all__ = ["parse_include", "source"]
