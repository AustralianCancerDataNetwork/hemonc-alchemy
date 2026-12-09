"""Plain-value conversion for framework-free read models."""

from __future__ import annotations

import math
import re
from datetime import date, datetime
from enum import Enum
from typing import Any

_NUMBER = re.compile(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?")


def plain(value: Any) -> Any:
    """Return an enum's value and a datetime's date; leave other scalars alone."""
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, datetime):
        return value.date()
    return value


def plain_date(value: Any) -> date | None:
    """A date from a datetime or date value; anything else is None."""
    if isinstance(value, datetime):
        return value.date()
    return value if isinstance(value, date) else None


def text(value: Any) -> str | None:
    """A stripped string, or None for a missing or blank value."""
    value = plain(value)
    if value is None:
        return None
    result = str(value).strip()
    return result or None


def parse_number(raw: Any) -> float | None:
    """A float only when the whole stored value is one plain number."""
    value = text(raw)
    if value is None or not _NUMBER.fullmatch(value):
        return None
    number = float(value)
    return number if math.isfinite(number) else None


__all__ = ["parse_number", "plain", "plain_date", "text"]
