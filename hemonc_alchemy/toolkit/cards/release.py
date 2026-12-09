"""Release identity derived from the loaded KB, paired with an optional vocabulary."""

from __future__ import annotations

from datetime import date
from importlib.metadata import PackageNotFoundError, version
from typing import Any

from sqlalchemy import func, select

from ...caching import cached_per_engine
from ...model import (
    Conditions,
    Drugs,
    Indications,
    Refs,
    Regimens,
    Sigs,
    Studies,
    StudyResults,
    VariantEligibility,
    Variants,
)
from ..core._values import plain_date
from .model import ReleaseInfo
from .standardiser import Standardiser

RELEASE_TABLES = (
    Conditions,
    Drugs,
    Indications,
    Refs,
    Regimens,
    Sigs,
    Studies,
    StudyResults,
    VariantEligibility,
    Variants,
)


def _package_version() -> str:
    try:
        return version("hemonc-alchemy")
    except PackageNotFoundError:
        return "unknown"


@cached_per_engine
def kb_latest_date_added(session: Any) -> date | None:
    """The newest date_added across the main KB tables."""
    newest: date | None = None
    for model in RELEASE_TABLES:
        latest = plain_date(
            session.execute(select(func.max(model.date_added))).scalar()
        )
        if latest is not None and (newest is None or latest > newest):
            newest = latest
    return newest


def release_info(session: Any, standardiser: Standardiser | None = None) -> ReleaseInfo:
    """The package and KB dates, with the vocabulary version when a standardiser is given."""
    vocabulary_version, vocabulary_date = (
        standardiser.vocabulary_release() if standardiser is not None else (None, None)
    )
    return ReleaseInfo(
        package_version=_package_version(),
        kb_latest_date_added=kb_latest_date_added(session),
        vocabulary_version=vocabulary_version,
        vocabulary_date=vocabulary_date,
    )


__all__ = ["RELEASE_TABLES", "kb_latest_date_added", "release_info"]
