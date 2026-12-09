"""The optional seam through which cards receive vocabulary-backed sections."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from datetime import date
from typing import Protocol, runtime_checkable

from .model import ConceptMapping, ConceptRef

NO_STANDARDISER = (
    "No standardiser was supplied, so vocabulary-backed sections are absent."
)


@runtime_checkable
class Standardiser(Protocol):
    """Vocabulary lookups a card may use; every value returned is plain."""

    def vocabulary_release(self) -> tuple[str | None, date | None]:
        """The paired HemOnc vocabulary version as stored, and its date if parseable."""
        ...

    def condition_parents(self) -> Mapping[int, tuple[int, ...]]:
        """Each condition CUI's direct parents."""
        ...

    def condition_mappings(
        self, condition_cui: int, kb_codes: tuple[str, ...], kb_map_type: str | None
    ) -> tuple[ConceptMapping, ...]:
        """Both authorities' standard targets for one condition, each labelled."""
        ...

    def regimen_concept(self, regimen_cui: int) -> ConceptRef | None:
        """The regimen's own vocabulary concept."""
        ...

    def synthetic_parents(self, regimen_cui: int) -> tuple[int, ...] | None:
        """Parent regimens when this regimen is synthetic, () when it is not, None if unknown."""
        ...

    def component_roles(self, regimen_cui: int) -> Mapping[int, tuple[str, ...]]:
        """Role relationship ids per component CUI within one regimen."""
        ...

    def regimen_modalities(self, regimen_cui: int) -> tuple[str, ...]:
        """The curated modality names linked to one regimen."""
        ...

    def component_ingredients(
        self, component_cuis: Iterable[int]
    ) -> Mapping[int, tuple[ConceptMapping, ...]]:
        """Standard ingredient mappings per component CUI."""
        ...


__all__ = ["NO_STANDARDISER", "Standardiser"]
